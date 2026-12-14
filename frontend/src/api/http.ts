import type { CreateInstanceRequest, Instance, InstancesApi } from '../types/instance';
import { toApiError } from './errors';

const BASE = '/api';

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

/** Calls an instance endpoint and sets a missing `error` field to null. */
async function requestInstance(path: string, init?: RequestInit): Promise<Instance> {
  const instance = await request<Instance>(path, init);
  return { ...instance, error: instance.error ?? null };
}

export const httpApi: InstancesApi = {
  createInstance: (input: CreateInstanceRequest) =>
    requestInstance('/instances', { method: 'POST', body: JSON.stringify(input) }),
  getInstance: (id: string) => requestInstance(`/instances/${encodeURIComponent(id)}`),
};
