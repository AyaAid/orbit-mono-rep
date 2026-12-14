import type { InstancesApi } from '../types/instance';
import { httpApi } from './http';
import { mockApi } from './mock';

export { ApiError } from './errors';

export const api: InstancesApi = import.meta.env.VITE_USE_MOCK === 'true' ? mockApi : httpApi;
