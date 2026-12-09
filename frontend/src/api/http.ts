import type { CreateProjectRequest, Project, ProjectsApi } from '../types/project';
import { toApiError } from './errors';

const BASE = '/api';

/** Calls the API and returns the parsed JSON, or throws an ApiError. */
async function request<T>(path: string, init?: RequestInit): Promise<T> {
  const res = await fetch(`${BASE}${path}`, {
    headers: { 'Content-Type': 'application/json' },
    ...init,
  });
  if (!res.ok) {
    const text = await res.text().catch(() => '');
    throw toApiError(res.status, text, res.statusText);
  }
  return res.json() as Promise<T>;
}

/** Calls a project endpoint and sets a missing `error` field to null. */
async function requestProject(path: string, init?: RequestInit): Promise<Project> {
  const project = await request<Project>(path, init);
  return { ...project, error: project.error ?? null };
}

export const httpApi: ProjectsApi = {
  /** Sends the project creation request to the API. */
  createProject: (input: CreateProjectRequest) =>
    requestProject('/projects', { method: 'POST', body: JSON.stringify(input) }),
  /** Fetches the current state of a project by its id. */
  getProject: (id: string) => requestProject(`/projects/${encodeURIComponent(id)}`),
};
