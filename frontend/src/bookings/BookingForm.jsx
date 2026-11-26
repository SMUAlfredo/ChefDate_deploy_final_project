import React, { useEffect, useRef, useState } from 'react';
import { BookingAddOns, useBookingAddOnCatalog, useBookingAddOnDraft } from './BookingAddOns.jsx';
import { BookingFields } from './BookingFields.jsx';
import { BookingReview } from './BookingReview.jsx';
import { createBooking } from './bookingApi.js';

export function BookingForm({ hidden, preferredCuisine, preferredChef, onBrowseCuisines, onClearCuisine }) {
  const [submitting, setSubmitting] = useState(false);
  const [feedback, setFeedback] = useState(null);
  const [needsCuisine, setNeedsCuisine] = useState(false);
  const [review, setReview] = useState(null);
  const formRef = useRef(null);
  const reviewButtonRef = useRef(null);
  const addOnCatalog = useBookingAddOnCatalog();
  const addOnDraft = useBookingAddOnDraft();
  const selectedAddOns = (addOnCatalog.addOns ?? [])
    .filter(({ slug }) => addOnDraft.quantities[slug] > 0)
    .map(({ slug, name }) => ({ slug, name, quantity: addOnDraft.quantities[slug] }));
  const submissionBlockReason = !preferredChef?.slug && selectedAddOns.length > 0
    ? 'Choose a chef or remove the selected add-ons before submitting.'
    : '';
  const addOnQuantityNote = selectedAddOns.some(({ quantity }) => quantity > 1)
    ? 'The quote and booking request include one unit of each selected add-on.'
    : '';
  const fields = feedback?.fields;
  const chefErrors = feedback?.chefSlug === preferredChef?.slug ? fields?.preferred_chef_slug : undefined;
  const hasFieldErrors = chefErrors?.length || Object.keys(fields ?? {}).some((name) => name !== 'preferred_chef_slug');

  useEffect(() => {
    if (hidden) setReview(null);
  }, [hidden]);

  function handleSubmit(event) {
    event.preventDefault();
    if (submitting) return;

    const form = event.currentTarget;
    if (!preferredCuisine) {
      setNeedsCuisine(true);
      form.querySelector('.browse-cuisines').focus();
      return;
    }

    const payload = Object.fromEntries(new FormData(form));
    payload.cuisine_type = preferredCuisine;
    if (preferredChef?.slug) payload.preferred_chef_slug = preferredChef.slug;
    payload.add_on_slugs = selectedAddOns.map(({ slug }) => slug);
    const eventDate = new Date(payload.event_at);
    if (Number.isNaN(eventDate.getTime())) {
      setFeedback({ type: 'error', fields: { event_at: ['invalid'] } });
      return;
    }
    payload.event_at = eventDate.toISOString();
    payload.guest_count = Number(payload.guest_count);

    if (event.nativeEvent.submitter === reviewButtonRef.current) {
      const missingFields = Array.from(form.elements)
        .filter((field) => field.required && !field.value.trim())
        .map((field) => [field.name, ['required']]);
      if (missingFields.length) {
        setFeedback({ type: 'error', fields: Object.fromEntries(missingFields) });
        form.elements.namedItem(missingFields[0][0]).focus();
        return;
      }

      setReview({ payload, addOns: selectedAddOns, chefName: preferredChef?.name });
      return;
    }

    sendBooking(form, payload);
  }

  function editBooking() {
    setReview(null);
    requestAnimationFrame(() => reviewButtonRef.current?.focus());
  }

  async function sendBooking(form, payload) {
    if (submitting || (!payload.preferred_chef_slug && payload.add_on_slugs.length > 0)) return;
    setReview(null);
    setSubmitting(true);
    setFeedback(null);

    try {
      const result = await createBooking(payload);
      if ('errors' in result) {
        setFeedback({ type: 'error', fields: result.errors, chefSlug: payload.preferred_chef_slug });
        return;
      }

      setFeedback({ type: 'success', id: result.id });
      form.reset();
      addOnDraft.reset();
      setNeedsCuisine(false);
      onClearCuisine();
    } catch {
      setFeedback({ type: 'unavailable' });
    } finally {
      setSubmitting(false);
    }
  }

  return (
    <main id="booking" className="page" hidden={hidden}>
      <header className="page-heading" hidden={Boolean(review)}>
        <h1>Request a booking</h1>
        <p>Tell us about your event and how we can reach you.</p>
      </header>

      <form
        ref={formRef}
        className="booking"
        hidden={Boolean(review)}
        onSubmit={handleSubmit}
        onInput={addOnDraft.handleGuestCountChange}
      >
        {feedback?.type === 'success' && (
          <div className="feedback feedback--success" role="status">
            <strong>Booking request received.</strong>
            <p>Booking ID: {feedback.id}</p>
            <p>Status: Pending</p>
          </div>
        )}
        {feedback?.type === 'error' && (!fields || hasFieldErrors) && (
          <p className="feedback feedback--error" role="alert">
            {fields ? 'Check the highlighted fields and try again.' : 'Check the form and try again.'}
          </p>
        )}
        {feedback?.type === 'unavailable' && (
          <p className="feedback feedback--error" role="alert">We couldn’t send your request. Please try again.</p>
        )}

        <BookingFields
          errors={fields}
          preferredCuisine={preferredCuisine}
          preferredChef={preferredChef?.name}
          chefErrors={chefErrors}
          needsCuisine={needsCuisine && !preferredCuisine}
          onBrowseCuisines={onBrowseCuisines}
        />

        <BookingAddOns
          catalog={addOnCatalog}
          maxQuantity={addOnDraft.maxQuantity}
          quantities={addOnDraft.quantities}
          onQuantityChange={addOnDraft.setQuantity}
        />
        {fields?.add_on_slugs?.length > 0 && (
          <p className="field-error" role="alert">Check the selected add-ons. Change your selection and try again.</p>
        )}
        {addOnQuantityNote && <p className="field-hint">{addOnQuantityNote}</p>}
        {submissionBlockReason && <p className="field-hint">{submissionBlockReason}</p>}

        <div className="booking-actions">
          <button type="submit" disabled={submitting || Boolean(submissionBlockReason)}>
            {submitting ? 'Sending request…' : 'Request booking'}
          </button>
          <button ref={reviewButtonRef} type="submit" className="booking-action-secondary" disabled={submitting}>
            Review booking
          </button>
        </div>
      </form>
      {review && !hidden && (
        <BookingReview
          draft={review}
          addOnQuantityNote={addOnQuantityNote}
          submissionBlockReason={submissionBlockReason}
          onEdit={editBooking}
          onRequest={() => sendBooking(formRef.current, review.payload)}
        />
      )}
    </main>
  );
}
// VA
