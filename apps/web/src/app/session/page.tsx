import { Suspense } from "react";

import { BackLink } from "@/components/back-link";
import { SessionStart } from "@/components/session-start";
import { getContinue, getOnboarding } from "@/lib/api";
import { FIRST_READS } from "@/lib/starting-points";
import { readerAccessToken } from "@/lib/supabase/token";

export const metadata = { title: "Start a session · Intentional Learning" };

/** Start a reading session (D-057): an optional timer and focus mode. Entirely optional. */
export default function SessionPage() {
  return (
    <main className="mx-auto flex w-full max-w-md flex-1 flex-col gap-4 px-6 pt-5 pb-10">
      <BackLink href="/">Today</BackLink>
      <header className="flex flex-col gap-1">
        <h1 className="font-serif text-[28px] leading-tight font-semibold">A reading session</h1>
        <p className="text-[15px] leading-relaxed text-ink-muted">
          Set aside some time. At the end you&apos;ll see what you read and can keep one idea to
          carry with you.
        </p>
      </header>
      <Suspense fallback={<p className="text-ink-muted">Opening…</p>}>
        <Start />
      </Suspense>
    </main>
  );
}

/** Where the session opens: where the reader left off, or a first read from their starting point. */
async function Start() {
  const token = await readerAccessToken();
  const last = token ? await getContinue(token) : null;
  if (last) {
    return (
      <SessionStart
        readHref={`/read/${last.work_id}/${last.part_key}`}
        readLabel={last.work_title}
      />
    );
  }
  const onboarding = token ? await getOnboarding(token) : null;
  const first = FIRST_READS[onboarding?.starting_points[0]?.starting_point ?? "politics"];
  return <SessionStart readHref={`/read/${first.work_id}/${first.part_key}`} readLabel={first.work_title} />;
}
