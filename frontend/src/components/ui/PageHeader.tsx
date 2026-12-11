import type { ReactNode } from 'react';
import Breadcrumb from './Breadcrumb';
import { classNames } from './classNames';
import styles from './PageHeader.module.css';

interface PageHeaderProps {
  title: string;
  breadcrumb?: string;
  badge?: ReactNode;
  children: ReactNode;
}

export default function PageHeader({ title, breadcrumb, badge, children }: PageHeaderProps) {
  return (
    <header className={classNames(styles.header, Boolean(badge) && styles.withBadge)}>
      {breadcrumb && <Breadcrumb current={breadcrumb} />}
      {badge ? (
        <div className={styles.titleRow}>
          <h1>{title}</h1>
          {badge}
        </div>
      ) : (
        <h1>{title}</h1>
      )}
      <p>{children}</p>
    </header>
  );
}
