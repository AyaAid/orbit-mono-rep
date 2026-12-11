import { useEffect, useState } from 'react';
import { api, ApiError } from '../api/client';
import type { Project } from '../types/project';
import { isFinished } from './deployment';

export const POLLING_INTERVAL_MS = 3000;

export type ProjectState =
  | { kind: 'loading' }
  | { kind: 'loaded'; project: Project }
  | { kind: 'notFound' }
  | { kind: 'failedToLoad'; httpStatus: number | null };

/** Loads a project and refreshes it until its deployment is finished. */
export function useProject(id: string) {
  const [state, setState] = useState<ProjectState>({ kind: 'loading' });
  const [attempt, setAttempt] = useState(0);

  /** Fetches the project, then schedules the next refresh while it can still change. */
  useEffect(() => {
    let isCancelled = false;
    let hasLoaded = false;
    let timer: number | undefined;

    /** Requests the project once and records the outcome. */
    async function load(): Promise<void> {
      try {
        const project = await api.getProject(id);
        if (isCancelled) return;
        hasLoaded = true;
        setState({ kind: 'loaded', project });
        if (!isFinished(project.status)) timer = window.setTimeout(load, POLLING_INTERVAL_MS);
      } catch (error) {
        if (isCancelled) return;
        const httpStatus = error instanceof ApiError ? error.status : null;
        if (httpStatus === 404) setState({ kind: 'notFound' });
        else if (hasLoaded) timer = window.setTimeout(load, POLLING_INTERVAL_MS);
        else setState({ kind: 'failedToLoad', httpStatus });
      }
    }

    void load();
    return () => {
      isCancelled = true;
      window.clearTimeout(timer);
    };
  }, [id, attempt]);

  /** Loads the project again after a failure. */
  function retry(): void {
    setState({ kind: 'loading' });
    setAttempt((count) => count + 1);
  }

  return { state, retry };
}
