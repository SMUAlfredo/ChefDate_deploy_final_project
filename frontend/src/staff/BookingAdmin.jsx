import React, { useEffect, useRef, useState } from 'react';
import { BookingDecisionForm } from './BookingDecisionForm.jsx';
import { PendingBookingDetails } from './PendingBookingDetails.jsx';
import { decideBookings, loadPendingBookings } from './bookingAdminApi.js';
import './bookingAdmin.css';

const eventTime = new Intl.DateTimeFormat('en-CA', {
  dateStyle: 'medium', timeStyle: 'short', timeZone: 'America/Halifax',
});
const pendingRefreshInterval = 5000;

export function BookingAdmin() {
  const heading = useRef(null);
  const selectAll = useRef(null);
  const activeRequest = useRef(null);
  const [result, setResult] = useState({ type: 'loading' });
  const [selected, setSelected] = useState([]);
  const [decisionStatus, setDecisionStatus] = useState(null);
  const [busy, setBusy] = useState(false);
  const [message, setMessage] = useState('');
  const [error, setError] = useState('');
  const [refreshFailed, setRefreshFailed] = useState(false);
  const bookings = result.bookings ?? [];
  const allSelected = bookings.length > 0 && selected.length === bookings.length;

  useEffect(() => {
    heading.current.focus();
    const controller = new AbortController();
    activeRequest.current = controller;
    loadPendingBookings(controller.signal).then(setResult).catch(() => {
      if (!controller.signal.aborted) setResult({ type: 'error' });
    });
    return () => controller.abort();
  }, []);

  useEffect(() => {
    if (selectAll.current) selectAll.current.indeterminate = selected.length > 0 && !allSelected;
  }, [selected, allSelected]);

  useEffect(() => {
    if (result.type !== 'ready' || busy || decisionStatus) return;
    const controller = new AbortController();
    let refreshing = false;

    async function refreshPending() {
      if (refreshing || document.hidden) return;
      refreshing = true;
      try {
        const next = await loadPendingBookings(controller.signal);
        if (controller.signal.aborted) return;
        const available = new Set(next.bookings?.map((booking) => booking.id));
        setSelected((current) => current.filter((id) => available.has(id)));
        setResult(next);
        setRefreshFailed(false);
      } catch {
        if (!controller.signal.aborted) setRefreshFailed(true);
      } finally {
        refreshing = false;
      }
    }

    const interval = window.setInterval(refreshPending, pendingRefreshInterval);
    return () => {
      window.clearInterval(interval);
      controller.abort();
    };
  }, [result.type, busy, decisionStatus]);

  function toggleBooking(id, checked) {
    setSelected((previous) => checked ? [...previous, id] : previous.filter((item) => item !== id));
  }

  async function applyDecision(reasons) {
    if (busy || selected.length === 0) return;
    const status = decisionStatus;
    const { signal } = activeRequest.current;
    setBusy(true);
    setMessage('');
    setError('');
    try {
      const decision = await decideBookings(selected, status, reasons, signal);
      if (decision.type === 'too-large') {
        setError('The messages exceed the request limit. Shorten them or select fewer bookings.');
        return;
      }
      setSelected([]);
      setDecisionStatus(null);
      if (decision.type === 'conflict') {
        setResult({ type: 'loading' });
        setError('The pending list changed. Review it and select the bookings again.');
        setResult(await loadPendingBookings(signal));
      } else if (decision.type === 'updated') {
        setResult({ type: 'ready', bookings: bookings.filter((booking) => !selected.includes(booking.id)) });
        setMessage(`${decision.updated} ${decision.updated === 1 ? 'booking' : 'bookings'} ${status}.`);
      } else {
        setResult(decision);
      }
    } catch {
      if (!signal.aborted) {
        setError('Could not complete the request. Reload to check the current booking statuses.');
        setResult({ type: 'error' });
      }
    } finally {
      if (!signal.aborted) setBusy(false);
    }
  }

  return (
    <main className="page">
      <h1 ref={heading} tabIndex={-1}>Booking administration</h1>
      {result.type === 'loading' && <p role="status">Loading pending bookings…</p>}
      {result.type === 'guest' && <p><a href="#/login">Sign in</a> with a booking administrator account.</p>}
      {result.type === 'forbidden' && <p role="alert">Only booking administrators can access this page.</p>}
      {result.type === 'error' && !error && <p role="alert">Could not load pending bookings. Reload to try again.</p>}
      {error && <p role="alert">{error}</p>}
      {message && <p role="status">{message}</p>}
      {result.type === 'ready' && (
        <section className="booking">
          <h2>Pending bookings</h2>
          {refreshFailed && <p role="status">Could not refresh the list. Retrying automatically.</p>}
          {bookings.length === 0 ? <p>No pending bookings.</p> : (
            <fieldset disabled={busy} className="staff-bookings">
              <legend className="staff-bookings__legend">Select bookings</legend>
              <div className="staff-bookings__actions">
                <button type="button" disabled={!selected.length || !!decisionStatus} onClick={() => setDecisionStatus('confirmed')}>
                  Confirm selected
                </button>
                <button type="button" disabled={!selected.length || !!decisionStatus} onClick={() => setDecisionStatus('cancelled')}>
                  Cancel selected
                </button>
              </div>
              {decisionStatus && (
                <BookingDecisionForm
                  status={decisionStatus}
                  bookings={bookings.filter((booking) => selected.includes(booking.id))}
                  onSubmit={applyDecision}
                  onBack={() => setDecisionStatus(null)}
                />
              )}
              <label className="staff-bookings__option">
                <input ref={selectAll} type="checkbox" checked={allSelected} disabled={!!decisionStatus} onChange={(event) => {
                  setSelected(event.target.checked ? bookings.map((booking) => booking.id) : []);
                }} />
                Select all pending bookings ({bookings.length})
              </label>
              <ul className="staff-bookings__list">
                {bookings.map((booking) => (
                  <li key={booking.id}>
                    <label className="staff-bookings__option">
                      <input type="checkbox" checked={selected.includes(booking.id)} disabled={!!decisionStatus}
                        onChange={(event) => toggleBooking(booking.id, event.target.checked)} />
                      <span>
                        <strong>#{booking.id} · {booking.customer_name}</strong>
                        <br />
                        {eventTime.format(new Date(booking.event_at))} Halifax · {booking.cuisine_type} · {booking.guest_count} guests
                      </span>
                    </label>
                    <PendingBookingDetails bookingId={booking.id} />
                  </li>
                ))}
              </ul>
            </fieldset>
          )}
        </section>
      )}
    </main>
  );
}
