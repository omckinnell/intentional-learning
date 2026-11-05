import Link from "next/link";

import { KeepButton } from "@/components/keep-button";
import type { CardNode, ConnectionCard } from "@/lib/guide";

export const REVIEW_LABELS: Record<ConnectionCard["review"], string> = {
  curated: "Curated",
  human_reviewed: "AI-found · reviewed by a person",
  ai_reviewed: "AI-found · AI-reviewed",
};

/** Every idea has a page with its local map (D-051); the current one isn't linked. */
function NodeName({ node, current }: { node: CardNode; current: string }) {
  if (node.id === current) return <span>{node.label}</span>;
  return (
    <Link href={`/idea/${node.id}`} className="font-semibold">
      {node.label}
    </Link>
  );
}

/** One connection. ``workId`` is the work being read, if any: its name isn't linked. */
export function Card({
  card,
  workId = "",
  onCite,
}: {
  card: ConnectionCard;
  workId?: string;
  onCite?: () => void;
}) {
  const other = card.source.id === workId ? card.target : card.source;
  const link = card.evidence_link;
  const here = link && link.work_id === workId && card.in_this_part;
  return (
    <article className="flex flex-col gap-2.5 rounded-xl border border-rule bg-surface px-4 py-3.5">
      <p className="font-serif text-[16px] leading-snug">
        <NodeName node={card.source} current={workId} /> {card.verb}{" "}
        <NodeName node={card.target} current={workId} />
      </p>
      <p className="text-[12px] leading-relaxed text-ink-muted">{other.summary}</p>
      <p className="text-[14px] leading-[1.55]">{card.explanation}</p>
      {card.evidence && !link && (
        // A citation, not a quotation: never styled as the source's words (PRD principle 6).
        <p className="text-[12px] leading-relaxed text-ink-muted">
          <span className="font-semibold">Where to find it:</span> {card.evidence}
        </p>
      )}
      {card.evidence && link && (
        <p className="border-l-2 border-accent pl-3 font-serif text-[14px] leading-[1.55] text-ink-soft">
          {card.evidence}
          {link && (
            <>
              {" "}
              <a
                href={here ? `#p-${link.ref}` : `/read/${link.work_id}/${link.part_key}#p-${link.ref}`}
                onClick={here ? onCite : undefined}
                className="font-sans text-[12px] font-medium"
              >
                {here ? "Go to passage" : "Read it"}
              </a>
            </>
          )}
        </p>
      )}
      {card.debated && (
        <div className="rounded-lg bg-debated-wash px-3 py-2 text-[13px] leading-[1.5] text-debated">
          <span className="font-semibold">Debated.</span> {card.debate_note}
        </div>
      )}
      {card.open_question && (
        <div className="rounded-lg bg-accent-wash px-3 py-2 text-[13px] leading-[1.5] text-accent-deep">
          <span className="font-semibold">Open question:</span> {card.open_question}
        </div>
      )}
      <div className="-mb-2 flex flex-wrap items-center justify-between gap-x-3">
        <p className="text-[11px] tracking-[0.04em] text-ink-muted uppercase">{REVIEW_LABELS[card.review]}</p>
        <KeepButton
          entry={{ kind: "idea", edge_id: card.id }}
          what={`the connection: ${card.source.label} ${card.verb} ${card.target.label}`}
        />
      </div>
    </article>
  );
}

/**
 * A work's connections as cards (D-049): typed, explained and evidenced (D-004), with how each
 * was checked. Those evidenced in the part being read come first; the list visibly ends.
 */
export function ConnectionCards({
  cards,
  workId,
  workTitle,
  partLabel,
  onCite,
}: {
  cards: ConnectionCard[];
  workId: string;
  workTitle: string;
  partLabel: string | null;
  onCite?: () => void;
}) {
  if (cards.length === 0) {
    return <p className="text-[15px] text-ink-muted">No connections for {workTitle} yet.</p>;
  }
  const here = cards.filter((c) => c.in_this_part);
  const rest = cards.filter((c) => !c.in_this_part);
  const heading = "text-[11px] font-semibold tracking-[0.06em] text-ink-muted uppercase";
  return (
    <div className="flex flex-col gap-3">
      {here.length > 0 && (
        <>
          <p className={heading}>In {partLabel ?? "this part"}</p>
          {here.map((c) => (
            <Card key={c.id} card={c} workId={workId} onCite={onCite} />
          ))}
        </>
      )}
      {rest.length > 0 && (
        <>
          <p className={`${heading} ${here.length ? "pt-2" : ""}`}>{here.length ? `Elsewhere in ${workTitle}` : workTitle}</p>
          {rest.map((c) => (
            <Card key={c.id} card={c} workId={workId} onCite={onCite} />
          ))}
        </>
      )}
      <p className="pt-1 text-center text-[12px] text-ink-muted">
        That&apos;s every connection for {workTitle}, for now.{" "}
        <Link href={`/idea/${workId}`}>See it on the map</Link>
      </p>
    </div>
  );
}
