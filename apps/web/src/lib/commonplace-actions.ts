"use server";

import { revalidatePath } from "next/cache";

import { deleteCommonplace, postCommonplace, type NewEntry } from "@/lib/api";
import { readerAccessToken } from "@/lib/supabase/token";

export type KeepResult = "saved" | "signin" | "error";

/** Keep something in the signed-in reader's commonplace book (D-055). */
export async function keep(entry: NewEntry): Promise<KeepResult> {
  const token = await readerAccessToken();
  if (!token) return "signin";
  const ok = await postCommonplace(token, entry);
  if (ok) revalidatePath("/commonplace");
  return ok ? "saved" : "error";
}

/** Delete one entry, or with no id, everything. The page asks the reader to confirm first. */
export async function remove(entryId?: string): Promise<boolean> {
  const token = await readerAccessToken();
  if (!token) return false;
  const ok = await deleteCommonplace(token, entryId);
  revalidatePath("/commonplace");
  return ok;
}
