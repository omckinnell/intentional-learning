"use server";

import { explainConnection } from "@/lib/api";
import type { ConnectExplanation } from "@/lib/guide";
import { readerAccessToken } from "@/lib/supabase/token";

/** Ask the guide to explain how two ideas connect. Checks sign-in itself. */
export async function explainIdeas(start: string, end: string): Promise<ConnectExplanation | null> {
  const token = await readerAccessToken();
  if (!token) return null;
  return explainConnection(token, start, end);
}
