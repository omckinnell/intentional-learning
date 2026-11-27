import Link from "next/link";
import { notFound } from "next/navigation";
import { Suspense } from "react";

import { BackLink } from "@/components/back-link";
import { REVIEW_LABELS } from "@/components/connection-cards";
import { KeepButton } from "@/components/keep-button";
import { MarkExplored } from "@/components/mark-explored";
import { checkedOn, PrimerLibrary, PrimerPart } from "@/components/primer";
import { StepFrame } from "@/components/step-frame";
import { TopicSheet } from "@/components/topic-sheet";
import { getIdea, getThreads } from "@/lib/api";
import { STARTING_POINT_NAMES, type StartingPointId } from "@/lib/starting-points";
import { typeLabel } from "@/lib/guide";

type Props = PageProps<"/learn/[id]">;

/** A journey shows at most this many connections: short, like everything else (D-017). */
const MAX_STEPS = 6;

/**
 * Start learning (D-064): one idea, then its connections one at a time, each with the passage
 * that evidences it and why the two connect. Where the idea has a primer (D-069), its parts come
 * first, one per step, so the reader knows what it is before what it connects to. Continue stays on this topic; Change topic goes
 * deeper into the connected idea, along a thread, or back to Explore.
 */
export default function LearnPage(props: Props) {
  return (
    <main className="mx-auto flex w-full max-w-xl flex-1 flex-col gap-5 px-6 pt-5 pb-12">
      <BackLink href="/explore">Explore</BackLink>
      <Suspense fallback={<p className="text-ink-muted">Opening…</p>}>
        <Journey params={props.params} searchParams={props.searchParams} />
      </Suspense>
    </main>
  );
}

