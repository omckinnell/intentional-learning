import Link from "next/link";
import { notFound } from "next/navigation";
import { connection } from "next/server";
import { Suspense } from "react";

import { BackLink } from "@/components/back-link";
import { ClaimLabelChip } from "@/components/claim-label";
import { ThreadCard } from "@/components/thread-card";
import { StepFrame } from "@/components/step-frame";
import { TopicSheet } from "@/components/topic-sheet";
import { getQuestion, getQuestions, getThreads, type Claim, type QuestionDetail, type ThreadSummary } from "@/lib/api";
import { STARTING_POINT_NAMES } from "@/lib/starting-points";

type Props = PageProps<"/understand/[id]">;

/**
 * A standing question (D-060): the PRD's seven parts, each claim labelled and cited. The claims
 * are the guide's words, checked against the sources under each, so source and interpretation
 * stay apart (PRD principle 6).
 */
export default function QuestionPage(props: Props) {
  return (
    <main className="mx-auto flex w-full max-w-xl flex-1 flex-col gap-6 px-6 pt-5 pb-12">
      <BackLink href="/understand">Understand</BackLink>
      <Suspense fallback={<p className="text-ink-muted">Opening…</p>}>
        <Question params={props.params} searchParams={props.searchParams} />
      </Suspense>
    </main>
  );
}

/**
 * Step by step is how an explainer opens (D-064): one of the seven parts at a time, then
 * Continue or Change topic. "All on one page" shows the whole explainer.
 */
async function Question({ params, searchParams }: Pick<Props, "params" | "searchParams">) {
  const { id } = await params;
  const query = await searchParams;
  const full = query.view === "full";
  const q = await getQuestion(id);
  if (!q) notFound();
  await connection(); // "due for review" depends on today's date
  const asDate = (iso: string) =>
    new Date(`${iso}T12:00:00Z`).toLocaleDateString("en-GB", { day: "numeric", month: "long", year: "numeric" });
  const checked = asDate(q.as_of);
  const overdue = new Date().toISOString().slice(0, 10) > q.review_by;
  const ideaIds = new Set(q.ideas.map((i) => i.id));
  // The threads sharing most stops with this question's ideas, at most two.
  const overlap = (t: { stops: { id: string }[] }) => t.stops.filter((s) => ideaIds.has(s.id)).length;
  const threads = (await getThreads())
    .filter((t) => overlap(t) > 0)
    .sort((a, b) => overlap(b) - overlap(a))
    .slice(0, 2);

  const total = q.parts.length;
  const asked = Number(query.step ?? 0);
  const index = Number.isInteger(asked) && asked > 0 && asked < total ? asked : 0;
  const here = `/understand/${q.id}`;
  const others = (await getQuestions()).filter((other) => other.id !== q.id);

  return (
    <>
      <header className="flex flex-col gap-2">
        <div className="flex items-start justify-between gap-3">
          <p className="pt-1 text-[11px] font-semibold tracking-[0.06em] text-ink-muted uppercase">
            {STARTING_POINT_NAMES[q.starting_point]} · checked {checked}
          </p>
          <Link href={full ? here : `${here}?view=full`} className="flex min-h-11 flex-none items-center text-[14px] font-medium">
            {full ? "Step by step" : "All on one page"}
          </Link>
        </div>
        <h1 className="font-serif text-[27px] leading-tight font-semibold">{q.title}</h1>
        {overdue && (
          <p role="note" className="rounded-[14px] bg-debated-wash px-4 py-3 text-[14px] leading-relaxed text-debated">
            Due for a fresh check since {asDate(q.review_by)}. Some figures below may be out of date.
          </p>
        )}
        {(full || index === 0) && (
          <>
            <div className="rounded-[14px] bg-accent-wash px-4 py-3">
              <p className="text-[12px] font-semibold text-accent-deep">In short · the guide&apos;s summary</p>
              <p className="text-[15px] leading-relaxed text-ink">{q.summary}</p>
            </div>
            <p className="text-[13px] leading-relaxed text-ink-muted">
              Each claim below is written by the guide, labelled, and checked against the sources under
              it. Figures are as of the date above.
            </p>
          </>
        )}
      </header>

      {full ? (
        <>
          {q.parts.map((part, i) => (
            <PartSection key={part.part} part={part} number={i + 1} />
          ))}
          <Further q={q} threads={threads} />
          <p className="border-t border-rule pt-4 text-center text-[14px] text-ink-muted">
            End of the explainer. <Link href="/understand">Other questions</Link>
          </p>
        </>
      ) : (
        <>
          <StepFrame
            index={index}
            total={total}
            nextHref={index < total - 1 ? `${here}?step=${index + 1}` : null}
            backHref={index > 0 ? `${here}?step=${index - 1}&d=b` : null}
            direction={query.d === "b" ? "back" : "next"}
          >
            <p className="-mb-3 text-[13px] text-ink-muted">
              Part {index + 1} of {total}
            </p>
            <PartSection part={q.parts[index]} number={index + 1} />
            {index === total - 1 && <Further q={q} threads={threads} />}
          </StepFrame>
          <nav aria-label="Next" className="flex flex-col gap-3 border-t border-rule pt-5">
            {index < total - 1 ? (
              <Link
                href={`${here}?step=${index + 1}`}
                className="flex min-h-12 flex-col items-center justify-center rounded-full bg-accent px-5 text-center text-[15px] font-medium text-surface no-underline hover:text-surface"
              >
                Continue: {q.parts[index + 1].heading}
              </Link>
            ) : (
              <p className="text-center text-[14px] text-ink-muted">End of the explainer.</p>
            )}
            <TopicSheet
              groups={[
                {
                  title: "Ideas behind this question",
                  choices: q.ideas.map((idea) => ({ href: `/learn/${idea.id}`, label: idea.label, detail: idea.type })),
                },
                {
                  title: "Threads through them",
                  choices: threads.map((t) => ({ href: `/thread/${t.id}`, label: t.title, detail: t.premise })),
                },
                {
                  title: "Another question",
                  choices: others.map((o) => ({ href: `/understand/${o.id}`, label: o.title })),
                },
              ]}
            />
            {index > 0 && (
              <Link
                href={`${here}?step=${index - 1}&d=b`}
                className="flex min-h-11 items-center justify-center text-[14px] text-ink-muted no-underline"
              >
                Back a step
              </Link>
            )}
          </nav>
        </>
      )}
    </>
  );
}

