import Link from "next/link";
import { notFound } from "next/navigation";
import { Suspense } from "react";

import { BackLink } from "@/components/back-link";
import { REVIEW_LABELS } from "@/components/connection-cards";
import { KeepButton } from "@/components/keep-button";
import { threadKicker } from "@/components/thread-card";
import { StepFrame } from "@/components/step-frame";
import { TopicSheet } from "@/components/topic-sheet";
import { getExplored, getThread, getThreads, type ThreadDetail } from "@/lib/api";
import { STARTING_POINT_NAMES } from "@/lib/starting-points";
import { readerAccessToken } from "@/lib/supabase/token";

type Props = PageProps<"/thread/[id]">;

/**
 * A thread (D-056): its stops in order, and between each pair the connection that leads on.
 * It's one route among many (D-021): every stop links to its other connections.
 */
export default function ThreadPage(props: Props) {
  return (
    <main className="mx-auto flex w-full max-w-md flex-1 flex-col gap-5 px-6 pt-5 pb-10">
      <BackLink href="/threads">Threads</BackLink>
      <Suspense fallback={<p className="text-ink-muted">Opening the thread…</p>}>
        <Thread params={props.params} searchParams={props.searchParams} />
      </Suspense>
    </main>
  );
}

/** Stop by stop is how a thread opens (D-064); "Whole thread" shows every stop at once. */
async function Thread({ params, searchParams }: Pick<Props, "params" | "searchParams">) {
  const { id } = await params;
  const query = await searchParams;
  const thread = await getThread(id);
  if (!thread) notFound();
  const token = await readerAccessToken();
  const explored = token ? await getExplored(token) : new Set<string>();

  if (query.view !== "full") {
    const asked = Number(query.stop ?? 0);
    const index = Number.isInteger(asked) && asked > 0 && asked < thread.stops.length ? asked : 0;
    const others = (await getThreads()).filter((t) => t.id !== thread.id).slice(0, 3);
    return <StopByStop thread={thread} index={index} explored={explored} others={others} back={query.d === "b"} />;
  }

  return (
    <>
      <header className="flex flex-col gap-1.5">
        <div className="flex items-start justify-between gap-3">
          <p className="pt-1 text-[11px] font-semibold tracking-[0.06em] text-ink-muted uppercase">{threadKicker(thread)}</p>
          <Link href={`/thread/${thread.id}`} className="flex min-h-11 flex-none items-center text-[14px] font-medium">
            Stop by stop
          </Link>
        </div>
        <h1 className="font-serif text-[26px] leading-tight font-semibold">{thread.title}</h1>
        <p className="text-[15px] leading-relaxed text-ink-soft">{thread.premise}</p>
        <p className="text-[13px] leading-relaxed text-ink-muted">
          {thread.stops.length} stops. It&apos;s one route among many: leave it at any stop.
        </p>
      </header>
      <ol className="flex flex-col">
        {thread.stops.map((stop, i) => (
          <li key={stop.id} className="flex flex-col">
            <StopCard stop={stop} index={i} explored={explored.has(stop.id)} />
            {thread.steps[i] && <StepLink step={thread.steps[i]} />}
          </li>
        ))}
      </ol>
      <footer className="flex flex-col gap-1 border-t border-rule pt-4 text-[14px]">
        <p className="text-ink-muted">End of the thread.</p>
        <span className="flex flex-wrap gap-x-6">
          <Link href="/explore" className="flex min-h-11 items-center font-medium">
            Back to Explore
          </Link>
          <Link href="/threads" className="flex min-h-11 items-center font-medium">
            Other threads
          </Link>
        </span>
      </footer>
    </>
  );
}

function StopCard({
  stop,
  index,
  explored,
}: {
  stop: ThreadDetail["stops"][number];
  index: number;
  explored: boolean;
}) {
  return (
    <article className="flex gap-3 rounded-[18px] border border-rule bg-surface p-4">
      <span
        aria-hidden="true"
        className={`mt-1 flex size-7 flex-none items-center justify-center rounded-full border-[1.6px] text-[13px] font-semibold ${
          explored ? "border-accent bg-accent text-surface" : "border-dashed border-ink-muted text-ink-muted"
        }`}
      >
        {index + 1}
      </span>
      <div className="flex min-w-0 flex-col gap-1">
        <p className="text-[11px] font-semibold tracking-[0.06em] text-ink-muted uppercase">
          {stop.type} · {STARTING_POINT_NAMES[stop.starting_point]}
          {explored && <span className="sr-only"> · explored</span>}
        </p>
        <h2 className="font-serif text-[19px] leading-snug font-semibold">
          <Link href={`/idea/${stop.id}`}>{stop.label}</Link>
        </h2>
        <p className="text-[14px] leading-relaxed text-ink-soft">{stop.summary}</p>
        <span className="flex flex-wrap gap-x-5">
          {stop.readable && (
            <Link href={`/read/${stop.id}`} className="flex min-h-11 items-center text-[14px] font-medium">
              Read it
            </Link>
          )}
          <Link href={`/idea/${stop.id}`} className="flex min-h-11 items-center text-[14px] font-medium">
            Other ways onward
          </Link>
        </span>
      </div>
    </article>
  );
}

