import type { InputHTMLAttributes } from 'react';
import styles from './TextField.module.css';

interface TextFieldProps extends InputHTMLAttributes<HTMLInputElement> {
  id: string;
  label: string;
  helper: string;
  error?: string;
}

export default function TextField({ id, label, helper, error, ...inputProps }: TextFieldProps) {
  const messageId = `${id}-message`;
  return (
    <div className={styles.field}>
      <label htmlFor={id}>{label}</label>
      <input id={id} aria-invalid={Boolean(error)} aria-describedby={messageId} {...inputProps} />
      <p id={messageId} className={error ? styles.error : styles.helper} aria-live="polite">
        {error ?? helper}
      </p>
    </div>
  );
}
