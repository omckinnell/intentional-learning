import type { GuideBlock } from "@/lib/guide";

type GuideBlocksProps = {
  blocks: GuideBlock[];
  /** Refs of the passages on this page; citations to them link to the passage. */
  refsOnPage: Set<string>;
  onCite?: () => void;
};

const LABELS: Record<GuideBlock["kind"], string> = {
  quote: "From the source",
  interpretation: "Guide's interpretation",
  disagreement: "Readers disagree",
  background: "Background · not from the text",
};

function Citation({ refId, refsOnPage, onCite }: { refId: string } & Omit<GuideBlocksProps, "blocks">) {
  if (!refsOnPage.has(refId)) return <span>{refId}</span>;
  return (
    <a href={`#p-${refId}`} onClick={onCite} className="font-medium">
      {refId}
    </a>
  );
}

/**
 * The guide's writing, with source and interpretation kept visibly apart (PRD principle 6):
 * the source's words in the reading typeface with their citation, the guide's own words in the
 * interface typeface under a label, and disagreement and background in their own boxes.
 */
export function GuideBlocks({ blocks, refsOnPage, onCite }: GuideBlocksProps) {
  return (
    <div className="flex flex-col gap-4">
      {blocks.map((block, i) => {
        // One label per run of the same kind, so two interpretations in a row read as one.
        const label = i === 0 || blocks[i - 1].kind !== block.kind ? LABELS[block.kind] : null;
        const heading = label && (
          <p className="text-[11px] font-semibold tracking-[0.06em] text-ink-muted uppercase">{label}</p>
        );

        if (block.kind === "quote") {
          return (
            <figure key={i} className="flex flex-col gap-1.5">
              {heading}
              <blockquote className="border-l-2 border-accent pl-3 font-serif text-[16px] leading-[1.6]">
                {block.text}
              </blockquote>
              <figcaption className="pl-3 text-[12px] text-ink-muted">
                <Citation refId={block.ref} refsOnPage={refsOnPage} onCite={onCite} />
              </figcaption>
            </figure>
          );
        }
        if (block.kind === "interpretation") {
          return (
            <div key={i} className="flex flex-col gap-1.5">
              {heading}
              <p className="text-[15px] leading-[1.6]">{block.text}</p>
              {block.refs.length > 0 && (
                <p className="text-[12px] text-ink-muted">
                  Rests on{" "}
                  {block.refs.map((ref, j) => (
                    <span key={ref}>
                      {j > 0 && " · "}
                      <Citation refId={ref} refsOnPage={refsOnPage} onCite={onCite} />
                    </span>
                  ))}
                </p>
              )}
            </div>
          );
        }
        return (
          <div
            key={i}
            className={`flex flex-col gap-1.5 rounded-lg px-3.5 py-3 ${
              block.kind === "disagreement" ? "bg-debated-wash text-debated" : "bg-neutral-wash text-ink-soft"
            }`}
          >
            <p className="text-[11px] font-semibold tracking-[0.06em] uppercase">{LABELS[block.kind]}</p>
            <p className="text-[14px] leading-[1.55]">{block.text}</p>
          </div>
        );
      })}
    </div>
  );
}
