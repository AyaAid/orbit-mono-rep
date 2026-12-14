export type ProjectStatus = 'QUEUED' | 'BUILDING' | 'DEPLOYING' | 'STARTING' | 'READY' | 'FAILED';

export interface Project {
  id: string;
  name: string;
  repository_url: string;
  status: ProjectStatus;
  url: string | null;
  image: string | null;
  error: string | null;
}

export interface CreateProjectRequest {
  name: string;
  repository_url: string;
  port?: number;
}

export interface ProjectsApi {
  createProject: (request: CreateProjectRequest) => Promise<Project>;
  getProject: (id: string) => Promise<Project>;
}

export type ProjectField = keyof CreateProjectRequest;

export type FieldErrors = Partial<Record<ProjectField, string>>;
