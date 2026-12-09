import dotBuilding from '../assets/dot-building.svg';
import dotDeploying from '../assets/dot-deploying.svg';
import dotQueued from '../assets/dot-queued.svg';
import dotReady from '../assets/dot-ready.svg';
import dotStarting from '../assets/dot-starting.svg';
import type { ProjectStatus } from '../types/project';

type PipelineStatus = Exclude<ProjectStatus, 'FAILED'>;

const DOTS: Record<PipelineStatus, string> = {
  QUEUED: dotQueued,
  BUILDING: dotBuilding,
  DEPLOYING: dotDeploying,
  STARTING: dotStarting,
  READY: dotReady,
};

/** Renders a project status as a coloured badge. */
export default function StatusBadge({ status }: { status: PipelineStatus }) {
  return (
    <span className={`badge badge-${status.toLowerCase()}`}>
      <img src={DOTS[status]} alt="" />
      {status}
    </span>
  );
}
