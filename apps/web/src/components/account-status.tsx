import Link from "next/link";

import { getMe } from "@/lib/api";
import { signInConfigured } from "@/lib/supabase/config";
import { createSupabaseServerClient } from "@/lib/supabase/server";

/** "Sign in", or who's signed in with a way out. Render inside <Suspense>: it reads cookies. */
export async function AccountStatus() {
  if (!signInConfigured) return null;

  const supabase = await createSupabaseServerClient();
  const { data } = await supabase.auth.getClaims();
  if (!data?.claims) {
    return (
      <Link href="/sign-in" className="flex min-h-11 items-center text-[14px] font-medium">
        Sign in
      </Link>
    );
  }

  // The claims above are verified; the session supplies the token our API checks for itself.
  const { data: session } = await supabase.auth.getSession();
  const account = session.session ? await getMe(session.session.access_token) : null;
  const email = typeof data.claims.email === "string" ? data.claims.email : null;

  return (
    <div className="flex flex-wrap items-center justify-between gap-2 text-[13px] text-ink-muted">
      <span>{account ? `Signed in${email ? ` as ${email}` : ""}` : "Signed in, but the library can't see your account yet"}</span>
      <form action="/auth/sign-out" method="post">
        <button type="submit" className="min-h-11 px-1 font-medium text-accent">
          Sign out
        </button>
      </form>
    </div>
  );
}