function PartSection({ part, number }: { part: QuestionDetail["parts"][number]; number: number }) {
  return (
    <section aria-labelledby={`part-${part.part}`} className="flex flex-col gap-3">
      <h2 id={`part-${part.part}`} className="font-serif text-[19px] leading-snug font-semibold">
        <span className="text-ink-muted">{number}.</span> {part.heading}
      </h2>
      <ul className="flex flex-col gap-3.5">
        {part.claims.map((claim) => (
          <li key={claim.text}>
            <ClaimItem claim={claim} />
          </li>
        ))}
      </ul>
      {part.library.length > 0 && (
        <ul className="flex flex-col gap-2">
          {part.library.map((link) => (
            <li key={`${link.work_id}-${link.ref}`} className="border-l-2 border-accent pl-3 text-[14px] leading-relaxed">
              <Link
                href={link.ref ? `/read/${link.work_id}/${link.part_key}#p-${link.ref}` : `/read/${link.work_id}`}
                className="font-serif text-[16px]"
              >
                {link.work_title}
                {link.ref ? `, ${link.ref}` : ""}
              </Link>
              <span className="block text-ink-soft">{link.why}</span>
            </li>
          ))}
        </ul>
      )}
    </section>
  );
}

function Further({ q, threads }: { q: QuestionDetail; threads: ThreadSummary[] }) {
  if (q.ideas.length === 0) return null;
  return (
    <section aria-labelledby="further" className="flex flex-col gap-3 border-t border-rule pt-5">
      <h2 id="further" className="font-serif text-[19px] leading-snug font-semibold">
        Follow it into the library
      </h2>
      <p className="text-[14px] leading-relaxed text-ink-muted">
        Ideas behind this question, each with its connections and map.
      </p>
      <ul className="flex flex-wrap gap-2">
        {q.ideas.map((idea) => (
          <li key={idea.id}>
            <Link
              href={`/idea/${idea.id}`}
              className="flex min-h-11 items-center rounded-2xl border border-rule-strong bg-surface px-4 py-2 text-[14px] leading-snug font-medium no-underline"
            >
              {idea.label}
            </Link>
          </li>
        ))}
      </ul>
      {threads.map((t) => (
        <ThreadCard key={t.id} thread={t} />
      ))}
    </section>
  );
}

function ClaimItem({ claim }: { claim: Claim }) {
  return (
    <div className="flex flex-col gap-1">
      <ClaimLabelChip label={claim.label} />
      <p className="text-[15px] leading-relaxed">{claim.text}</p>
      <p className="text-[12px] leading-relaxed text-ink-muted">
        {claim.sources.map((s, i) => (
          <span key={s.url}>
            {i > 0 && " · "}
            <a href={s.url} rel="noreferrer">
              {s.title}
            </a>{" "}
            ({s.publisher}, {s.category} source)
          </span>
        ))}
      </p>
    </div>
  );
}
