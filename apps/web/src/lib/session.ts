/**
 * A reading session (D-057) lives only on this device: when it began, how long the reader chose
 * (or none, for open-ended), and whether focus mode is on. Nothing about it goes to our servers;
 * the end-of-session summary asks the API what happened since `startedAt`.
 */
export type ReadingSession = { startedAt: string; minutes: number | null; focus: boolean };

const KEY = "reading-session";
const CHANGED = "reading-session-changed";

/** The raw stored value: a stable string, so it can be a useSyncExternalStore snapshot. */
export function readRaw(): string | null {
  try {
    return localStorage.getItem(KEY);
  } catch {
    return null;
  }
}

export function parse(raw: string | null): ReadingSession | null {
  if (!raw) return null;
  try {
    const value = JSON.parse(raw) as ReadingSession;
    return typeof value.startedAt === "string" ? value : null;
  } catch {
    return null;
  }
}

export function save(session: ReadingSession | null): void {
  try {
    if (session) localStorage.setItem(KEY, JSON.stringify(session));
    else localStorage.removeItem(KEY);
  } catch {}
  window.dispatchEvent(new Event(CHANGED));
}

export function subscribe(onChange: () => void): () => void {
  window.addEventListener("storage", onChange);
  window.addEventListener(CHANGED, onChange);
  return () => {
    window.removeEventListener("storage", onChange);
    window.removeEventListener(CHANGED, onChange);
  };
}

/** Whole minutes left, or null for an open-ended session. Never below zero. */
export function minutesLeft(session: ReadingSession, now: number): number | null {
  if (session.minutes === null) return null;
  const end = Date.parse(session.startedAt) + session.minutes * 60_000;
  // Capped at the chosen length: the clock is read to the last quarter-minute, so just after
  // starting it can be a little behind.
  return Math.min(session.minutes, Math.max(0, Math.ceil((end - now) / 60_000)));
}
