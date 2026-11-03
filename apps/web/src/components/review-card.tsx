"use client";

import { useRouter } from "next/navigation";
import { useEffect, useState, useTransition } from "react";

import { decide } from "@/lib/review-actions";
import {
  REJECT_REASONS,
  type Decision,
  type DecisionResult,
  type ReviewNode,
  type ReviewQueue,
} from "@/lib/review";

const VERDICT_WORDS = { include: "included", reject: "rejected", skip: "skipped" } as const;

function NodeCard({ node }: { node: ReviewNode }) {
  return (
    <div className="flex flex-col gap-1 rounded-xl border border-rule bg-surface px-4 py-3">
      <p className="text-[11px] font-semibold tracking-[0.06em] text-ink-muted uppercase">{node.type}</p>
      <p className="font-serif text-[17px] leading-snug font-semibold">{node.label}</p>
      <p className="text-[13px] leading-relaxed text-ink-soft">{node.summary}</p>
    </div>
  );
}

/**
 * One proposed connection at a time, decided in a tap or a key (D-016): Include, Reject with an
 * optional reason, or Skip. Review is blind; the judge's view appears only after deciding.
 */
export function ReviewCard({ queue }: { queue: ReviewQueue }) {
  const router = useRouter();
  const [rejecting, setRejecting] = useState(false);
  const [last, setLast] = useState<DecisionResult | null>(null);
  const [failed, setFailed] = useState(false);
  const [pending, startTransition] = useTransition();
  const item = queue.item;

  const submit = (decision: Decision) => {
    if (!item || pending) return;
    startTransition(async () => {
      const result = await decide(item.id, decision);
      setFailed(result === null);
      if (result) setLast(result);
      setRejecting(false);
      router.refresh(); // loads the next connection
    });
  };

  // Keyboard shortcuts for desktop: I include, S skip, R reject, then 1–5 for a reason.
  useEffect(() => {
    const onKey = (event: KeyboardEvent) => {
      if (event.metaKey || event.ctrlKey || event.altKey) return;
      const key = event.key.toLowerCase();
      if (key === "i") submit({ verdict: "include" });
      else if (key === "s") submit({ verdict: "skip" });
      else if (key === "r") setRejecting(true);
      else if (rejecting && key >= "1" && key <= "5") {
        submit({ verdict: "reject", reason: REJECT_REASONS[Number(key) - 1] });
      } else if (rejecting && key === "0") submit({ verdict: "reject" });
    };
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  });

  return (
    <div className="flex flex-col gap-5">
      <p className="text-[13px] text-ink-muted">
        {queue.remaining} to review · {queue.reviewed} decided
        {queue.agreement.rate !== null &&
          ` · the judge agreed with you on ${Math.round(queue.agreement.rate * 100)}% of ${queue.agreement.decisions}`}
      </p>

      {last && (
        <p role="status" className="rounded-lg bg-neutral-wash px-3.5 py-2.5 text-[13px] leading-relaxed text-ink-soft">
          You {VERDICT_WORDS[last.verdict]} the last one.{" "}
          {last.judge_verdict
            ? `The judge ${VERDICT_WORDS[last.judge_verdict]} it${last.judge_reason ? ` (${last.judge_reason})` : ""}: ${last.judge_rationale}`
            : "The judge had no verdict."}
        </p>
      )}
      {failed && (
        <p role="alert" className="text-[14px] text-debated">
          That decision wasn&apos;t saved. Try again.
        </p>
      )}

      {!item ? (
        <p className="rounded-2xl border border-rule bg-surface p-5 text-[15px] text-ink-soft">
          Nothing left to review. New candidates appear here after the next generation run.
        </p>
      ) : (
        <article aria-busy={pending} className={`flex flex-col gap-4 ${pending ? "opacity-60" : ""}`}>
          <NodeCard node={item.source} />
          <div className="flex flex-col gap-0.5 px-1">
            <p className="text-[15px] font-semibold text-accent">{item.type.replaceAll("_", " ")}</p>
            <p className="text-[12px] text-ink-muted">{item.type_meaning}</p>
          </div>
          <NodeCard node={item.target} />

          <div className="flex flex-col gap-1.5">
            <p className="text-[11px] font-semibold tracking-[0.06em] text-ink-muted uppercase">Explanation</p>
            <p className="text-[15px] leading-relaxed">{item.explanation}</p>
          </div>
          <div className="flex flex-col gap-1.5">
            <p className="text-[11px] font-semibold tracking-[0.06em] text-ink-muted uppercase">Evidence</p>
            <p className="font-serif text-[15px] leading-relaxed">{item.evidence}</p>
            {item.evidence_link && (
              <a
                href={`/read/${item.evidence_link.work_id}/${item.evidence_link.part_key}#p-${item.evidence_link.ref}`}
                target="_blank"
                rel="noreferrer"
                className="self-start text-[13px] font-medium"
              >
                Read {item.evidence_link.ref} in context
              </a>
            )}
          </div>

          {rejecting ? (
            <div className="flex flex-col gap-2">
              <p className="text-[13px] text-ink-muted">Why? (optional)</p>
              <div className="flex flex-wrap gap-2">
                {REJECT_REASONS.map((reason, i) => (
                  <button
                    key={reason}
                    type="button"
                    disabled={pending}
                    onClick={() => submit({ verdict: "reject", reason })}
                    className="min-h-11 rounded-full border border-rule-strong px-4 text-[14px]"
                  >
                    {reason}
                    <span className="ml-1.5 hidden text-[11px] text-ink-muted sm:inline">{i + 1}</span>
                  </button>
                ))}
                <button
                  type="button"
                  disabled={pending}
                  onClick={() => submit({ verdict: "reject" })}
                  className="min-h-11 rounded-full px-4 text-[14px] text-ink-muted"
                >
                  No reason
                </button>
              </div>
              <button type="button" onClick={() => setRejecting(false)} className="min-h-11 self-start text-[13px] text-ink-muted">
                Back
              </button>
            </div>
          ) : (
            <div className="grid grid-cols-3 gap-2">
              <button
                type="button"
                disabled={pending}
                onClick={() => submit({ verdict: "include" })}
                className="min-h-12 rounded-full bg-accent text-[15px] font-medium text-surface"
              >
                Include
              </button>
              <button
                type="button"
                disabled={pending}
                onClick={() => setRejecting(true)}
                className="min-h-12 rounded-full border border-rule-strong text-[15px] font-medium"
              >
                Reject
              </button>
              <button
                type="button"
                disabled={pending}
                onClick={() => submit({ verdict: "skip" })}
                className="min-h-12 rounded-full text-[15px] font-medium text-ink-muted"
              >
                Skip
              </button>
            </div>
          )}
          <p className="hidden text-center text-[11px] text-ink-muted sm:block">Keys: I include · R reject · S skip</p>
        </article>
      )}
    </div>
  );
}
