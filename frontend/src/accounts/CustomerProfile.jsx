import React, { useState } from 'react';
import { AccountField } from './AccountField.jsx';
import { submitAccount } from './accountApi.js';

export function CustomerProfile({ profile, onSaved, busy, setBusy }) {
  const [editing, setEditing] = useState(false);
  const [saved, setSaved] = useState(false);
  const [errors, setErrors] = useState({});

  async function save(event) {
    event.preventDefault();
    if (busy) return;
    const form = event.currentTarget;
    setBusy(true);
    setErrors({});
    try {
      const result = await submitAccount('profile', new FormData(form));
      if (result.errors) {
        form.elements.current_password.value = '';
        setErrors(result.errors);
        return;
      }
      onSaved(result);
      setEditing(false);
      setSaved(true);
    } catch {
      form.elements.current_password.value = '';
      setErrors({ __all__: ['Could not save your account details. Try again.'] });
    } finally {
      setBusy(false);
    }
  }

  if (editing) {
    return (
      <form onSubmit={save}>
        {errors.__all__ && <p className="feedback feedback--error" role="alert">{errors.__all__.join(' ')}</p>}
        <fieldset disabled={busy}>
          <legend>Edit account details</legend>
          <div className="fields">
            <AccountField name="username" label="Username" defaultValue={profile.username}
              autoComplete="username" maxLength={150} errors={errors.username} />
            <AccountField name="email" label="Email" type="email" defaultValue={profile.email}
              autoComplete="email" maxLength={254} errors={errors.email} />
            <AccountField name="current_password" label="Current password" type="password"
              autoComplete="current-password" errors={errors.current_password} />
          </div>
        </fieldset>
        <button type="submit" disabled={busy}>Save changes</button>{' '}
        <button type="button" className="button--secondary" disabled={busy} onClick={() => setEditing(false)}>Cancel</button>
      </form>
    );
  }

  return (
    <>
      {saved && <p className="feedback feedback--success" role="status">Account details saved.</p>}
      <dl><dt>Username</dt><dd>{profile.username}</dd><dt>Email</dt><dd>{profile.email}</dd></dl>
      <button type="button" onClick={() => { setErrors({}); setSaved(false); setEditing(true); }}>Edit account details</button>
      <p><a href="#/status">View booking status</a></p>
    </>
  );
}
