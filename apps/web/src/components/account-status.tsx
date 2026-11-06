import Link from "next/link";

import { getMe, getOnboarding } from "@/lib/api";
import { signInConfigured } from "@/lib/supabase/config";
import { createSupabaseServerClient } from "@/lib/supabase/server";

/** "Sign in", or who's signed in with a way out. Render inside <Suspense>: it reads cookies. */
export async function AccountStatus() {
  if (!signInConfigured) return null;

  const supabase = await createSupabaseServerClient();
  const { data } = await supabase.auth.getClaims();
  if (!data?.claims) {
    return (
      <span className="flex gap-x-6 text-[14px] font-medium">
        <Link href="/sign-in" className="flex min-h-11 items-center">
          Sign in
        </Link>
        <Link href="/privacy" className="flex min-h-11 items-center">
          Your data
        </Link>
        <Link href="/settings" className="flex min-h-11 items-center">
          Display
        </Link>
      </span>
    );
  }

  // The claims above are verified; the session supplies the token our API checks for itself.
  const { data: session } = await supabase.auth.getSession();
  const accessToken = session.session?.access_token;
  const [account, onboarding] = accessToken
    ? await Promise.all([getMe(accessToken), getOnboarding(accessToken)])
    : [null, null];
  const email = typeof data.claims.email === "string" ? data.claims.email : null;

  return (
    <>
      {onboarding && !onboarding.done && (
        <Link
          href="/welcome"
          className="flex min-h-11 items-center justify-center rounded-full bg-accent px-5 text-[15px] font-medium text-surface no-underline hover:text-surface"
        >
          Choose where to start
        </Link>
      )}
      <div className="flex flex-wrap items-center justify-between gap-2 text-[13px] text-ink-muted">
        <span>{account ? `Signed in${email ? ` as ${email}` : ""}` : "Signed in, but the library can't see your account yet"}</span>
        <span className="flex items-center gap-3">
          {onboarding?.done && (
            <Link href="/welcome" className="flex min-h-11 items-center px-1 font-medium">
              Starting points
            </Link>
          )}
          <Link href="/privacy" className="flex min-h-11 items-center px-1 font-medium">
            Your data
          </Link>
          <Link href="/settings" className="flex min-h-11 items-center px-1 font-medium">
            Display
          </Link>
          <form action="/auth/sign-out" method="post">
            <button type="submit" className="min-h-11 px-1 font-medium text-accent">
              Sign out
            </button>
          </form>
        </span>
      </div>
    </>
  );
}
