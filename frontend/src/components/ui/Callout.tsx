import type { ReactNode } from 'react';
import iconInfo from '../../assets/icon-info.svg';
import styles from './Callout.module.css';

export default function Callout({ children }: { children: ReactNode }) {
  return (
    <div className={styles.callout}>
      <img src={iconInfo} alt="" />
      <p>{children}</p>
    </div>
  );
}
