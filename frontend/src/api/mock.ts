import type {
  CreateInstanceRequest,
  Instance,
  InstanceStatus,
  InstancesApi,
} from '../types/instance';
import { ApiError } from './errors';

const STEP_DURATION_MS = 3000;
const SUCCESS_STEPS: InstanceStatus[] = ['QUEUED', 'BUILDING', 'DEPLOYING', 'STARTING', 'READY'];
const FAILURE_STEPS: InstanceStatus[] = ['QUEUED', 'BUILDING', 'FAILED'];

interface StoredInstance {
  request: CreateInstanceRequest;
  createdAt: number;
}

const instances = new Map<string, StoredInstance>();

function currentStatus({ request, createdAt }: StoredInstance): InstanceStatus {
  const steps = request.name.includes('fail') ? FAILURE_STEPS : SUCCESS_STEPS;
  const elapsedSteps = Math.floor((Date.now() - createdAt) / STEP_DURATION_MS);
  return steps[Math.min(elapsedSteps, steps.length - 1)];
}

function toInstance(id: string, stored: StoredInstance): Instance {
  const { name, repository_url } = stored.request;
  const status = currentStatus(stored);
  const isBuilt = status === 'DEPLOYING' || status === 'STARTING' || status === 'READY';
  return {
    id,
    name,
    repository_url,
    environment_id: `env-${id}`,
    project_id: `proj-${id}`,
    status,
    url: status === 'READY' ? `https://${id}.paas.local` : null,
    image: isBuilt ? `registry.local:5000/${name}:${id}` : null,
    error: status === 'FAILED' ? 'Docker build failed' : null,
    namespace: status === 'READY' ? `${name}-${id}` : null,
    failed_step: status === 'FAILED' ? 'BUILDING' : null,
    created_at: new Date(stored.createdAt).toISOString(),
  };
}

/** Throws the 422 or 400 error that a trigger value asks the mock to simulate. */
function rejectSimulatedInvalidRequest({ name, repository_url }: CreateInstanceRequest): void {
  if (name.includes('invalid')) {
    const message = 'Nom refusé par l’API.';
    throw new ApiError(422, message, { name: message });
  }
  if (repository_url.includes('unsupported')) {
    const message = 'Dépôt non supporté par l’API.';
    throw new ApiError(400, message, { repository_url: message });
  }
}

export const mockApi: InstancesApi = {
  createInstance: async (request: CreateInstanceRequest) => {
    rejectSimulatedInvalidRequest(request);
    const id = Math.random().toString(36).slice(2, 10);
    const stored = { request: { ...request }, createdAt: Date.now() };
    instances.set(id, stored);
    return toInstance(id, stored);
  },
  getInstance: async (id: string) => {
    const stored = instances.get(id);
    if (!stored) {
      throw new ApiError(404, `Instance ${id} not found`);
    }
    return toInstance(id, stored);
  },
};
