export type InstanceStatus = 'QUEUED' | 'BUILDING' | 'DEPLOYING' | 'STARTING' | 'READY' | 'FAILED';

export interface Instance {
  id: string;
  name: string;
  repository_url: string;
  environment_id: string;
  project_id: string;
  status: InstanceStatus;
  url: string | null;
  image: string | null;
  error: string | null;
  namespace: string | null;
  failed_step: InstanceStatus | null;
  created_at: string;
}

export interface CreateInstanceRequest {
  name: string;
  repository_url: string;
  port?: number;
}

export interface InstancesApi {
  createInstance: (request: CreateInstanceRequest) => Promise<Instance>;
  getInstance: (id: string) => Promise<Instance>;
}

export type InstanceField = keyof CreateInstanceRequest;

export type FieldErrors = Partial<Record<InstanceField, string>>;
