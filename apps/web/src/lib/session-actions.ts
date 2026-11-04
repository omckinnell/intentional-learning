"use server";

import { getExplore, getSessionSummary, type Explore, type SessionSummary } from "@/lib/api";
import { readerAccessToken } from "@/lib/supabase/token";

export type SessionEnd =
  | { signedIn: false }
  | {
      signedIn: true;
      summary: SessionSummary | null;
      /** One suggested next step: Explore's first suggestion, saved for later, never opened. */
      next: Explore["suggestions"][number] | null;
    };

export async function endOfSession(since: string): Promise<SessionEnd> {
  const token = await readerAccessToken();
  if (!token) return { signedIn: false };
  const [summary, explore] = await Promise.all([
    getSessionSummary(token, since),
    getExplore(token).catch(() => null),
  ]);
  return { signedIn: true, summary, next: explore?.suggestions[0] ?? null };
}
