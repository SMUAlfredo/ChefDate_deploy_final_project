import React from 'react';
import { BackArrow } from '../BackLink.jsx';
import './bookingReview.css';

const eventDateFormat = new Intl.DateTimeFormat(undefined, {
  dateStyle: 'medium',
  timeStyle: 'short',
});

export function BookingReview({ draft, chefName, addOns, headingRef, submitting, onEdit, onConfirm }) {
  const details = [
    ['Full name', draft.customer_name],
    ['Email', draft.customer_email],
    ['Phone', draft.customer_phone],
    ['Event address', draft.event_address],
    ['Date and time', eventDateFormat.format(new Date(draft.event_at))],
    ['Guests', draft.guest_count],
    ['Preferred cuisine', draft.cuisine_type],
    ['Preferred chef', chefName || 'No preference'],
    ['Allergy notes', draft.allergy_notes || 'None provided'],
  ];

  return (
    <section className="booking booking-review" aria-labelledby="booking-review-heading">
      <h2 ref={headingRef} id="booking-review-heading" tabIndex={-1}>Review your booking request</h2>
      <dl>
        {details.map(([label, value]) => (
          <div key={label}>
            <dt>{label}</dt>
            <dd>{value}</dd>
          </div>
        ))}
      </dl>
      <h3>Optional add-ons</h3>
      {addOns.length > 0 ? (
        <ul>
          {addOns.map(({ slug, name, quantity }) => <li key={slug}>{name} × {quantity}</li>)}
        </ul>
      ) : <p>None selected</p>}
      <div className="booking-review__actions">
        <button className="button--secondary" type="button" disabled={submitting} onClick={onEdit}><BackArrow />Edit details</button>
        <button type="button" disabled={submitting} onClick={onConfirm}>
          {submitting ? 'Sending request…' : 'Confirm and send request'}
        </button>
      </div>
    </section>
  );
}
