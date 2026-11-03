"use server";

import { postDecision } from "@/lib/api";
import type { Decision, DecisionResult } from "@/lib/review";
import { readerAccessToken } from "@/lib/supabase/token";

/** Record a review decision. The API checks the reviewer list itself; this checks sign-in. */
export async function decide(edgeId: string, decision: Decision): Promise<DecisionResult | null> {
  const token = await readerAccessToken();
  if (!token) return null;
  return postDecision(token, edgeId, decision);
}
