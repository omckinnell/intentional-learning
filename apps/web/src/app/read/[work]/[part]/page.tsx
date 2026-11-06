import Link from "next/link";
import { notFound } from "next/navigation";
import { Suspense } from "react";

import { BackLink } from "@/components/back-link";
import { ChangeTopic } from "@/components/change-topic";
import { DisplayButton } from "@/components/display-settings";
import { GuideSheet } from "@/components/guide-sheet";
import { PassageList } from "@/components/passage-list";
import { RecordReading } from "@/components/record-reading";
import { StepAnchor } from "@/components/step-anchor";
import { StepFrame } from "@/components/step-frame";
import {
  getConnections,
  getOnboarding,
  getPart,
  getStep,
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

/** Step by step is how a text opens (D-064); "Full text" reads the part straight through. */
async function Reader({ params, searchParams }: Pick<Props, "params" | "searchParams">) {
  const { work: workId, part: partKey } = await params;
  const query = await searchParams;
  if (query.view !== "full") {
    const step = Number(query.step ?? 0);
    return (
      <StepReader
        workId={workId}
        partKey={partKey}
        index={Number.isInteger(step) && step > 0 ? step : 0}
        back={query.d === "b"}
      />
    );
  }
  const from = Number(query.from ?? 0);
  const offset = Number.isInteger(from) && from > 0 ? from : 0;

  const page = await getPart(workId, partKey, offset);
  if (!page) notFound();

  const shownTo = page.offset + page.passages.length;
  const morePassages = shownTo < page.total;
  const base = `/read/${page.work_id}`;
  const title = page.part.label ?? page.work_title;

  return (
    <>
      <div className="flex items-center justify-between gap-3">
        <BackLink href={base}>{page.work_title}</BackLink>
        <span className="flex items-center gap-2">
          <DisplayButton />
          <Link href={`${base}/${page.part.key}`} className="flex min-h-11 items-center text-[14px] font-medium">
            Step by step
          </Link>
        </span>
      </div>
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
            href={`${base}/${page.part.key}?view=full&from=${shownTo}`}
            className="flex min-h-12 items-center justify-center rounded-full bg-accent px-5 text-[15px] font-medium text-surface no-underline hover:text-surface"
          >
            Continue this section
          </Link>
        ) : page.next_part ? (
          <Link
            href={`${base}/${page.next_part.key}?view=full`}
            className="flex min-h-12 flex-col items-center justify-center rounded-full bg-accent px-5 text-center text-[15px] font-medium text-surface no-underline hover:text-surface"
          >
            Next: {page.next_part.label}
          </Link>
        ) : (
          <p className="text-center text-[14px] text-ink-muted">That&apos;s the end of the work.</p>
        )}
        {page.previous_part && page.offset === 0 && (
          <Link
            href={`${base}/${page.previous_part.key}?view=full`}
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

/** What the guide needs from a page of text: a full part, or one step of it. */
type GuidePage = Pick<PartPage, "work_id" | "work_title" | "part" | "passages">;

async function Guide({ page }: { page: GuidePage }) {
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

/**
 * One step (D-064): a few passages, the guide's short note on them, and the reader's choice of
 * what comes next: Continue, or Change topic. Nothing moves on by itself.
 */
async function StepReader({
  workId,
  partKey,
  index,
  back,
}: {
  workId: string;
  partKey: string;
  index: number;
  back: boolean;
}) {
  const step = await getStep(workId, partKey, index);
  if (!step) notFound();
  const base = `/read/${step.work_id}`;
  const here = `${base}/${step.part.key}`;
  const title = step.part.label ?? step.work_title;
  const last = step.index === step.total - 1;
  const connections = await getConnections(step.work_id, step.part.key);
  const nextHref = !last ? `${here}?step=${step.index + 1}` : step.next_part ? `${base}/${step.next_part.key}` : null;
  const backHref = step.index > 0 ? `${here}?step=${step.index - 1}&d=b` : null;

  return (
    <>
      <StepAnchor workId={step.work_id} partKey={step.part.key} refs={step.passages.map((p) => p.ref)} />
      <div className="flex items-center justify-between gap-3">
        <BackLink href={base}>{step.work_title}</BackLink>
        <span className="flex items-center gap-2">
          <DisplayButton />
          <Link href={`${here}?view=full`} className="flex min-h-11 items-center text-[14px] font-medium">
            Full text
          </Link>
        </span>
      </div>
      <StepFrame index={step.index} total={step.total} nextHref={nextHref} backHref={backHref} direction={back ? "back" : "next"}>
      <header className="flex flex-col gap-1">
        <h1
          className={`font-serif leading-snug font-semibold ${
            isMostlyUppercase(title) ? "text-[15px] tracking-[0.02em]" : "text-[19px]"
          }`}
        >
          {title}
        </h1>
        {step.total > 1 && (
          <p className="text-[13px] text-ink-muted">
            Step {step.index + 1} of {step.total}
          </p>
        )}
      </header>

      <PassageList passages={step.passages} partLabel={step.part.label} modernAvailable={step.modern_spelling_available} />

      {step.note && (
        <aside aria-label="Guide's note" className="rounded-[14px] bg-accent-wash px-4 py-3">
          <p className="text-[12px] font-semibold text-accent-deep">Guide&apos;s note</p>
          <p className="text-[15px] leading-relaxed text-ink">{step.note}</p>
          <p className="mt-1 text-[11px] text-ink-muted">Written by the guide (AI) from this step&apos;s passages.</p>
        </aside>
      )}
      </StepFrame>

      <Suspense fallback={null}>
        <Guide page={step} />
      </Suspense>

      <nav aria-label="Next" className="mt-2 flex flex-col gap-3 border-t border-rule pt-5">
        {!last ? (
          <Link
            href={`${here}?step=${step.index + 1}`}
            className="flex min-h-12 items-center justify-center rounded-full bg-accent px-5 text-[15px] font-medium text-surface no-underline hover:text-surface"
          >
            Continue
          </Link>
        ) : step.next_part ? (
          <Link
            href={`${base}/${step.next_part.key}`}
            className="flex min-h-12 flex-col items-center justify-center rounded-full bg-accent px-5 text-center text-[15px] font-medium text-surface no-underline hover:text-surface"
          >
            Next: {step.next_part.label}
          </Link>
        ) : (
          <p className="text-center text-[14px] text-ink-muted">That&apos;s the end of the work.</p>
        )}
        <ChangeTopic
          workId={step.work_id}
          workTitle={step.work_title}
          nextPart={last ? null : step.next_part}
          connections={connections}
        />
        {step.index > 0 && (
          <Link
            href={`${here}?step=${step.index - 1}&d=b`}
            className="flex min-h-11 items-center justify-center text-[14px] text-ink-muted no-underline"
          >
            Back a step
          </Link>
        )}
      </nav>
    </>
  );
}
