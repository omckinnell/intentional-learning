"use server";

import { askCompanion, type AskResponse } from "@/lib/api";
import { signInConfigured } from "@/lib/supabase/config";
import { createSupabaseServerClient } from "@/lib/supabase/server";

export type AskOutcome =
  | { ok: true; question: string; data: AskResponse }
  | { ok: false; question: string; problem: "sign-in" | "length" | "unavailable" | "failed" };

/** Ask the guide a question about the part being read. Checks sign-in itself, as every action must. */
export async function askGuide(
  workId: string,
  partKey: string,
  question: string,
): Promise<AskOutcome> {
  const trimmed = question.trim();
  if (trimmed.length < 3 || trimmed.length > 500) return { ok: false, question, problem: "length" };
  if (!signInConfigured) return { ok: false, question, problem: "sign-in" };

  const supabase = await createSupabaseServerClient();
  const { data } = await supabase.auth.getClaims();
  const { data: session } = await supabase.auth.getSession();
  if (!data?.claims || !session.session) return { ok: false, question, problem: "sign-in" };

  const result = await askCompanion(session.session.access_token, workId, partKey, trimmed);
  if (result.ok) return { ok: true, question: trimmed, data: result.data };
  if (result.status === 401) return { ok: false, question, problem: "sign-in" };
  if (result.status === 503) return { ok: false, question, problem: "unavailable" };
  // The API logs and pays for a failed answer either way; the reader just sees a calm retry.
  console.error("companion answer failed:", result.status);
  return { ok: false, question, problem: "failed" };
}
