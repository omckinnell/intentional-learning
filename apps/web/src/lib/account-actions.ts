"use server";

import { redirect } from "next/navigation";

import { deleteAccount } from "@/lib/api";
import { createSupabaseServerClient } from "@/lib/supabase/server";
import { readerAccessToken } from "@/lib/supabase/token";

/** Delete the reader's account and everything in it, then sign out (D-058). */
export async function deleteMyAccount(): Promise<string> {
  const token = await readerAccessToken();
  if (!token) return "You're not signed in.";
  const result = await deleteAccount(token);
  if (!result) return "Couldn't delete your account just now. Nothing was deleted; try again.";
  const supabase = await createSupabaseServerClient();
  await supabase.auth.signOut();
  redirect(`/privacy?deleted=${result.sign_in_removed ? "all" : "data"}`);
}
