import { postBookingJson } from '../bookings/bookingApi.js';

export const bookingAdminHref = '#/booking-admin';

export async function loadPendingBookings(signal) {
  const response = await fetch('/api/bookings/staff/pending/', { signal, credentials: 'same-origin' });
  if (response.status === 401) return { type: 'guest' };
  if (response.status === 403) return { type: 'forbidden' };
  if (!response.ok) throw new Error('Could not load pending bookings');
  const { bookings } = await response.json();
  return { type: 'ready', bookings };
}

export async function loadPendingBookingDetails(bookingId, signal) {
  const response = await fetch(`/api/bookings/staff/pending/${bookingId}/`, { signal, credentials: 'same-origin' });
  if (response.status === 404) return null;
  if (!response.ok) throw new Error('Could not load booking details');
  return response.json();
}

export async function decideBookings(bookingIds, status, reasons, signal) {
  const response = await postBookingJson('/api/bookings/staff/decision/', {
    booking_ids: bookingIds, status, ...reasons,
  }, signal);
  if (response.status === 409) return { type: 'conflict' };
  if (response.status === 401) return { type: 'guest' };
  if (response.status === 403) return { type: 'forbidden' };
  if (response.status === 413) return { type: 'too-large' };
  if (!response.ok) throw new Error('Could not update bookings');
  const { updated } = await response.json();
  return { type: 'updated', updated };
}
