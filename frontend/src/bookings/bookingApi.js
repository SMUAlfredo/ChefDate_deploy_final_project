export async function postBookingJson(path, payload, signal) {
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

function taxFromQuote(quote) {
  const [subtotal, fee, total] = [quote.subtotal_cad, quote.platform_fee_cad, quote.total_cad].map(
    (amount) => typeof amount === 'string' && /^\d+\.\d{2}$/.test(amount)
      ? Number(amount.replace('.', ''))
      : NaN,
  );
  if (![subtotal, fee, total].every(Number.isSafeInteger)) throw new Error('Invalid price quote');

  const taxCents = total - subtotal - fee;
  const tax = (taxCents / 100).toFixed(2);
  const hasTax = quote.tax_cad !== undefined;
  if (taxCents < 0 || (hasTax ? quote.tax_cad !== tax : taxCents === 0 && total > 0)) {
    throw new Error('Price quote does not include a consistent tax');
  }
  return tax;
}

export async function quoteBooking(chefSlug, addOnSlugs, guestCount, signal) {
  const response = await postBookingJson('/api/bookings/quote/', {
    preferred_chef_slug: chefSlug,
    add_on_slugs: addOnSlugs,
    guest_count: guestCount,
  }, signal);
  if (!response.ok) throw new Error('Could not load quote');
  const quote = await response.json();
  return { ...quote, tax_cad: taxFromQuote(quote) };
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
  const bookingCode = response.headers.get('X-Booking-Code');
  return { id, bookingCode: /^[A-Za-z0-9_-]{32}$/.test(bookingCode ?? '') ? bookingCode : null };
}

export async function getAccountBookingStatus(signal) {
  const response = await fetch('/api/bookings/status/', { credentials: 'same-origin', signal });
  if (response.status === 401) return null;
  if (!response.ok) throw new Error('Could not load booking status');
  const { bookings } = await response.json();
  if (!Array.isArray(bookings)) throw new Error('Invalid account booking status');
  return bookings;
}

export async function lookupBookingStatus(code, signal) {
  const response = await postBookingJson('/api/bookings/status/lookup/', { code }, signal);
  if (response.status === 404 && response.headers.get('Content-Type')?.startsWith('application/json')) {
    const { error } = await response.json();
    if (error === 'booking_status_unavailable') return null;
  }
  if (!response.ok) throw new Error('Could not look up booking status');
  return response.json();
}
// VA
