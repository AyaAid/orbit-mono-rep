import type { ProjectsApi } from '../types/project';
import { httpApi } from './http';
import { mockApi } from './mock';

export { ApiError } from './errors';

export const api: ProjectsApi = import.meta.env.VITE_USE_MOCK === 'true' ? mockApi : httpApi;
