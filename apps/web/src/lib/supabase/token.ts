import { signInConfigured } from "@/lib/supabase/config";
import { createSupabaseServerClient } from "@/lib/supabase/server";

/** The signed-in reader's verified access token for our API, or null. Server code only. */
export async function readerAccessToken(): Promise<string | null> {
  if (!signInConfigured) return null;
  const supabase = await createSupabaseServerClient();
  const { data } = await supabase.auth.getClaims();
  const { data: session } = await supabase.auth.getSession();
  return data?.claims && session.session ? session.session.access_token : null;
}
