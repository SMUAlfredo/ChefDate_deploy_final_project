import React, { useEffect, useRef, useState } from 'react';
import { bookingAdminHref } from '../staff/bookingAdminApi.js';
import { bookingStatusHref } from '../bookings/BookingStatus.jsx';
import { getAccount, submitAccount } from './accountApi.js';

export const loginHref = '#/login';
export const signupHref = '#/signup';

function AccountField({ name, label, type = 'text', autoComplete, errors, maxLength }) {
  const [visible, setVisible] = useState(false);
  const errorId = errors?.length ? name + '-error' : undefined;
  return (
    <div>
      <label htmlFor={name}>{label}</label>
      <input
        id={name}
        name={name}
        type={type === 'password' && visible ? 'text' : type}
        autoComplete={autoComplete}
        maxLength={maxLength}
        required
        spellCheck={type === 'password' ? false : undefined}
        autoCapitalize={type === 'password' ? 'none' : undefined}
        aria-invalid={errorId ? true : undefined}
        aria-describedby={errorId}
      />
      {type === 'password' && (
        <button type="button" aria-controls={name} onClick={() => setVisible(!visible)}>
          {visible ? 'Hide' : 'Show'} {label.toLowerCase()}
        </button>
      )}
      {errorId && <p id={errorId} className="field-error">{errors.join(' ')}</p>}
    </div>
  );
}

export function AccountPage({ signingUp }) {
  const [account, setAccount] = useState(undefined);
  const [errors, setErrors] = useState({});
  const [message, setMessage] = useState('');
  const [busy, setBusy] = useState(false);
  const heading = useRef(null);
  const title = signingUp ? 'Create an account' : 'Sign in';

  useEffect(() => {
    heading.current.focus();
    const controller = new AbortController();
    getAccount(controller.signal).then(setAccount).catch(() => {
      if (!controller.signal.aborted) setMessage('Could not check your session. Reload to try again.');
    });
    return () => controller.abort();
  }, []);

  async function handleSubmit(event) {
    event.preventDefault();
    if (busy) return;
    const form = event.currentTarget;
    const fields = new FormData(form);
    setBusy(true);
    setErrors({});
    setMessage('');
    try {
      const result = await submitAccount(signingUp ? 'register' : 'sign-in', fields);
      if (result.errors) {
        setErrors(result.errors);
      } else {
        form.reset();
        setAccount(result);
        heading.current.focus();
      }
    } catch {
      setMessage('Could not complete the request. Reload the page before trying again.');
    } finally {
      setBusy(false);
    }
  }

  async function signOut() {
    setBusy(true);
    setMessage('');
    try {
      await submitAccount('sign-out', {});
      setAccount(null);
      heading.current.focus();
    } catch {
      setMessage('Could not sign out. Reload the page before trying again.');
    } finally {
      setBusy(false);
    }
  }

  return (
    <main className="page">
      <h1 ref={heading} tabIndex={-1}>{account ? 'Your account' : title}</h1>
      {message && <p role="alert" className="feedback feedback--error">{message}</p>}
      {account === undefined && !message && <p role="status">Checking your session…</p>}
      {account && (
        <section className="booking">
          <p>Signed in as <strong>{account.username}</strong>.</p>
          <p><a href={bookingStatusHref}>View your bookings</a></p>
          {account.can_manage_bookings && <p><a href={bookingAdminHref}>Booking administration</a></p>}
          <button type="button" disabled={busy} onClick={signOut}>Sign out</button>
        </section>
      )}
      {account === null && (
        <form className="booking" method="post" onSubmit={handleSubmit}>
          {errors.__all__ && <p role="alert" className="feedback feedback--error">{errors.__all__.join(' ')}</p>}
          <fieldset disabled={busy}>
            <div className="fields">
              <AccountField name="username" label="Username" autoComplete="username" maxLength={150} errors={errors.username} />
              {signingUp && <AccountField name="email" label="Email" type="email" autoComplete="email" maxLength={254} errors={errors.email} />}
              <AccountField
                name={signingUp ? 'password1' : 'password'}
                label="Password"
                type="password"
                autoComplete={signingUp ? 'new-password' : 'current-password'}
                errors={signingUp ? errors.password1 : errors.password}
              />
              {signingUp && <AccountField name="password2" label="Confirm password" type="password" autoComplete="new-password" errors={errors.password2} />}
            </div>
          </fieldset>
          <button type="submit" disabled={busy}>{title}</button>
          <p>
            {signingUp ? 'Already registered? ' : 'New to ChefDate? '}
            <a href={signingUp ? loginHref : signupHref}>{signingUp ? 'Sign in' : 'Create an account'}</a>
          </p>
        </form>
      )}
    </main>
  );
}
