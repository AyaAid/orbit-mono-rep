import type { InputHTMLAttributes } from 'react';

interface TextFieldProps extends InputHTMLAttributes<HTMLInputElement> {
  id: string;
  label: string;
  helper: string;
  error?: string;
}

/** Renders a labelled input with its helper text or error message. */
export default function TextField({ id, label, helper, error, ...inputProps }: TextFieldProps) {
  const messageId = `${id}-message`;
  return (
    <div className="field">
      <label htmlFor={id}>{label}</label>
      <input id={id} aria-invalid={Boolean(error)} aria-describedby={messageId} {...inputProps} />
      <p id={messageId} className={error ? 'field-error' : 'field-helper'} aria-live="polite">
        {error ?? helper}
      </p>
    </div>
  );
}
