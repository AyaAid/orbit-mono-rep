import { Fragment } from 'react';
import dotPolling from '../assets/dot-polling.svg';
import dotStopped from '../assets/dot-stopped.svg';
import Card from '../components/ui/Card';
import Step, { type StepState } from '../components/ui/Step';
import { classNames } from '../components/ui/classNames';
import type { Instance, InstanceStatus } from '../types/instance';
import { DEPLOYMENT_STEPS, failedStep, isFinished } from './deployment';
import { POLLING_INTERVAL_MS } from './useProject';
import styles from './DeploymentProgress.module.css';

const REFRESH_LABELS: Partial<Record<InstanceStatus, string>> = {
  READY: 'Terminé · actualisation arrêtée',
  FAILED: 'Arrêté · actualisation arrêtée',
};

function stepState(index: number, reached: number, status: InstanceStatus): StepState {
  if (index < reached || status === 'READY') return 'done';
  if (index > reached) return 'pending';
  return status === 'FAILED' ? 'failed' : 'current';
}

export default function DeploymentProgress({ project }: { project: Instance }) {
  const currentStatus = project.status === 'FAILED' ? failedStep(project) : project.status;
  const reached = DEPLOYMENT_STEPS.findIndex((step) => step.status === currentStatus);
  const refreshLabel =
    REFRESH_LABELS[project.status] ??
    `Actualisation automatique toutes les ${POLLING_INTERVAL_MS / 1000} s`;

  return (
    <Card className={styles.progress}>
      <header className={styles.header}>
        <h2>Progression du déploiement</h2>
        <p>
          <img src={isFinished(project.status) ? dotStopped : dotPolling} alt="" />
          {refreshLabel}
        </p>
      </header>
      <ol className={styles.stepper}>
        {DEPLOYMENT_STEPS.map(({ status, caption, failure }, index) => {
          const state = stepState(index, reached, project.status);
          return (
            <Fragment key={status}>
              {index > 0 && (
                <li
                  className={classNames(styles.connector, index <= reached && styles.connectorDone)}
                  aria-hidden="true"
                />
              )}
              <Step
                state={state}
                label={status}
                caption={state === 'failed' ? failure : caption}
                isReached={index === reached}
              />
            </Fragment>
          );
        })}
      </ol>
    </Card>
  );
}
