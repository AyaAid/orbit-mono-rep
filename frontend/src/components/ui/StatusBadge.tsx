import dotBuilding from '../../assets/dot-building.svg';
import dotDeploying from '../../assets/dot-deploying.svg';
import dotFailed from '../../assets/dot-failed.svg';
import dotQueued from '../../assets/dot-queued.svg';
import dotReady from '../../assets/dot-ready.svg';
import dotStarting from '../../assets/dot-starting.svg';
import type { InstanceStatus } from '../../types/instance';
import { classNames } from './classNames';
import styles from './StatusBadge.module.css';

const DOTS: Record<InstanceStatus, string> = {
  QUEUED: dotQueued,
  BUILDING: dotBuilding,
  DEPLOYING: dotDeploying,
  STARTING: dotStarting,
  READY: dotReady,
  FAILED: dotFailed,
};

export default function StatusBadge({ status }: { status: InstanceStatus }) {
  return (
    <span className={classNames(styles.badge, styles[status.toLowerCase()])}>
      <img src={DOTS[status]} alt="" />
      {status}
    </span>
  );
}
