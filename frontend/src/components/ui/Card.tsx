import type { ComponentPropsWithoutRef, ElementType } from 'react';
import { classNames } from './classNames';
import styles from './Card.module.css';

type CardProps<T extends ElementType> = { as?: T } & ComponentPropsWithoutRef<T>;

export default function Card<T extends ElementType = 'section'>({
  as,
  className,
  ...props
}: CardProps<T>) {
  const Element: ElementType = as ?? 'section';
  return <Element {...props} className={classNames(styles.card, className)} />;
}
