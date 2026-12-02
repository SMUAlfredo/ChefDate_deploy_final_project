import React, { useCallback, useEffect, useState } from 'react';
import { BackLink } from '../BackLink.jsx';
import { getAccount, submitAccount } from './accountApi.js';
import { CustomerBookingStatus } from './CustomerBookingStatus.jsx';
import { CustomerProfile } from './CustomerProfile.jsx';
import { AccountField } from './AccountField.jsx';

export function AccountPage({ statusPage }) {
  const [profile, setProfile] = useState(undefined);
  const [register, setRegister] = useState(false);
  const [errors, setErrors] = useState({});
  const [unavailable, setUnavailable] = useState(false);
  const [busy, setBusy] = useState(false);
  const [attempt, setAttempt] = useState(0);
  const requireSignIn = useCallback(() => setProfile(null), []);

  useEffect(() => {
    const controller = new AbortController();
    getAccount(controller.signal).then((data) => {
      if (!controller.signal.aborted) setProfile(data);
    }).catch(() => {
      if (!controller.signal.aborted) setUnavailable(true);
    });
    return () => controller.abort();
  }, [attempt]);

  async function submit(event) {
    event.preventDefault();
    const form = event.currentTarget;
    if (busy) return;
    setBusy(true);
    setErrors({});
    try {
      const result = await submitAccount(register ? 'register' : 'login', new FormData(form));
      if (result.errors) {
        setErrors(result.errors);
        return;
      }
      form.reset();
      setProfile(result);
    } catch {
      setErrors({ __all__: ['Could not complete the request. Try again.'] });
    } finally {
      setBusy(false);
    }
  }

  async function signOut() {
    if (busy) return;
    setBusy(true);
    setErrors({});
    try {
      await submitAccount('logout', []);
      setRegister(false);
      setProfile(null);
    } catch {
      setErrors({ __all__: ['Could not sign out. Try again.'] });
    } finally {
      setBusy(false);
    }
  }

  let content;
  if (profile === undefined) {
    content = unavailable
      ? <><p role="alert">Could not load your account.</p><button onClick={() => { setUnavailable(false); setAttempt(attempt + 1); }}>Try again</button></>
      : <p role="status">Loading your account...</p>;
  } else if (profile) {
    content = (
      <>
        {statusPage ? <CustomerBookingStatus onSessionExpired={requireSignIn} /> : (
          <CustomerProfile profile={profile} onSaved={setProfile} busy={busy} setBusy={setBusy} />
        )}
        <button type="button" disabled={busy} onClick={signOut}>Sign out</button>
      </>
    );
  } else {
    content = (
      <form key={register} onSubmit={submit}>
        {statusPage && <p>Sign in to see your booking requests.</p>}
        <fieldset disabled={busy}>
          <legend>{register ? 'Create a customer account' : 'Sign in'}</legend>
          <div className="fields">
            <AccountField name="username" label="Username" autoComplete="username" maxLength={150} errors={errors.username} />
            {register ? (
              <>
                <AccountField name="email" label="Email" type="email" autoComplete="email" maxLength={254} errors={errors.email} />
                <AccountField name="password1" label="Password" type="password" autoComplete="new-password" errors={errors.password1} />
                <AccountField name="password2" label="Confirm password" type="password" autoComplete="new-password" errors={errors.password2} />
              </>
            ) : <AccountField name="password" label="Password" type="password" autoComplete="current-password" errors={errors.password} />}
          </div>
        </fieldset>
        <div className="account-auth-actions">
          <button disabled={busy} type="submit">{register ? 'Create account' : 'Sign in'}</button>
          <small>or</small>
          <button type="button" className="button--secondary" disabled={busy} onClick={() => { setRegister(!register); setErrors({}); }}>
            {register ? 'Use an existing account' : 'Create an account'}
          </button>
        </div>
      </form>
    );
  }

  return (
    <main className="page">
      <BackLink />
      <h1>{statusPage ? 'Booking status' : 'Your profile'}</h1>
      <section className="booking" aria-label={statusPage ? 'Your bookings' : 'Customer account'}>
        {errors.__all__ && <p className="feedback feedback--error" role="alert">{errors.__all__.join(' ')}</p>}
        {content}
      </section>
    </main>
  );
}
