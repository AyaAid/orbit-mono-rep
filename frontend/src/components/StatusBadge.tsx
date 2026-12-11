import dotBuilding from '../assets/dot-building.svg';
import dotDeploying from '../assets/dot-deploying.svg';
import dotFailed from '../assets/dot-failed.svg';
import dotQueued from '../assets/dot-queued.svg';
import dotReady from '../assets/dot-ready.svg';
import dotStarting from '../assets/dot-starting.svg';
import type { ProjectStatus } from '../types/project';

const DOTS: Record<ProjectStatus, string> = {
  QUEUED: dotQueued,
  BUILDING: dotBuilding,
  DEPLOYING: dotDeploying,
  STARTING: dotStarting,
  READY: dotReady,
  FAILED: dotFailed,
};

/** Renders a project status as a coloured badge. */
export default function StatusBadge({ status }: { status: ProjectStatus }) {
  return (
    <span className={`badge badge-${status.toLowerCase()}`}>
      <img src={DOTS[status]} alt="" />
      {status}
    </span>
  );
}
