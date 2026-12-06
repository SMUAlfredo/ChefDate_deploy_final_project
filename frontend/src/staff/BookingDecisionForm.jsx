import React, { useState } from 'react';

const maxMessageLength = 250;

export function BookingDecisionForm({ status, bookings, onSubmit, onBack }) {
  const [mode, setMode] = useState('shared');
  const [reason, setReason] = useState('');
  const [reasons, setReasons] = useState({});
  const cancelling = status === 'cancelled';

  function submit(event) {
    event.preventDefault();
    onSubmit(mode === 'shared' ? { reason } : { reasons });
  }

  return (
    <form className="staff-bookings__decision" onSubmit={submit}>
      <h3>{cancelling ? 'Cancel bookings' : 'Confirm bookings'}</h3>
      <p>Customers can read your message in Booking Status. Messages are optional and limited to 250 characters.</p>
      {bookings.length > 1 && (
        <fieldset className="staff-bookings__message-options">
          <legend>Message delivery</legend>
          <label className="staff-bookings__option">
            <input name="message-mode" type="radio" checked={mode === 'shared'} onChange={() => setMode('shared')} />
            Same message for all selected bookings
          </label>
          <label className="staff-bookings__option">
            <input name="message-mode" type="radio" checked={mode === 'individual'} onChange={() => setMode('individual')} />
            Individual messages
          </label>
        </fieldset>
      )}
      {mode === 'shared' ? (
        <div>
          <label htmlFor="decision-reason">Message for the customer</label>
          <textarea id="decision-reason" maxLength={maxMessageLength} value={reason}
            onChange={(event) => setReason(event.target.value)} />
        </div>
      ) : bookings.map((booking) => (
        <div key={booking.id}>
          <label htmlFor={`decision-reason-${booking.id}`}>Booking #{booking.id} · {booking.customer_name}</label>
          <textarea id={`decision-reason-${booking.id}`} maxLength={maxMessageLength} value={reasons[booking.id] ?? ''}
            onChange={(event) => {
              const value = event.target.value;
              setReasons((previous) => ({ ...previous, [booking.id]: value }));
            }} />
        </div>
      ))}
      <div className="staff-bookings__actions">
        <button type="submit">{cancelling ? 'Confirm cancellation' : 'Confirm bookings'}</button>
        <button type="button" onClick={onBack}>Back</button>
      </div>
    </form>
  );
}
