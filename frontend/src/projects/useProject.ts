import { useEffect, useState } from 'react';
import { api, ApiError } from '../api/client';
import type { Instance } from '../types/instance';
import { isFinished } from './deployment';

export const POLLING_INTERVAL_MS = 3000;

/** The backend answers 422, not 404, when the identifier is not even a valid one. */
export const NOT_FOUND_STATUSES = [404, 422];

export type ProjectState =
  | { kind: 'loading' }
  | { kind: 'loaded'; project: Instance }
  | { kind: 'notFound' }
  | { kind: 'failedToLoad'; httpStatus: number | null };

/** Loads a project and refreshes it until its deployment is finished. */
export function useProject(id: string) {
  const [state, setState] = useState<ProjectState>({ kind: 'loading' });
  const [attempt, setAttempt] = useState(0);

  useEffect(() => {
    let isCancelled = false;
    let hasLoaded = false;
    let timer: number | undefined;

    async function load(): Promise<void> {
      try {
        const project = await api.getInstance(id);
        if (isCancelled) return;
        hasLoaded = true;
        setState({ kind: 'loaded', project });
        if (!isFinished(project.status)) timer = window.setTimeout(load, POLLING_INTERVAL_MS);
      } catch (error) {
        if (isCancelled) return;
        const httpStatus = error instanceof ApiError ? error.status : null;
        if (httpStatus !== null && NOT_FOUND_STATUSES.includes(httpStatus)) {
          setState({ kind: 'notFound' });
        } else if (hasLoaded) timer = window.setTimeout(load, POLLING_INTERVAL_MS);
        else setState({ kind: 'failedToLoad', httpStatus });
      }
    }

    void load();
    return () => {
      isCancelled = true;
      window.clearTimeout(timer);
    };
  }, [id, attempt]);

  function retry(): void {
    setState({ kind: 'loading' });
    setAttempt((count) => count + 1);
  }

  return { state, retry };
}