/** Why this stop leads to the next: the connection's own reviewed explanation. */
function StepLink({ step }: { step: ThreadDetail["steps"][number] }) {
  return (
    <div className="ml-[29px] flex flex-col gap-1 border-l-2 border-rule py-3 pl-5">
      <p className="text-[12px] font-semibold text-ink-muted">Why it leads on</p>
      <p className="text-[14px] leading-relaxed">
        <span className="font-medium">
          {step.source.label} {step.verb} {step.target.label}.
        </span>{" "}
        <span className="text-ink-soft">{step.explanation}</span>
      </p>
      <div className="flex flex-wrap items-center justify-between gap-x-3">
        <p className="text-[11px] tracking-[0.04em] text-ink-muted uppercase">{REVIEW_LABELS[step.review]}</p>
        <KeepButton
          entry={{ kind: "idea", edge_id: step.id }}
          what={`the connection: ${step.source.label} ${step.verb} ${step.target.label}`}
        />
      </div>
    </div>
  );
}

/** One stop at a time (D-064): why this stop follows the last, the stop itself, then the choice. */
function StopByStop({
  thread,
  index,
  explored,
  others,
  back,
}: {
  thread: ThreadDetail;
  index: number;
  explored: Set<string>;
  others: { id: string; title: string; premise: string }[];
  back: boolean;
}) {
  const stop = thread.stops[index];
  const here = `/thread/${thread.id}`;
  const next = thread.stops[index + 1];
  const into = index > 0 ? thread.steps[index - 1] : null;

  return (
    <>
      <header className="flex flex-col gap-1.5">
        <div className="flex items-start justify-between gap-3">
          <p className="pt-1 text-[11px] font-semibold tracking-[0.06em] text-ink-muted uppercase">{threadKicker(thread)}</p>
          <Link href={`${here}?view=full`} className="flex min-h-11 flex-none items-center text-[14px] font-medium">
            Whole thread
          </Link>
        </div>
        <h1 className="font-serif text-[24px] leading-tight font-semibold">{thread.title}</h1>
        {index === 0 && <p className="text-[15px] leading-relaxed text-ink-soft">{thread.premise}</p>}
        <p className="text-[13px] text-ink-muted">
          Stop {index + 1} of {thread.stops.length}
        </p>
      </header>

      <StepFrame
        index={index}
        total={thread.stops.length}
        nextHref={next ? `${here}?stop=${index + 1}` : null}
        backHref={index > 0 ? `${here}?stop=${index - 1}&d=b` : null}
        direction={back ? "back" : "next"}
      >
      {into && (
        <div className="flex flex-col gap-2">
          <p className="text-[12px] font-semibold text-ink-muted">Why this follows</p>
          {into.evidence &&
            (into.evidence_link ? (
              <blockquote className="border-l-2 border-accent pl-3 font-serif text-[15px] leading-[1.6] text-ink-soft">
                {into.evidence}
              </blockquote>
            ) : (
              // A citation, not a quotation: never styled as the source's words.
              <p className="text-[13px] leading-relaxed text-ink-muted">
                <span className="font-semibold">Where to find it:</span> {into.evidence}
              </p>
            ))}
          <aside className="rounded-[14px] bg-accent-wash px-4 py-3">
            <p className="text-[14px] leading-relaxed">
              <span className="font-medium">
                {into.source.label} {into.verb} {into.target.label}.
              </span>{" "}
              {into.explanation}
            </p>
            <p className="mt-1 text-[11px] tracking-[0.04em] text-ink-muted uppercase">{REVIEW_LABELS[into.review]}</p>
          </aside>
        </div>
      )}

      <StopCard stop={stop} index={index} explored={explored.has(stop.id)} />
      </StepFrame>

      <nav aria-label="Next" className="flex flex-col gap-3 border-t border-rule pt-5">
        {next ? (
          <Link
            href={`${here}?stop=${index + 1}`}
            className="flex min-h-12 flex-col items-center justify-center rounded-full bg-accent px-5 text-center text-[15px] font-medium text-surface no-underline hover:text-surface"
          >
            Continue: {next.label}
          </Link>
        ) : (
          <p className="text-center text-[14px] text-ink-muted">End of the thread.</p>
        )}
        <TopicSheet
          groups={[
            {
              title: "Leave the thread here",
              choices: [{ href: `/learn/${stop.id}`, label: stop.label, detail: "Start learning from this stop" }],
            },
            {
              title: "Another thread",
              choices: others.map((t) => ({ href: `/thread/${t.id}`, label: t.title, detail: t.premise })),
            },
          ]}
          footer={{ href: "/explore", label: "Back to Explore's suggestions" }}
        />
        {index > 0 && (
          <Link
            href={`${here}?stop=${index - 1}&d=b`}
            className="flex min-h-11 items-center justify-center text-[14px] text-ink-muted no-underline"
          >
            Back a stop
          </Link>
        )}
      </nav>
    </>
  );
}
