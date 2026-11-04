import Link from "next/link";
import { notFound } from "next/navigation";
import { Suspense } from "react";

import { BackLink } from "@/components/back-link";
import { GuideSheet } from "@/components/guide-sheet";
import { PassageList } from "@/components/passage-list";
import { RecordReading } from "@/components/record-reading";
import {
  getConnections,
  getOnboarding,
  getPart,
  getSummaries,
  getWork,
  type PartPage,
} from "@/lib/api";
import { signInConfigured } from "@/lib/supabase/config";
import { readerAccessToken } from "@/lib/supabase/token";

type Props = PageProps<"/read/[work]/[part]">;

/** Titles printed in capitals (e.g. Hobbes's chapter titles) are set smaller so they don't shout. */
function isMostlyUppercase(text: string): boolean {
  const letters = text.replace(/[^A-Za-z]/g, "");
  return letters.length > 12 && letters.replace(/[^A-Z]/g, "").length / letters.length > 0.8;
}

export default function ReaderPage(props: Props) {
  return (
    // Side padding leaves room on phones and, from sm up, a margin for the hanging citations.
    // The bottom padding keeps the last links clear of the Guide button.
    <main className="mx-auto flex w-full max-w-[44rem] flex-1 flex-col gap-5 px-7 pt-5 pb-28 sm:px-16">
      <Suspense fallback={<p className="text-ink-muted">Opening the text…</p>}>
        <Reader params={props.params} searchParams={props.searchParams} />
      </Suspense>
    </main>
  );
}

async function Reader({ params, searchParams }: Pick<Props, "params" | "searchParams">) {
  const { work: workId, part: partKey } = await params;
  const from = Number((await searchParams).from ?? 0);
  const offset = Number.isInteger(from) && from > 0 ? from : 0;

  const page = await getPart(workId, partKey, offset);
  if (!page) notFound();

  const shownTo = page.offset + page.passages.length;
  const morePassages = shownTo < page.total;
  const base = `/read/${page.work_id}`;
  const title = page.part.label ?? page.work_title;

  return (
    <>
      <BackLink href={base}>{page.work_title}</BackLink>
      <header className="flex flex-col gap-1">
        <h1
          className={`font-serif leading-snug font-semibold ${
            isMostlyUppercase(title)
              ? "text-[17px] tracking-[0.02em] sm:text-[19px]"
              : "text-[21px] sm:text-[24px]"
          }`}
        >
          {title}
        </h1>
        {page.total > page.limit && (
          <p className="text-[13px] text-ink-muted">
            Passages {page.offset + 1}–{shownTo} of {page.total}
          </p>
        )}
      </header>

      <PassageList
        passages={page.passages}
        partLabel={page.part.label}
        modernAvailable={page.modern_spelling_available}
      />

      {/* Its own boundary: sign-in reads cookies, and the text shouldn't wait for it. */}
      <Suspense fallback={null}>
        <Guide page={page} />
      </Suspense>

      <nav aria-label="Keep reading" className="mt-4 flex flex-col gap-3 border-t border-rule pt-5">
        {morePassages ? (
          <Link
            href={`${base}/${page.part.key}?from=${shownTo}`}
            className="flex min-h-12 items-center justify-center rounded-full bg-accent px-5 text-[15px] font-medium text-surface no-underline hover:text-surface"
          >
            Continue this section
          </Link>
        ) : page.next_part ? (
          <Link
            href={`${base}/${page.next_part.key}`}
            className="flex min-h-12 flex-col items-center justify-center rounded-full bg-accent px-5 text-center text-[15px] font-medium text-surface no-underline hover:text-surface"
          >
            Next: {page.next_part.label}
          </Link>
        ) : (
          <p className="text-center text-[14px] text-ink-muted">That&apos;s the end of the work.</p>
        )}
        {page.previous_part && page.offset === 0 && (
          <Link
            href={`${base}/${page.previous_part.key}`}
            className="flex min-h-11 items-center justify-center text-[14px] text-ink-muted no-underline"
          >
            Previous: {page.previous_part.label}
          </Link>
        )}
        {page.citation_scheme && (
          <p className="text-center text-xs leading-relaxed text-ink-muted">
            Citations: {page.citation_scheme}
          </p>
        )}
      </nav>
    </>
  );
}

/** The level the reader gave this work's starting point at onboarding, if they gave one (D-052). */
async function accountLevel(token: string | null, workId: string) {
  if (!token) return null;
  const [onboarding, work] = await Promise.all([getOnboarding(token), getWork(workId)]);
  return onboarding?.starting_points.find((c) => c.starting_point === work?.starting_point)?.level ?? null;
}

async function Guide({ page }: { page: PartPage }) {
  const token = await readerAccessToken();
  const signedIn = signInConfigured ? Boolean(token) : null;
  const [summaries, connections, level] = await Promise.all([
    getSummaries(page.work_id, page.part.key),
    getConnections(page.work_id, page.part.key),
    accountLevel(token, page.work_id),
  ]);
  return (
    <>
      {/* Where the reader is, for "continue reading"; it also explores the work (D-051). */}
      {signedIn && <RecordReading workId={page.work_id} partKey={page.part.key} />}
      <GuideSheet
      workId={page.work_id}
      partKey={page.part.key}
      partLabel={page.part.label}
      summaries={summaries}
      connections={connections}
      workTitle={page.work_title}
      refsOnPage={page.passages.map((p) => p.ref)}
      signedIn={signedIn}
      accountLevel={level}
      />
    </>
  );
}
