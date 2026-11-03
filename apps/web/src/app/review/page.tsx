import Link from "next/link";
import { Suspense } from "react";

import { BackLink } from "@/components/back-link";
import { ReviewCard } from "@/components/review-card";
import { getReviewQueue } from "@/lib/api";
import { readerAccessToken } from "@/lib/supabase/token";

export const metadata = { title: "Review · Intentional Learning" };

/** The internal review tool (D-016, D-046). Not linked from the app; reviewers come here directly. */
export default function ReviewPage() {
  return (
    <main className="mx-auto flex w-full max-w-xl flex-1 flex-col gap-5 px-7 pt-5 pb-10">
      <BackLink href="/">Today</BackLink>
      <header className="flex flex-col gap-1">
        <h1 className="font-serif text-[24px] leading-tight font-semibold">Review connections</h1>
        <p className="text-[14px] leading-relaxed text-ink-muted">
          AI-proposed connections, one at a time. Nothing reaches readers until it&apos;s included here.
        </p>
      </header>
      <Suspense fallback={<p className="text-ink-muted">Loading the queue…</p>}>
        <Queue />
      </Suspense>
    </main>
  );
}

async function Queue() {
  const token = await readerAccessToken();
  if (!token) {
    return (
      <p className="text-[15px] text-ink-soft">
        <Link href="/sign-in">Sign in</Link> to review.
      </p>
    );
  }
  const queue = await getReviewQueue(token);
  if (!queue.ok) {
    return (
      <p className="rounded-2xl border border-rule bg-surface p-5 text-[15px] text-ink-soft">
        {queue.status === 403
          ? "This page is for reviewers. Ask for your account to be added to the review list."
          : "The review queue couldn't be loaded just now."}
      </p>
    );
  }
  return <ReviewCard queue={queue.data} />;
}
