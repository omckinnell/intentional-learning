import Link from "next/link";
import { Suspense } from "react";

import { BackLink } from "@/components/back-link";
import { OnboardingSteps } from "@/components/onboarding-steps";
import { getOnboarding } from "@/lib/api";
import { readerAccessToken } from "@/lib/supabase/token";

export const metadata = { title: "Where to start · Intentional Learning" };

/** Onboarding (D-052): new readers land here after first sign-in; anyone can come back to change it. */
export default function WelcomePage() {
  return (
    <main className="mx-auto flex w-full max-w-md flex-1 flex-col gap-4 px-6 pt-5 pb-10">
      <BackLink href="/">Today</BackLink>
      <Suspense fallback={<p className="text-ink-muted">Opening…</p>}>
        <Welcome />
      </Suspense>
    </main>
  );
}

async function Welcome() {
  const token = await readerAccessToken();
  if (!token) {
    return (
      <section className="flex flex-col gap-3">
        <h1 className="font-serif text-[28px] leading-tight font-semibold">
          Where would you like to start?
        </h1>
        <p className="text-[15px] leading-relaxed text-ink-soft">
          <Link href="/sign-in">Sign in</Link> so your starting points can be kept. Everything in
          the library stays open to read without an account.
        </p>
      </section>
    );
  }
  const state = await getOnboarding(token);
  if (!state) {
    return <p className="text-[15px] text-ink-soft">Your starting points couldn&apos;t be loaded just now.</p>;
  }
  return <OnboardingSteps initial={state} />;
}
