"use server";

import { askCompanion, explainHighlight, type AskResponse } from "@/lib/api";
import { signInConfigured } from "@/lib/supabase/config";
import { createSupabaseServerClient } from "@/lib/supabase/server";

export type Problem = "sign-in" | "length" | "not-in-passage" | "unavailable" | "failed";

/** One entry in the guide's Ask history: a question, or a highlight to explain. */
export type AskOutcome = { question: string; highlightRef?: string } & (
  | { ok: true; data: AskResponse }
  | { ok: false; problem: Problem }
);

/** The reader's verified token, or null. Every action checks this itself. */
async function accessToken(): Promise<string | null> {
  if (!signInConfigured) return null;
  const supabase = await createSupabaseServerClient();
  const { data } = await supabase.auth.getClaims();
  const { data: session } = await supabase.auth.getSession();
  return data?.claims && session.session ? session.session.access_token : null;
}

function problemFor(status: number): Problem {
  if (status === 401) return "sign-in";
  if (status === 422) return "not-in-passage";
  if (status === 503) return "unavailable";
  // The API logs and pays for a failed answer either way; the reader just sees a calm retry.
  console.error("companion call failed:", status);
  return "failed";
}

/** Ask the guide a question about the part being read. */
export async function askGuide(workId: string, partKey: string, question: string): Promise<AskOutcome> {
  const trimmed = question.trim();
  if (trimmed.length < 3 || trimmed.length > 500) return { ok: false, question, problem: "length" };
  const token = await accessToken();
  if (!token) return { ok: false, question, problem: "sign-in" };

  const result = await askCompanion(token, workId, partKey, trimmed);
  return result.ok
    ? { ok: true, question: trimmed, data: result.data }
    : { ok: false, question: trimmed, problem: problemFor(result.status) };
}

/** Ask the guide to explain words highlighted in one passage. */
export async function explainGuide(
  workId: string,
  partKey: string,
  ref: string,
  text: string,
): Promise<AskOutcome> {
  const highlight = text.trim();
  const entry = { question: highlight, highlightRef: ref };
  if (!highlight || highlight.length > 600) return { ...entry, ok: false, problem: "length" };
  const token = await accessToken();
  if (!token) return { ...entry, ok: false, problem: "sign-in" };

  const result = await explainHighlight(token, workId, partKey, ref, highlight);
  return result.ok
    ? { ...entry, ok: true, data: result.data }
    : { ...entry, ok: false, problem: problemFor(result.status) };
}
