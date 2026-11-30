async function postBookingJson(path, payload, signal) {
  const csrf = await fetch('/api/bookings/csrf/', { credentials: 'same-origin', signal });
  if (!csrf.ok) throw new Error('Could not prepare request');

  const { csrfToken } = await csrf.json();
  return fetch(path, {
    method: 'POST',
    credentials: 'same-origin',
    headers: { 'Content-Type': 'application/json', 'X-CSRFToken': csrfToken },
    body: JSON.stringify(payload),
    signal,
  });
}

export async function quoteBooking(chefSlug, addOnSlugs, guestCount, signal) {
  const response = await postBookingJson('/api/bookings/quote/', {
    preferred_chef_slug: chefSlug,
    add_on_slugs: addOnSlugs,
    guest_count: guestCount,
  }, signal);
  if (!response.ok) throw new Error('Could not load quote');
  return response.json();
}

export async function createBooking(payload) {
  const response = await postBookingJson('/api/bookings/', payload);

  if (response.status === 400) {
    const { errors } = await response.json();
    return { errors };
  }
  if (response.status !== 201) throw new Error('Could not submit request');

  const { id } = await response.json();
  if (!Number.isSafeInteger(id) || id < 1) throw new Error('Booking acknowledgement is missing a valid ID');
  return { id, bookingCode: response.headers.get('X-Booking-Code') };
}

export async function getAccountBookingStatus(signal) {
  const response = await fetch('/api/bookings/status/', { credentials: 'same-origin', signal });
  if (response.status === 401) return null;
  if (!response.ok) throw new Error('Could not load booking status');
  const { bookings } = await response.json();
  return bookings;
}

export async function lookupBookingStatus(code, signal) {
  const response = await postBookingJson('/api/bookings/status/lookup/', { code }, signal);
  if (response.status === 404) return null;
  if (!response.ok) throw new Error('Could not look up booking status');
  return response.json();
}
// VA
