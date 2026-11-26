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

function useBookingQuote(payload) {
  const [result, setResult] = useState(null);

  useEffect(() => {
    if (!payload.preferred_chef_slug) return;

    const controller = new AbortController();
    quoteBooking(payload.preferred_chef_slug, payload.add_on_slugs, payload.guest_count, controller.signal).then(
      (quote) => { if (!controller.signal.aborted) setResult({ payload, quote }); },
      () => { if (!controller.signal.aborted) setResult({ payload, unavailable: true }); },
    );
    return () => controller.abort();
  }, [payload]);

  return result?.payload === payload ? result : null;
}

function BookingQuote({ hasChef, addOns, result }) {
  if (!hasChef) return addOns.length ? null : <p>Select a chef to see a quote.</p>;
  if (result?.unavailable) return <p className="feedback feedback--error" role="alert">The quote is unavailable. Edit your booking to try again.</p>;
  const quote = result?.quote;
  if (!quote) return <p role="status">Loading quote…</p>;

  const amount = (value) => `${quote.currency} ${value}`;
  const addOnNames = new Map(addOns.map(({ slug, name }) => [slug, name]));
  const details = [
    ['Chef price', amount(quote.chef_price_cad)],
    ...quote.add_on_charges.map(({ slug, price_cad: price }) => [addOnNames.get(slug), amount(price)]),
    ['Subtotal', amount(quote.subtotal_cad)],
    ['15% platform fee', amount(quote.platform_fee_cad)],
    ['Estimated total', amount(quote.total_cad)],
  ];

  return (
    <div role="status" className="booking-quote">
      <ReviewDetails title="Price quote" details={details} />
    </div>
  );
}

export function BookingReview({
  draft, addOnQuantityNote, submissionBlockReason, submitting, onEdit, onRequest, onSimulatePayment,
}) {
  const heading = useRef(null);
  const { payload, addOns, chefName } = draft;
  const quoteResult = useBookingQuote(payload);
  const quote = quoteResult?.quote;
  const hasChef = Boolean(payload.preferred_chef_slug);
  const submissionDisabled = submitting || Boolean(submissionBlockReason);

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
        <BookingQuote hasChef={hasChef} addOns={addOns} result={quoteResult} />
        {addOnQuantityNote && <p className="field-hint">{addOnQuantityNote}</p>}
        {submissionBlockReason && <p className="field-hint">{submissionBlockReason}</p>}
        <div className="booking-actions">
          <button type="button" className="booking-action-secondary" onClick={onEdit} disabled={submitting}>Edit booking</button>
          <button type="button" onClick={onRequest} disabled={submissionDisabled}>Request booking</button>
        </div>
        <div className="booking-actions booking-simulation">
          <button type="button" onClick={onSimulatePayment} disabled={submissionDisabled || !hasChef || !quote}>
            Simulate payment
          </button>
          {quote && <p className="field-hint">Estimated total {quote.currency} {quote.total_cad}</p>}
        </div>
        {submitting && <p role="status">Sending request…</p>}
      </div>
    </>
  );
}
