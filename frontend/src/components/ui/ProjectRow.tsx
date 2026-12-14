import { Link } from 'react-router';
import iconChevron from '../../assets/icon-chevron-right.svg';
import type { InstanceStatus } from '../../types/instance';
import StatusBadge from './StatusBadge';
import styles from './ProjectRow.module.css';

interface ProjectRowProps {
  to: string;
  name: string;
  repositoryUrl: string;
  status: InstanceStatus;
  date: string;
}

export default function ProjectRow({ to, name, repositoryUrl, status, date }: ProjectRowProps) {
  return (
    <Link className={styles.row} to={to}>
      <span className={styles.info}>
        <span className={styles.name}>{name}</span>
        <span className={styles.repository}>{repositoryUrl}</span>
      </span>
      <StatusBadge status={status} />
      <span className={styles.date}>{date}</span>
      <img src={iconChevron} alt="" />
    </Link>
  );
}
