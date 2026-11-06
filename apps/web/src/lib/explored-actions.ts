"use server";

import { postExplored, postReading, type ExploredResult } from "@/lib/api";
import { readerAccessToken } from "@/lib/supabase/token";

/** Record that the signed-in reader explored an idea; null for signed-out readers. */
export async function markExplored(nodeId: string, how: "seen" | "read"): Promise<ExploredResult | null> {
  const token = await readerAccessToken();
  return token ? postExplored(token, nodeId, how) : null;
}

/** Record the part the signed-in reader just opened: Today's "continue reading", and their map. */
export async function recordReading(workId: string, partKey: string): Promise<void> {
  const token = await readerAccessToken();
  if (token) await postReading(token, workId, partKey);
}
