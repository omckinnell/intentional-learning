"use client";

import Link from "next/link";
import { useRef } from "react";

import type { PartLink } from "@/lib/api";
import type { ConnectionCard } from "@/lib/guide";

/**
 * "Change topic" (D-064): leave this run of steps for the next chapter, or follow one of this
 * part's connections out of the work. A choice, never an automatic next thing.
 */
export function ChangeTopic({
  workId,
  workTitle,
  nextPart,
  connections,
}: {
  workId: string;
  workTitle: string;
  nextPart: PartLink | null;
  connections: ConnectionCard[];
}) {
  const dialog = useRef<HTMLDialogElement>(null);
  const onward = connections.slice(0, 4).map((c) => ({
    card: c,
    other: c.source.id === workId ? c.target : c.source,
  }));

  return (
    <>
      <button
        type="button"
        onClick={() => dialog.current?.showModal()}
        className="flex min-h-12 items-center justify-center rounded-full border border-rule-strong bg-surface px-5 text-[15px] font-medium text-accent"
      >
        Change topic
      </button>
      <dialog
        ref={dialog}
        aria-label="Change topic"
        className="fixed inset-x-0 top-auto bottom-0 m-0 max-h-[80dvh] w-full max-w-none overflow-y-auto rounded-t-2xl border border-rule bg-surface text-ink backdrop:bg-ink/30 sm:inset-x-auto sm:top-1/2 sm:bottom-auto sm:left-1/2 sm:max-w-md sm:-translate-x-1/2 sm:-translate-y-1/2 sm:rounded-2xl"
      >
        <div className="flex flex-col gap-4 px-5 pt-4 pb-6">
          <div className="flex items-center justify-between">
            <h2 className="text-[15px] font-semibold">Where next?</h2>
            <button
              type="button"
              onClick={() => dialog.current?.close()}
              className="min-h-11 px-1 text-[14px] font-medium text-accent"
            >
              Close
            </button>
          </div>
          {nextPart && (
            <Link
              href={`/read/${workId}/${nextPart.key}`}
              className="flex flex-col gap-0.5 rounded-[14px] border border-rule px-4 py-3 text-ink no-underline hover:border-accent hover:text-ink"
            >
              <span className="text-[11px] font-semibold tracking-[0.06em] text-ink-muted uppercase">
                Skip ahead in {workTitle}
              </span>
              <span className="font-serif text-[17px]">{nextPart.label ?? "Next part"}</span>
            </Link>
          )}
          {onward.length > 0 && (
            <section className="flex flex-col gap-2">
              <h3 className="text-[11px] font-semibold tracking-[0.06em] text-ink-muted uppercase">
                Follow a connection
              </h3>
              {onward.map(({ card, other }) => (
                <Link
                  key={card.id}
                  href={other.readable ? `/read/${other.id}` : `/idea/${other.id}`}
                  className="flex flex-col gap-0.5 rounded-[14px] border border-rule px-4 py-3 text-ink no-underline hover:border-accent hover:text-ink"
                >
                  <span className="font-serif text-[17px]">{other.label}</span>
                  <span className="text-[13px] leading-snug text-ink-muted">
                    {card.source.label} {card.verb} {card.target.label}
                  </span>
                </Link>
              ))}
            </section>
          )}
          <Link href="/explore" className="flex min-h-11 items-center text-[15px] font-medium">
            Something else entirely: Explore
          </Link>
        </div>
      </dialog>
    </>
  );
}
