import { type NextRequest, NextResponse } from "next/server";

import { getOnboarding } from "@/lib/api";
import { createSupabaseServerClient } from "@/lib/supabase/server";

/**
 * Where the emailed sign-in link lands: swap the one-time code for a session cookie. Readers who
 * haven't chosen their starting points yet go to onboarding first (D-052).
 */
export async function GET(request: NextRequest) {
  const { searchParams, origin } = new URL(request.url);
  const code = searchParams.get("code");
  if (code) {
    const supabase = await createSupabaseServerClient();
    const { data, error } = await supabase.auth.exchangeCodeForSession(code);
    if (!error) {
      const onboarding = data.session
        ? await getOnboarding(data.session.access_token)
        : null;
      // If the API can't be reached, don't hold the reader at the door: Today still works.
      return NextResponse.redirect(`${origin}${onboarding && !onboarding.done ? "/welcome" : "/"}`);
    }
  }
  return NextResponse.redirect(`${origin}/sign-in?error=link`);
}
