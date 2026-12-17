const SECOND = 1000;
const MINUTE = 60 * SECOND;
const HOUR = 60 * MINUTE;
const DAY = 24 * HOUR;
const JUST_NOW_MS = 5 * SECOND;

export function formatElapsedTime(from: number, now: number): string {
  const elapsed = Math.max(0, now - from);
  if (elapsed < JUST_NOW_MS) return 'À l’instant';
  if (elapsed < MINUTE) return `Il y a ${Math.floor(elapsed / SECOND)} s`;
  if (elapsed < HOUR) return `Il y a ${Math.floor(elapsed / MINUTE)} min`;
  if (elapsed < DAY) return `Il y a ${Math.floor(elapsed / HOUR)} h`;
  return `Il y a ${Math.floor(elapsed / DAY)} j`;
}
