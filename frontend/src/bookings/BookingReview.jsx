import React, { useEffect, useRef, useState } from 'react';
import { quoteBooking } from './bookingApi.js';
import './bookingReview.css';

const eventTimeFormat = new Intl.DateTimeFormat('en-CA', { dateStyle: 'medium', timeStyle: 'short' });

function ReviewDetails({ title, details }) {
  return (
    <section>
      <h2>{title}</h2>
      <dl className="booking-review-details">
        {details.map(([label, value]) => (
          <div key={label}>
            <dt>{label}</dt>
            <dd>{value}</dd>
          </div>
        ))}
      </dl>
    </section>
  );
}

function BookingQuote({ chefSlug, addOnSlugs, guestCount, addOns }) {
  const [quote, setQuote] = useState(null);
  const [unavailable, setUnavailable] = useState(false);

  useEffect(() => {
    if (!chefSlug) return;

    const controller = new AbortController();
    quoteBooking(chefSlug, addOnSlugs, guestCount, controller.signal).then(
      (result) => { if (!controller.signal.aborted) setQuote(result); },
      () => { if (!controller.signal.aborted) setUnavailable(true); },
    );
    return () => controller.abort();
  }, [chefSlug, addOnSlugs, guestCount]);

  if (!chefSlug) return addOnSlugs.length ? null : <p>Select a chef to see a quote.</p>;
  if (unavailable) return <p className="feedback feedback--error" role="alert">The quote is unavailable. Edit your booking to try again.</p>;
  if (!quote) return <p role="status">Loading quote…</p>;

  const amount = (value) => `${quote.currency} ${value}`;
  const addOnNames = new Map(addOns.map(({ slug, name }) => [slug, name]));
  const details = [
    ['Chef price', amount(quote.chef_price_cad)],
    ...quote.add_on_charges.map(({ slug, price_cad: price }) => [addOnNames.get(slug), amount(price)]),
    ['Subtotal', amount(quote.subtotal_cad)],
    ['15% platform fee', amount(quote.platform_fee_cad)],
    ['Total', amount(quote.total_cad)],
  ];

  return (
    <div role="status" className="booking-quote">
      <ReviewDetails title="Price quote" details={details} />
    </div>
  );
}

export function BookingReview({ draft, addOnQuantityNote, submissionBlockReason, onEdit, onRequest }) {
  const heading = useRef(null);
  const { payload, addOns, chefName } = draft;

  useEffect(() => heading.current.focus(), []);

  return (
    <>
      <header className="page-heading">
        <h1 ref={heading} tabIndex={-1}>Review booking</h1>
      </header>
      <div className="booking booking-review">
        <ReviewDetails title="Contact details" details={[
          ['Full name', payload.customer_name],
          ['Email', payload.customer_email],
          ['Phone', payload.customer_phone],
        ]} />
        <ReviewDetails title="Event details" details={[
          ['Event address', payload.event_address],
          ['Date and time', eventTimeFormat.format(new Date(payload.event_at))],
          ['Guests', payload.guest_count],
          ['Preferred cuisine', payload.cuisine_type],
          ['Preferred chef', chefName ?? 'None selected'],
          ['Allergy notes', payload.allergy_notes || 'None provided'],
        ]} />
        <section>
          <h2>Add-ons</h2>
          {addOns.length > 0 ? (
            <ul>
              {addOns.map(({ slug, name, quantity }) => <li key={slug}>{name} × {quantity}</li>)}
            </ul>
          ) : <p>None selected.</p>}
        </section>
        <BookingQuote
          chefSlug={payload.preferred_chef_slug}
          addOnSlugs={payload.add_on_slugs}
          guestCount={payload.guest_count}
          addOns={addOns}
        />
        {addOnQuantityNote && <p className="field-hint">{addOnQuantityNote}</p>}
        {submissionBlockReason && <p className="field-hint">{submissionBlockReason}</p>}
        <div className="booking-actions">
          <button type="button" className="booking-action-secondary" onClick={onEdit}>Edit booking</button>
          <button type="button" onClick={onRequest} disabled={Boolean(submissionBlockReason)}>Request booking</button>
        </div>
      </div>
    </>
  );
}
