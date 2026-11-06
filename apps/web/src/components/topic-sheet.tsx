"use client";

import Link from "next/link";
import { useRef } from "react";

export type TopicChoice = { href: string; label: string; detail?: string };
export type TopicGroup = { title: string; choices: TopicChoice[] };

/**
 * "Change topic" (D-064): a sheet of places to go instead of the next step. A choice, never an
 * automatic next thing. Used by the reader, Understand and Explore.
 */
export function TopicSheet({ groups, footer }: { groups: TopicGroup[]; footer?: TopicChoice }) {
  const dialog = useRef<HTMLDialogElement>(null);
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
          {groups
            .filter((g) => g.choices.length > 0)
            .map((g) => (
              <section key={g.title} className="flex flex-col gap-2">
                <h3 className="text-[11px] font-semibold tracking-[0.06em] text-ink-muted uppercase">{g.title}</h3>
                {g.choices.map((c) => (
                  <Link
                    key={c.href}
                    href={c.href}
                    className="flex flex-col gap-0.5 rounded-[14px] border border-rule px-4 py-3 text-ink no-underline hover:border-accent hover:text-ink"
                  >
                    <span className="font-serif text-[17px]">{c.label}</span>
                    {c.detail && <span className="text-[13px] leading-snug text-ink-muted">{c.detail}</span>}
                  </Link>
                ))}
              </section>
            ))}
          {footer && (
            <Link href={footer.href} className="flex min-h-11 items-center text-[15px] font-medium">
              {footer.label}
            </Link>
          )}
        </div>
      </dialog>
    </>
  );
}
