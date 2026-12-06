import React, { useEffect, useState } from 'react';
import { loadPendingBookingDetails } from './bookingAdminApi.js';

function BookingDetails({ bookingId }) {
  const [details, setDetails] = useState(undefined);
  const [failed, setFailed] = useState(false);

  useEffect(() => {
    const controller = new AbortController();
    loadPendingBookingDetails(bookingId, controller.signal).then((result) => {
      if (!controller.signal.aborted) setDetails(result);
    }).catch(() => {
      if (!controller.signal.aborted) setFailed(true);
    });
    return () => controller.abort();
  }, [bookingId]);

  if (failed) return <p role="alert">Could not load details. Close and reopen to try again.</p>;
  if (details === undefined) return <p role="status">Loading details…</p>;
  if (details === null) return <p role="status">This booking is no longer available in the pending list.</p>;

  return (
    <dl className="staff-bookings__details">
      <div><dt>Email</dt><dd>{details.customer_email}</dd></div>
      <div><dt>Phone</dt><dd>{details.customer_phone}</dd></div>
      <div><dt>Event address</dt><dd>{details.event_address}</dd></div>
      <div><dt>Preferred chef</dt><dd>{details.preferred_chef_name || 'None selected'}</dd></div>
      <div><dt>Allergy notes</dt><dd>{details.allergy_notes || 'None provided'}</dd></div>
      <div>
        <dt>Add-ons</dt>
        <dd>{details.add_ons.length
          ? details.add_ons.map((service) => `${service.name} (CAD ${service.price_cad})`).join(', ')
          : 'None selected'}</dd>
      </div>
      {details.total_cad !== null && (
        <>
          <div><dt>Chef rate</dt><dd>CAD {details.chef_price_cad}</dd></div>
          <div><dt>Subtotal</dt><dd>CAD {details.subtotal_cad}</dd></div>
          <div><dt>Platform fee</dt><dd>CAD {details.platform_fee_cad}</dd></div>
          <div><dt>Tax</dt><dd>CAD {details.tax_cad}</dd></div>
        </>
      )}
      <div><dt>Total</dt><dd>{details.total_cad !== null ? `CAD ${details.total_cad}` : 'Unavailable'}</dd></div>
      <div><dt>Simulated payment</dt><dd>{details.simulated_payment_outcome === 'succeeded' ? 'Succeeded' : 'Not recorded'}</dd></div>
    </dl>
  );
}

export function PendingBookingDetails({ bookingId }) {
  const [expanded, setExpanded] = useState(false);
  const detailsId = `pending-booking-details-${bookingId}`;
  const label = expanded ? 'Hide details' : 'View details';

  return (
    <div className="staff-bookings__disclosure">
      <button
        className="staff-bookings__details-toggle"
        type="button"
        aria-expanded={expanded}
        aria-controls={detailsId}
        aria-label={`${label} for booking #${bookingId}`}
        onClick={() => setExpanded((current) => !current)}
      >
        {label}
      </button>
      <div id={detailsId} hidden={!expanded}>
        {expanded && <BookingDetails bookingId={bookingId} />}
      </div>
    </div>
  );
}
