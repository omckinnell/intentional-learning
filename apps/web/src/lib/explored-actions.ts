"use server";

import { postExplored } from "@/lib/api";
import { readerAccessToken } from "@/lib/supabase/token";

/** Record that the signed-in reader explored an idea; does nothing for signed-out readers. */
export async function markExplored(nodeId: string, how: "seen" | "read"): Promise<void> {
  const token = await readerAccessToken();
  if (token) await postExplored(token, nodeId, how);
}
