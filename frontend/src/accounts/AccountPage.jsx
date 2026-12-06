import React, { useEffect, useRef, useState } from 'react';
import { bookingAdminHref } from '../staff/bookingAdminApi.js';
import { bookingStatusHref } from '../bookings/BookingStatus.jsx';
import { submitAccount } from './accountApi.js';
import './accountFields.css';

export const loginHref = '#/login';
export const signupHref = '#/signup';

function AccountField({ name, label, type = 'text', autoComplete, errors, maxLength }) {
  const [visible, setVisible] = useState(false);
  const isPassword = type === 'password';
  const errorId = errors?.length ? name + '-error' : undefined;
  return (
    <div>
      <label htmlFor={name}>{label}</label>
      <div className={isPassword ? 'password-field' : undefined}>
        <input
          id={name}
          name={name}
          type={isPassword && visible ? 'text' : type}
          autoComplete={autoComplete}
          maxLength={maxLength}
          required
          spellCheck={isPassword ? false : undefined}
          autoCapitalize={isPassword ? 'none' : undefined}
          aria-invalid={errorId ? true : undefined}
          aria-describedby={errorId}
        />
        {isPassword && (
          <button
            className="password-field__toggle"
            type="button"
            aria-controls={name}
            aria-label={`${visible ? 'Hide' : 'Show'} ${label.toLowerCase()}`}
            onClick={() => setVisible((current) => !current)}
          >
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.75" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true">
              <path d="M2 12s3.5-6 10-6 10 6 10 6-3.5 6-10 6-10-6-10-6Z" />
              <circle cx="12" cy="12" r="2.5" />
              {visible && <path d="m4 4 16 16" />}
            </svg>
          </button>
        )}
      </div>
      {errorId && <p id={errorId} className="field-error">{errors.join(' ')}</p>}
    </div>
  );
}

export function AccountPage({ signingUp, account, sessionError, onAccountChange }) {
  const [errors, setErrors] = useState({});
  const [message, setMessage] = useState('');
  const [busy, setBusy] = useState(false);
  const heading = useRef(null);
  const title = signingUp ? 'Create an account' : 'Sign in';

  useEffect(() => {
    heading.current.focus();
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
        onAccountChange(result);
        heading.current?.focus();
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
      onAccountChange(null);
      heading.current?.focus();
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
      {sessionError && <p role="alert" className="feedback feedback--error">Could not check your session. Reload to try again.</p>}
      {account === undefined && !sessionError && <p role="status">Checking your session…</p>}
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
