import type { CreateProjectRequest, Project, ProjectStatus, ProjectsApi } from '../types/project';
import { ApiError } from './errors';

const STEP_DURATION_MS = 3000;
const SUCCESS_STEPS: ProjectStatus[] = ['QUEUED', 'BUILDING', 'DEPLOYING', 'STARTING', 'READY'];
const FAILURE_STEPS: ProjectStatus[] = ['QUEUED', 'BUILDING', 'FAILED'];

interface StoredProject {
  request: CreateProjectRequest;
  createdAt: number;
}

const projects = new Map<string, StoredProject>();

/** Returns the status a mock project has reached since its creation. */
function currentStatus({ request, createdAt }: StoredProject): ProjectStatus {
  const steps = request.name.includes('fail') ? FAILURE_STEPS : SUCCESS_STEPS;
  const elapsedSteps = Math.floor((Date.now() - createdAt) / STEP_DURATION_MS);
  return steps[Math.min(elapsedSteps, steps.length - 1)];
}

/** Builds the project as the API contract would return it. */
function toProject(id: string, stored: StoredProject): Project {
  const { name, repository_url } = stored.request;
  const status = currentStatus(stored);
  const isBuilt = status === 'DEPLOYING' || status === 'STARTING' || status === 'READY';
  return {
    id,
    name,
    repository_url,
    status,
    url: status === 'READY' ? `https://${id}.paas.local` : null,
    image: isBuilt ? `registry.local:5000/${name}:${id}` : null,
    error: status === 'FAILED' ? 'Docker build failed' : null,
  };
}

/** Throws the 422 or 400 error that a trigger value asks the mock to simulate. */
function rejectSimulatedInvalidRequest({ name, repository_url }: CreateProjectRequest): void {
  if (name.includes('invalid')) {
    const message = 'Nom refusé par l’API.';
    throw new ApiError(422, message, { name: message });
  }
  if (repository_url.includes('unsupported')) {
    const message = 'Dépôt non supporté par l’API.';
    throw new ApiError(400, message, { repository_url: message });
  }
}

export const mockApi: ProjectsApi = {
  /** Registers a simulated project and returns it as queued. */
  createProject: async (request: CreateProjectRequest) => {
    rejectSimulatedInvalidRequest(request);
    const id = Math.random().toString(36).slice(2, 10);
    const stored = { request: { ...request }, createdAt: Date.now() };
    projects.set(id, stored);
    return toProject(id, stored);
  },
  /** Returns the current state of a simulated project, or throws a 404 ApiError. */
  getProject: async (id: string) => {
    const stored = projects.get(id);
    if (!stored) {
      throw new ApiError(404, `Project ${id} not found`);
    }
    return toProject(id, stored);
  },
};
