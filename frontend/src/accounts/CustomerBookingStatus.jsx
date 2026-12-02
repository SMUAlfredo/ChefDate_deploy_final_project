import React, { useEffect, useState } from 'react';

const refreshInterval = 30_000;
const statusDetails = {
  Pending: 'Your request is awaiting staff confirmation.',
  Confirmed: 'Staff have confirmed your reservation.',
};
const dateFormat = new Intl.DateTimeFormat(undefined, { dateStyle: 'medium', timeStyle: 'short' });

export function CustomerBookingStatus({ onSessionExpired }) {
  const [result, setResult] = useState(null);
  const [attempt, setAttempt] = useState(0);

  useEffect(() => {
    const controller = new AbortController();

    async function load() {
      try {
        const response = await fetch('/api/account/bookings/', {
          credentials: 'same-origin',
          signal: controller.signal,
        });
        if (controller.signal.aborted) return;
        if (response.status === 401) {
          onSessionExpired();
          return;
        }
        if (!response.ok) throw new Error('Could not load booking status');
        const { bookings } = await response.json();
        if (!controller.signal.aborted) setResult({ bookings });
      } catch {
        if (!controller.signal.aborted) setResult({ error: true });
      }
    }

    load();
    return () => controller.abort();
  }, [attempt, onSessionExpired]);

  useEffect(() => {
    const interval = setInterval(() => {
      if (!document.hidden) setAttempt((value) => value + 1);
    }, refreshInterval);
    return () => clearInterval(interval);
  }, []);

  function refresh() {
    setResult(null);
    setAttempt((value) => value + 1);
  }

  if (!result) return <p role="status">Loading your booking requests...</p>;
  if (result.error) {
    return <><p role="alert">Could not load your bookings.</p><button onClick={refresh}>Try again</button></>;
  }
  if (!result.bookings.length) return <p>You have no booking requests yet. <a href="#booking">Request a booking</a>.</p>;

  return (
    <>
      <ul>
        {result.bookings.map((booking) => (
          <li key={booking.id}>
            <strong>Booking #{booking.id} - {booking.status}</strong>
            <p>{booking.cuisine} | {dateFormat.format(new Date(booking.event_at))}</p>
            {statusDetails[booking.status] && <p>{statusDetails[booking.status]}</p>}
            {booking.chef && <p>Assigned chef: {booking.chef}</p>}
          </li>
        ))}
      </ul>
      <button type="button" onClick={refresh}>Refresh status</button>
    </>
  );
}
