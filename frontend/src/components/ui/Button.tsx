import type { AnchorHTMLAttributes, ButtonHTMLAttributes } from 'react';
import { Link, type LinkProps } from 'react-router';
import { classNames } from './classNames';
import styles from './Button.module.css';

type ButtonProps = { variant?: 'primary' | 'secondary' } & (
  | LinkProps
  | (AnchorHTMLAttributes<HTMLAnchorElement> & { href: string; to?: never })
  | (ButtonHTMLAttributes<HTMLButtonElement> & { href?: never; to?: never })
);

export default function Button({ variant = 'primary', className, ...props }: ButtonProps) {
  const classes = classNames(styles.button, styles[variant], className);
  if (props.to !== undefined) return <Link {...props} className={classes} />;
  if (props.href !== undefined) return <a {...props} className={classes} />;
  return <button type="button" {...props} className={classes} />;
}
