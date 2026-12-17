import { useEffect, useState } from 'react';
import { api, ApiError } from '../api/client';
import { isFinished } from './deployment';
import {
  readKnownProjects,
  toKnownProject,
  writeKnownProjects,
  type KnownProject,
} from './knownProjects';
import { NOT_FOUND_STATUSES, POLLING_INTERVAL_MS } from './useProject';

export interface LoadFailure {
  httpStatus: number | null;
}

/** Lists the projects remembered by this browser and refreshes their status until they are all finished. */
export function useKnownProjects() {
  const [projects, setProjects] = useState<KnownProject[]>(readKnownProjects);
  const [failure, setFailure] = useState<LoadFailure | null>(null);
  const [now, setNow] = useState(Date.now);
  const [attempt, setAttempt] = useState(0);

  useEffect(() => {
    let isCancelled = false;
    let timer: number | undefined;

    async function refresh(): Promise<void> {
      const known = readKnownProjects();
      const results = await Promise.allSettled(known.map(({ id }) => api.getInstance(id)));
      if (isCancelled) return;

      const kept: KnownProject[] = [];
      let loadFailure: LoadFailure | null = null;
      for (const [index, result] of results.entries()) {
        const project = known[index];
        if (result.status === 'fulfilled') {
          kept.push(toKnownProject(result.value, project.createdAt));
          continue;
        }
        const httpStatus = result.reason instanceof ApiError ? result.reason.status : null;
        if (httpStatus !== null && NOT_FOUND_STATUSES.includes(httpStatus)) continue;
        kept.push(project);
        loadFailure = { httpStatus };
      }

      writeKnownProjects(kept);
      setProjects(kept);
      setNow(Date.now());
      setFailure(loadFailure);
      if (!loadFailure && kept.some(({ status }) => !isFinished(status))) {
        timer = window.setTimeout(refresh, POLLING_INTERVAL_MS);
      }
    }

    void refresh();
    return () => {
      isCancelled = true;
      window.clearTimeout(timer);
    };
  }, [attempt]);

  function retry(): void {
    setAttempt((count) => count + 1);
  }

  return { projects, failure, now, retry };
}