async function Journey({ params, searchParams }: Pick<Props, "params" | "searchParams">) {
  const { id } = await params;
  const data = await getIdea(id);
  if (!data) notFound();
  const { idea } = data;
  const connections = data.connections.slice(0, MAX_STEPS);
  const primerParts = idea.primer?.parts ?? [];
  // Steps about the idea itself: its primer's parts, or just its summary when it has none.
  const intro = Math.max(primerParts.length, 1);
  const total = intro + connections.length;
  const query = await searchParams;
  const asked = Number(query.step ?? 0);
  const index = Number.isInteger(asked) && asked > 0 && asked < total ? asked : 0;
  const here = `/learn/${idea.id}`;
  const threads = (await getThreads()).filter((t) => t.stops.some((s) => s.id === idea.id));
  const card = index >= intro ? connections[index - intro] : null;
  const other = card ? (card.source.id === idea.id ? card.target : card.source) : null;
  const nextCard = index + 1 >= intro ? (connections[index + 1 - intro] ?? null) : null;
  const nextOther = nextCard ? (nextCard.source.id === idea.id ? nextCard.target : nextCard.source) : null;
  const nextLabel = index + 1 < intro ? primerParts[index + 1].heading : nextOther?.label;

  return (
    <>
      <MarkExplored nodeId={idea.id} how="seen" label={idea.label} />
      <header className="flex flex-col gap-1">
        <p className="text-[11px] font-semibold tracking-[0.06em] text-ink-muted uppercase">
          {typeLabel(idea.type)} · {STARTING_POINT_NAMES[idea.starting_point as StartingPointId] ?? idea.starting_point}
        </p>
        <h1 className="font-serif text-[26px] leading-tight font-semibold">{idea.label}</h1>
        <p className="text-[13px] text-ink-muted">
          {index === 0
            ? "Start"
            : index < intro
              ? `About it · ${index + 1} of ${intro}`
              : `Connection ${index - intro + 1} of ${connections.length}`}
        </p>
      </header>

      <StepFrame
        index={index}
        total={total}
        nextHref={nextLabel ? `${here}?step=${index + 1}` : null}
        backHref={index > 0 ? `${here}?step=${index - 1}&d=b` : null}
        direction={query.d === "b" ? "back" : "next"}
      >
      {index < intro ? (
        <section className="flex flex-col gap-4">
          {index === 0 && <p className="text-[17px] leading-relaxed text-ink">{idea.summary}</p>}
          {index === 0 && idea.primer && (
            <p className="text-[13px] leading-relaxed text-ink-muted">
              The guide&apos;s words, each claim labelled and checked against the sources under it, last on{" "}
              {checkedOn(idea.primer)}.
            </p>
          )}
          {primerParts[index] && <PrimerPart part={primerParts[index]} />}
          {index === intro - 1 && (
            <>
              {idea.primer && <PrimerLibrary primer={idea.primer} />}
              <p className="text-[14px] leading-relaxed text-ink-muted">
                {connections.length > 0
                  ? `Next: ${connections.length} ${connections.length === 1 ? "connection" : "connections"}, one at a time, each with the passage behind it.`
                  : "It has no published connections yet."}
              </p>
            </>
          )}
          {index === 0 && idea.explainer_id && (
            <Link href={`/understand/${idea.explainer_id}`} className="flex min-h-11 items-center self-start text-[15px] font-medium">
              Read the full explainer
            </Link>
          )}
          {index === 0 && idea.readable && (
            <Link href={`/read/${idea.id}`} className="flex min-h-11 items-center self-start text-[15px] font-medium">
              Read it step by step
            </Link>
          )}
        </section>
      ) : (
        card &&
        other && (
          <section className="flex flex-col gap-3">
            <p className="font-serif text-[18px] leading-snug">
              {card.source.label} <span className="text-ink-muted">{card.verb}</span> {card.target.label}
            </p>
            {card.evidence && card.evidence_link ? (
              // Quoted from a passage we hold: the source's words, linked to the passage.
              <figure className="flex flex-col gap-1 border-l-2 border-accent pl-3">
                <blockquote className="font-serif text-[16px] leading-[1.6] text-ink-soft">{card.evidence}</blockquote>
                <figcaption>
                  <Link
                    href={`/read/${card.evidence_link.work_id}/${card.evidence_link.part_key}#p-${card.evidence_link.ref}`}
                    className="text-[13px] font-medium"
                  >
                    Read the passage
                  </Link>
                </figcaption>
              </figure>
            ) : (
              card.evidence && (
                // A citation, not a quotation: never styled as the source's words.
                <p className="text-[13px] leading-relaxed text-ink-muted">
                  <span className="font-semibold">Where to find it:</span> {card.evidence}
                </p>
              )
            )}
            <aside aria-label="Why they connect" className="rounded-[14px] bg-accent-wash px-4 py-3">
              <p className="text-[12px] font-semibold text-accent-deep">Why they connect</p>
              <p className="text-[15px] leading-relaxed text-ink">{card.explanation}</p>
              <p className="mt-1 text-[11px] tracking-[0.04em] text-ink-muted uppercase">
                {REVIEW_LABELS[card.review]}
              </p>
            </aside>
            {card.debated && card.debate_note && (
              <p className="rounded-lg bg-debated-wash px-3 py-2 text-[13px] leading-[1.5] text-debated">
                <span className="font-semibold">Debated.</span> {card.debate_note}
              </p>
            )}
            <div className="flex flex-col gap-0.5">
              <p className="text-[12px] font-semibold text-ink-muted">About {other.label}</p>
              <p className="text-[14px] leading-relaxed text-ink-soft">{other.summary}</p>
            </div>
            <KeepButton
              entry={{ kind: "idea", edge_id: card.id }}
              what={`the connection: ${card.source.label} ${card.verb} ${card.target.label}`}
            />
          </section>
        )
      )}

      </StepFrame>

      <nav aria-label="Next" className="flex flex-col gap-3 border-t border-rule pt-5">
        {nextLabel ? (
          <Link
            href={`${here}?step=${index + 1}`}
            className="flex min-h-12 flex-col items-center justify-center rounded-full bg-accent px-5 text-center text-[15px] font-medium text-surface no-underline hover:text-surface"
          >
            {index === intro - 1 ? "Start" : "Continue"}: {nextLabel}
          </Link>
        ) : (
          <p className="text-center text-[14px] text-ink-muted">
            That&apos;s every connection for {idea.label} in this journey.{" "}
            <Link href={`/idea/${idea.id}`}>See them all on its map</Link>
          </p>
        )}
        <TopicSheet
          groups={[
            {
              title: "Go deeper",
              choices: other
                ? [{ href: `/learn/${other.id}`, label: other.label, detail: "Start learning from here instead" }]
                : [],
            },
            {
              title: `Threads through ${idea.label}`,
              choices: threads.map((t) => ({ href: `/thread/${t.id}`, label: t.title, detail: t.premise })),
            },
          ]}
          footer={{ href: "/explore", label: "Back to Explore's suggestions" }}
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
  );
}
