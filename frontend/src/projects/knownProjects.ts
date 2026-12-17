import type { Instance, InstanceStatus } from '../types/instance';

const STORAGE_KEY = 'orbit.projects';

export interface KnownProject {
  id: string;
  name: string;
  repositoryUrl: string;
  status: InstanceStatus;
  createdAt: number;
}

function isKnownProject(value: unknown): value is KnownProject {
  const project = value as Partial<KnownProject> | null;
  return (
    typeof project?.id === 'string' &&
    typeof project.name === 'string' &&
    typeof project.repositoryUrl === 'string' &&
    typeof project.status === 'string' &&
    typeof project.createdAt === 'number'
  );
}

export function toKnownProject(instance: Instance, createdAt: number): KnownProject {
  return {
    id: instance.id,
    name: instance.name,
    repositoryUrl: instance.repository_url,
    status: instance.status,
    createdAt,
  };
}

/** Returns the projects remembered by this browser, or none if the storage is unavailable or corrupted. */
export function readKnownProjects(): KnownProject[] {
  try {
    const stored: unknown = JSON.parse(localStorage.getItem(STORAGE_KEY) ?? '[]');
    return Array.isArray(stored) ? stored.filter(isKnownProject) : [];
  } catch {
    return [];
  }
}

/** Writes the list, and silently does nothing if the storage is full or blocked. */
export function writeKnownProjects(projects: KnownProject[]): void {
  try {
    localStorage.setItem(STORAGE_KEY, JSON.stringify(projects));
  } catch {
    return;
  }
}

export function rememberProject(instance: Instance, now = Date.now()): void {
  const others = readKnownProjects().filter((project) => project.id !== instance.id);
  writeKnownProjects([toKnownProject(instance, now), ...others]);
}
