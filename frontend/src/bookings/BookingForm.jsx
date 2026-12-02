import React, { useEffect, useRef, useState } from 'react';
import { BackLink } from '../BackLink.jsx';
import { BookingAddOns, useBookingAddOnDraft } from './BookingAddOns.jsx';
import { BookingFields } from './BookingFields.jsx';
import { BookingReview } from './BookingReview.jsx';
import { createBooking } from './bookingApi.js';

function matchesLocalEventTime(date, value) {
  if (Number.isNaN(date.getTime())) return false;
  // Date normalizes a time in a daylight-saving gap to a different wall-clock time.
  const localTime = new Date(date.getTime() - date.getTimezoneOffset() * 60_000);
  return localTime.toISOString().startsWith(value);
}

export function BookingForm({ hidden, preferredCuisine, preferredChef, onBrowseCuisines, onClearCuisine }) {
  const [submitting, setSubmitting] = useState(false);
  const [reviewDraft, setReview] = useState(null);
  const [feedback, setFeedback] = useState(null);
  const [needsCuisine, setNeedsCuisine] = useState(false);
  const formRef = useRef(null);
  const reviewHeading = useRef(null);
  const submittingRef = useRef(false);
  const returnToForm = useRef(false);
  const addOnDraft = useBookingAddOnDraft();
  const review = reviewDraft?.payload.cuisine_type === preferredCuisine
    && reviewDraft.payload.preferred_chef_slug === preferredChef?.slug ? reviewDraft : null;
  const fields = feedback?.fields;
  const chefErrors = feedback?.chefSlug === preferredChef?.slug ? fields?.preferred_chef_slug : undefined;
  const hasFieldErrors = chefErrors?.length || Object.keys(fields ?? {}).some((name) => name !== 'preferred_chef_slug');

  useEffect(() => {
    if (reviewDraft && !review && !submitting) setReview(null);
  }, [reviewDraft, review, submitting]);

  useEffect(() => {
    if (hidden) return;
    if (review) {
      reviewHeading.current?.focus();
    } else if (returnToForm.current) {
      returnToForm.current = false;
      const form = formRef.current;
      (form.querySelector('[aria-invalid="true"], .feedback') ?? form.querySelector('input'))?.focus();
    }
  }, [hidden, review]);

  function editBooking() {
    returnToForm.current = true;
    setReview(null);
  }

  function handleSubmit(event) {
    event.preventDefault();
    if (review || submittingRef.current) return;

    const form = event.currentTarget;
    if (!preferredCuisine) {
      setNeedsCuisine(true);
      form.querySelector('.browse-cuisines').focus();
      return;
    }

    const payload = Object.fromEntries(new FormData(form));
    payload.cuisine_type = preferredCuisine;
    if (preferredChef?.slug) payload.preferred_chef_slug = preferredChef.slug;
    const eventDate = new Date(payload.event_at);
    if (!matchesLocalEventTime(eventDate, payload.event_at)) {
      setFeedback({ type: 'error', fields: { event_at: ['invalid_event_time'] } });
      form.elements.event_at.focus();
      return;
    }
    payload.event_at = eventDate.toISOString();
    payload.guest_count = Number(payload.guest_count);
    const addOns = Object.entries(addOnDraft.quantities)
      .filter(([, quantity]) => quantity > 0 && addOnDraft.maxQuantity > 0)
      .map(([slug, quantity]) => ({ slug, name: slug[0].toUpperCase() + slug.slice(1), quantity }));

    if (addOns.length) {
      payload.add_on_quantities = Object.fromEntries(addOns.map(({ slug, quantity }) => [slug, quantity]));
    }
    setFeedback(null);
    setReview({ payload, chefName: preferredChef?.name, addOns });
  }

  async function confirmBooking() {
    if (!review || submittingRef.current) return;
    const { payload } = review;
    submittingRef.current = true;
    setSubmitting(true);

    try {
      const result = await createBooking(payload);
      if ('errors' in result) {
        setFeedback({ type: 'error', fields: result.errors, chefSlug: payload.preferred_chef_slug });
        editBooking();
        return;
      }

      setFeedback({ type: 'success', id: result.id });
      formRef.current.reset();
      addOnDraft.reset();
      setNeedsCuisine(false);
      onClearCuisine();
      editBooking();
    } catch {
      setFeedback({ type: 'unavailable' });
      editBooking();
    } finally {
      submittingRef.current = false;
      setSubmitting(false);
    }
  }

  return (
    <main id="booking" className="page" hidden={hidden}>
      {!review && <BackLink />}
      <header className="page-heading">
        <h1>Request a booking</h1>
        <p>Tell us about your event and how we can reach you.</p>
      </header>

      <form ref={formRef} className="booking" hidden={Boolean(review)} onSubmit={handleSubmit} onChange={addOnDraft.handleGuestCountChange}>
        {feedback?.type === 'success' && (
          <div className="feedback feedback--success" role="status" tabIndex={-1}>
            <strong>Booking request received.</strong>
            <p>Booking ID: {feedback.id}</p>
            <p>Status: Pending. Staff will confirm your booking after assigning a chef.</p>
          </div>
        )}
        {feedback?.type === 'error' && (!fields || hasFieldErrors) && (
          <p className="feedback feedback--error" role="alert" tabIndex={-1}>
            {fields ? 'Check the highlighted fields and try again.' : 'Check the form and try again.'}
          </p>
        )}
        {feedback?.type === 'unavailable' && (
          <p className="feedback feedback--error" role="alert" tabIndex={-1}>We couldn’t send your request. Please try again.</p>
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
          errors={fields?.add_on_quantities}
          maxQuantity={addOnDraft.maxQuantity}
          quantities={addOnDraft.quantities}
          onQuantityChange={addOnDraft.setQuantity}
        />

        <button type="submit" disabled={submitting}>
          Review booking
        </button>
      </form>
      {review && (
        <BookingReview
          draft={review.payload}
          chefName={review.chefName}
          addOns={review.addOns}
          headingRef={reviewHeading}
          submitting={submitting}
          onEdit={editBooking}
          onConfirm={confirmBooking}
        />
      )}
    </main>
  );
}
// VA
