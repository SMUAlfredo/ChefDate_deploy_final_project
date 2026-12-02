import React from 'react';

export function AccountField({ name, label, errors, ...props }) {
  return (
    <div className="field">
      <label htmlFor={name}>{label}</label>
      <input id={name} name={name} required aria-invalid={errors ? true : undefined}
        aria-describedby={errors ? name + '-error' : undefined} {...props} />
      {errors && <p className="field-error" id={name + '-error'}>{errors.join(' ')}</p>}
    </div>
  );
}
