import React, { useEffect, useRef, useState } from 'react';
import { getAccountBookingStatus, lookupBookingStatus } from './bookingApi.js';
import './bookingReview.css';

export const bookingStatusHref = '#/booking-status';

const statusLabels = { pending: 'Pending', confirmed: 'Confirmed', cancelled: 'Cancelled' };
const eventTimeFormat = new Intl.DateTimeFormat('en-CA', { dateStyle: 'medium', timeStyle: 'short' });

function BookingStatusDetails({ booking }) {
  return (
    <section className="booking booking-review">
      <h2>Booking #{booking.id}</h2>
      <dl className="booking-review-details">
        <div><dt>Status</dt><dd>{statusLabels[booking.status]}</dd></div>
        {booking.status === 'cancelled' && booking.cancellation_reason && (
          <div><dt>Cancellation reason</dt><dd>{booking.cancellation_reason}</dd></div>
        )}
        {booking.status === 'confirmed' && booking.confirmation_message && (
          <div><dt>Confirmation message</dt><dd>{booking.confirmation_message}</dd></div>
        )}
        <div><dt>Event date and time</dt><dd>{eventTimeFormat.format(new Date(booking.event_at))}</dd></div>
        <div><dt>Guests</dt><dd>{booking.guest_count}</dd></div>
        <div><dt>Cuisine</dt><dd>{booking.cuisine_type}</dd></div>
        {booking.preferred_chef_name && <div><dt>Preferred chef</dt><dd>{booking.preferred_chef_name}</dd></div>}
        {booking.total_cad !== null && <div><dt>Total</dt><dd>CAD {booking.total_cad}</dd></div>}
      </dl>
    </section>
  );
}

export function BookingStatus() {
  const heading = useRef(null);
  const activeRequest = useRef(null);
  const [result, setResult] = useState({ type: 'loading' });
  const [lookup, setLookup] = useState({ type: 'idle' });

  useEffect(() => {
    heading.current.focus();
    const controller = new AbortController();
    activeRequest.current = controller;

    async function loadStatus() {
      try {
        const bookings = await getAccountBookingStatus(controller.signal);
        if (!controller.signal.aborted) {
          setResult(bookings === null ? { type: 'guest' } : { type: 'account', bookings });
        }
      } catch {
        if (!controller.signal.aborted) setResult({ type: 'error' });
      }
    }

    loadStatus();
    return () => controller.abort();
  }, []);

  async function findGuestBooking(event) {
    event.preventDefault();
    const form = event.currentTarget;
    const code = new FormData(form).get('code').trim();
    const { signal } = activeRequest.current;
    setLookup({ type: 'loading' });

    try {
      const booking = await lookupBookingStatus(code, signal);
      if (!signal.aborted) {
        setLookup(booking ? { type: 'ready', booking } : { type: 'not-found' });
        if (booking) form.reset();
      }
    } catch {
      if (!signal.aborted) setLookup({ type: 'error' });
    }
  }

  return (
    <main className="page">
      <h1 ref={heading} tabIndex={-1}>Booking status</h1>
      {result.type === 'loading' && <p role="status">Loading booking status…</p>}
      {result.type === 'error' && <p role="alert">Account status is unavailable. You can still try a booking code.</p>}
      {result.type === 'account' && (
        result.bookings.length
          ? result.bookings.map((booking) => <BookingStatusDetails key={booking.id} booking={booking} />)
          : <p>You have no bookings in this account.</p>
      )}
      {(result.type === 'guest' || result.type === 'error') && (
        <>
          <form className="booking booking-review" method="post" onSubmit={findGuestBooking}>
            <div>
              <label htmlFor="booking-code">Booking code</label>
              <input id="booking-code" name="code" required maxLength={64} autoComplete="off" spellCheck={false} />
            </div>
            <div className="booking-actions">
              <button type="submit" disabled={lookup.type === 'loading'}>Find booking</button>
            </div>
            {lookup.type === 'loading' && <p role="status">Finding booking…</p>}
            {lookup.type === 'not-found' && <p role="alert">Booking not found. Check your code and try again.</p>}
            {lookup.type === 'error' && <p role="alert">Booking status is unavailable. Try again later.</p>}
          </form>
          {lookup.type === 'ready' && <BookingStatusDetails booking={lookup.booking} />}
        </>
      )}
    </main>
  );
}
// VA
