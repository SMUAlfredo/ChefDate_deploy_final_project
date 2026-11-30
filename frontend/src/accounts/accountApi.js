export async function getAccount(signal) {
  const response = await fetch('/api/account/', { signal, credentials: 'same-origin' });
  if (response.status === 401) return null;
  if (!response.ok) throw new Error('Could not load account');
  return response.json();
}

export async function submitAccount(action, fields) {
  const csrf = await fetch('/api/bookings/csrf/', { credentials: 'same-origin' });
  if (!csrf.ok) throw new Error('Could not prepare account request');
  const { csrfToken } = await csrf.json();
  const response = await fetch('/api/account/' + action + '/', {
    method: 'POST',
    credentials: 'same-origin',
    headers: { 'X-CSRFToken': csrfToken },
    body: new URLSearchParams(fields),
  });
  if ([400, 429].includes(response.status)) return response.json();
  if (!response.ok) throw new Error('Could not complete account request');
  return response.json();
}
