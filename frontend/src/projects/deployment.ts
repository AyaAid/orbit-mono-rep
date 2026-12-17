import type { Instance, InstanceStatus } from '../types/instance';

export type DeploymentStep = Exclude<InstanceStatus, 'FAILED'>;

export const DEPLOYMENT_STEPS: { status: DeploymentStep; caption: string; failure: string }[] = [
  { status: 'QUEUED', caption: "En file d'attente", failure: 'Échec de la mise en file' },
  { status: 'BUILDING', caption: "Build de l'image", failure: 'Échec du build' },
  { status: 'DEPLOYING', caption: 'Ressources Kubernetes', failure: 'Échec du déploiement' },
  { status: 'STARTING', caption: 'Démarrage des pods', failure: 'Échec du démarrage' },
  { status: 'READY', caption: 'En ligne', failure: 'Échec de la mise en ligne' },
];

export function isFinished(status: InstanceStatus): boolean {
  return status === 'READY' || status === 'FAILED';
}

export function failedStep({ failed_step }: Instance): DeploymentStep | null {
  return failed_step && failed_step !== 'FAILED' ? failed_step : null;
}
