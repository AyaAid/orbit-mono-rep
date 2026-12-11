import type { ReactNode } from 'react';
import iconAlert from '../../assets/icon-alert.svg';
import styles from './AlertBanner.module.css';

interface AlertBannerProps {
  title: string;
  children: ReactNode;
  action?: ReactNode;
}

export default function AlertBanner({ title, children, action }: AlertBannerProps) {
  return (
    <section className={styles.banner} role="alert">
      <img src={iconAlert} alt="" />
      <div className={styles.content}>
        <h1>{title}</h1>
        <p>{children}</p>
      </div>
      {action}
    </section>
  );
}
