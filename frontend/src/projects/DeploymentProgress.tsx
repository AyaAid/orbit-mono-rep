import { Fragment } from 'react';
import iconCheck from '../assets/icon-check.svg';
import iconCross from '../assets/icon-cross.svg';
import dotPolling from '../assets/dot-polling.svg';
import dotStopped from '../assets/dot-stopped.svg';
import stepCurrent from '../assets/step-current.svg';
import type { Project, ProjectStatus } from '../types/project';
import { DEPLOYMENT_STEPS, failedStep, isFinished } from './deployment';
import { POLLING_INTERVAL_MS } from './useProject';

type StepState = 'done' | 'current' | 'pending' | 'failed';

const REFRESH_LABELS: Partial<Record<ProjectStatus, string>> = {
  READY: 'Terminé · actualisation arrêtée',
  FAILED: 'Arrêté · actualisation arrêtée',
};

/** Returns how a step is drawn, given the step the project has reached. */
function stepState(index: number, reached: number, status: ProjectStatus): StepState {
  if (index < reached || status === 'READY') return 'done';
  if (index > reached) return 'pending';
  return status === 'FAILED' ? 'failed' : 'current';
}

/** Renders the round marker of a step. */
function StepIndicator({ state }: { state: StepState }) {
  return (
    <span className={`step-indicator step-indicator-${state}`}>
      {state === 'done' && <img src={iconCheck} alt="" />}
      {state === 'failed' && <img src={iconCross} alt="" />}
      {state === 'current' && <img src={stepCurrent} alt="" />}
    </span>
  );
}

/** Renders the deployment steps of a project and whether the page is still refreshing. */
export default function DeploymentProgress({ project }: { project: Project }) {
  const currentStatus = project.status === 'FAILED' ? failedStep(project) : project.status;
  const reached = DEPLOYMENT_STEPS.findIndex((step) => step.status === currentStatus);
  const refreshLabel =
    REFRESH_LABELS[project.status] ??
    `Actualisation automatique toutes les ${POLLING_INTERVAL_MS / 1000} s`;

  return (
    <section className="card progress">
      <header className="progress-header">
        <h2>Progression du déploiement</h2>
        <p>
          <img src={isFinished(project.status) ? dotStopped : dotPolling} alt="" />
          {refreshLabel}
        </p>
      </header>
      <ol className="stepper">
        {DEPLOYMENT_STEPS.map(({ status, caption, failure }, index) => {
          const state = stepState(index, reached, project.status);
          return (
            <Fragment key={status}>
              {index > 0 && (
                <li
                  className={index <= reached ? 'connector connector-done' : 'connector'}
                  aria-hidden="true"
                />
              )}
              <li
                className={`step step-${state}`}
                aria-current={index === reached ? 'step' : undefined}
              >
                <StepIndicator state={state} />
                <span className="step-label">{status}</span>
                <span className="step-caption">{state === 'failed' ? failure : caption}</span>
              </li>
            </Fragment>
          );
        })}
      </ol>
    </section>
  );
}
