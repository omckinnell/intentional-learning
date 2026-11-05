import Link from "next/link";
import { connection } from "next/server";
import { Suspense } from "react";

import { BackLink } from "@/components/back-link";
import { getQuestions } from "@/lib/api";
import { STARTING_POINT_NAMES } from "@/lib/starting-points";

export const metadata = { title: "Understand · Intentional Learning" };

/** Understand (D-006, D-060): a few standing questions, kept up to date, rather than news. */
export default function UnderstandPage() {
  return (
    <main className="mx-auto flex w-full max-w-md flex-1 flex-col gap-4 px-6 pt-5 pb-10">
      <BackLink href="/">Today</BackLink>
      <header className="flex flex-col gap-1">
        <h1 className="font-serif text-[28px] leading-tight font-semibold">Understand</h1>
        <p className="text-[15px] leading-relaxed text-ink-muted">
          A few questions about the world now, each answered in seven short parts. Every claim says
          whether it&apos;s established, disputed, interpretation or speculation, and where it comes
          from.
        </p>
      </header>
      <Suspense fallback={<p className="text-ink-muted">Loading questions…</p>}>
        <Questions />
      </Suspense>
    </main>
  );
}

async function Questions() {
  await connection(); // from the API at request time, never at build
  const questions = await getQuestions();
  return (
    <>
      <ul className="flex flex-col gap-3">
        {questions.map((q) => (
          <li key={q.id}>
            <Link
              href={`/understand/${q.id}`}
              className="flex flex-col gap-1.5 rounded-[18px] border border-rule bg-surface p-[18px] text-ink no-underline hover:border-accent hover:text-ink"
            >
              <span className="text-[11px] font-semibold tracking-[0.06em] text-ink-muted uppercase">
                {STARTING_POINT_NAMES[q.starting_point]}
              </span>
              <span className="font-serif text-[20px] leading-snug font-semibold text-accent">{q.title}</span>
              <span className="text-[14px] leading-relaxed text-ink-soft">{q.summary}</span>
            </Link>
          </li>
        ))}
      </ul>
      <p className="text-center text-[14px] text-ink-muted">That&apos;s every question so far.</p>
    </>
  );
}
