/**
 * Shapes of the guide's writing, shared by server and client code. Kept apart from api.ts so
 * client components can use them without pulling in the cached server fetches.
 */

export type Level = "beginner" | "intermediate" | "advanced";
export const LEVELS: Level[] = ["beginner", "intermediate", "advanced"];

/** One block of the guide's writing: the source's words, the guide's own, or labelled notes. */
export type GuideBlock =
  | { kind: "quote"; ref: string; text: string }
  | { kind: "interpretation"; text: string; refs: string[] }
  | { kind: "disagreement"; text: string }
  | { kind: "background"; text: string };

/** A part's reviewed orientations, by level; levels without one are missing. */
export type Summaries = Partial<Record<Level, GuideBlock[]>>;
