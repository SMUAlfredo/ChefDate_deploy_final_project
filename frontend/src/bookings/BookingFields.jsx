import React from 'react';

const contactFields = [
  { name: 'customer_name', label: 'Full name', autoComplete: 'name', maxLength: 150 },
  { name: 'customer_email', label: 'Email', type: 'email', autoComplete: 'email', maxLength: 254 },
  { name: 'customer_phone', label: 'Phone', type: 'tel', autoComplete: 'tel', maxLength: 32 },
];

const eventFields = [
  { name: 'event_address', label: 'Event address', autoComplete: 'street-address', maxLength: 255, wide: true },
  { name: 'event_at', label: 'Date and time', type: 'datetime-local', hint: 'Uses your device’s time zone.' },
  { name: 'guest_count', label: 'Guests', type: 'number', min: 1, max: 2147483647, step: 1 },
  { name: 'cuisine_type', label: 'Preferred cuisine', maxLength: 100 },
  { name: 'allergy_notes', label: 'Allergy notes', maxLength: 1000, multiline: true, wide: true },
];

const fieldMessages = {
  required: 'This field is required.',
  invalid: 'Enter a valid value.',
  invalid_type: 'Enter a valid value.',
  invalid_characters: 'Remove unsupported control characters.',
  invalid_name: 'Enter a name with letters and without digits.',
  invalid_phone: 'Enter a phone number with 7 to 15 digits.',
  past_event: 'Choose a future date and time.',
  invalid_event_time: 'Enter a valid date and time for your time zone.',
  min_value: 'Enter a number of guests greater than zero.',
  max_value: 'Enter a smaller number.',
  max_length: 'Shorten this value and try again.',
  unknown_chef: 'This chef is no longer available. Choose another chef.',
  cuisine_mismatch: 'Choose a chef who matches the preferred cuisine.',
};

function FieldErrors({ id, errors }) {
  return (
    <p className="field-error" id={id}>
      {errors.map((code) => fieldMessages[code] ?? 'Check this value.').join(' ')}
    </p>
  );
}

function Field({ name, label, hint, wide, multiline, errors, ...inputProps }) {
  const errorId = errors?.length ? `${name}-error` : undefined;
  const hintId = hint ? `${name}-hint` : undefined;
  const Control = multiline ? 'textarea' : 'input';

  return (
    <div className={wide ? 'field field--wide' : 'field'}>
      <label htmlFor={name}>{label}{multiline && <span className="optional"> (optional)</span>}</label>
      <Control
        id={name}
        name={name}
        required={!multiline}
        rows={multiline ? 3 : undefined}
        aria-invalid={errorId ? true : undefined}
        aria-describedby={[hintId, errorId].filter(Boolean).join(' ') || undefined}
        {...inputProps}
      />
      {hint && <p className="field-hint" id={hintId}>{hint}</p>}
      {errorId && <FieldErrors id={errorId} errors={errors} />}
    </div>
  );
}

const sections = [
  { legend: 'Contact details', fields: contactFields },
  { legend: 'Event details', fields: eventFields },
];

function PreferredCuisine({ label, name, chef, chefErrors, needsCuisine, errors, onBrowse }) {
  const errorId = needsCuisine || errors?.length ? 'cuisine_type-error' : undefined;
  const chefErrorId = chefErrors?.length ? 'preferred_chef_slug-error' : undefined;

  return (
    <div className="field">
      <button
        type="button"
        className="browse-cuisines"
        aria-invalid={errorId || chefErrorId ? true : undefined}
        aria-describedby={[errorId, chefErrorId].filter(Boolean).join(' ') || undefined}
        onClick={onBrowse}
      >
        {name ? `${label}: ${name}` : label}
      </button>
      {chef && <p className="field-hint">Preferred chef: {chef}</p>}
      {chefErrorId && <FieldErrors id={chefErrorId} errors={chefErrors} />}
      {needsCuisine
        ? <p className="field-error" id={errorId} role="alert">Choose a preferred cuisine.</p>
        : errorId && <FieldErrors id={errorId} errors={errors} />}
    </div>
  );
}

export function BookingFields({ errors, preferredCuisine, preferredChef, chefErrors, needsCuisine, onBrowseCuisines }) {
  return sections.map(({ legend, fields }) => (
    <fieldset key={legend}>
      <legend>{legend}</legend>
      <div className="fields">
        {fields.map((field) => field.name === 'cuisine_type' ? (
          <PreferredCuisine
            key={field.name}
            label={field.label}
            name={preferredCuisine}
            chef={preferredChef}
            chefErrors={chefErrors}
            needsCuisine={needsCuisine}
            errors={errors?.[field.name]}
            onBrowse={onBrowseCuisines}
          />
        ) : <Field key={field.name} {...field} errors={errors?.[field.name]} />)}
      </div>
    </fieldset>
  ));
}
// VA
