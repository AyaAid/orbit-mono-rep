import type { Project, ProjectStatus } from '../types/project';

export type DeploymentStep = Exclude<ProjectStatus, 'FAILED'>;

export const DEPLOYMENT_STEPS: { status: DeploymentStep; caption: string; failure: string }[] = [
  { status: 'QUEUED', caption: "En file d'attente", failure: 'Échec de la mise en file' },
  { status: 'BUILDING', caption: "Build de l'image", failure: 'Échec du build' },
  { status: 'DEPLOYING', caption: 'Ressources Kubernetes', failure: 'Échec du déploiement' },
  { status: 'STARTING', caption: 'Démarrage des pods', failure: 'Échec du démarrage' },
  { status: 'READY', caption: 'En ligne', failure: 'Échec de la mise en ligne' },
];

/** Tells whether a project has reached a status that will no longer change. */
export function isFinished(status: ProjectStatus): boolean {
  return status === 'READY' || status === 'FAILED';
}

/** Guesses the step a failed project stopped at, from whether its image was built. */
export function failedStep({ image }: Project): DeploymentStep {
  return image ? 'DEPLOYING' : 'BUILDING';
}
