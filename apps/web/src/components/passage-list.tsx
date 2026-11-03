"use client";

import { useEffect, useState } from "react";

import type { Passage } from "@/lib/api";

type PassageListProps = {
  passages: Passage[];
  partLabel: string | null;
  modernAvailable: boolean;
};

/**
 * The text of one part, source-first. The optional modern-spelling view (D-028) swaps in
 * modern_body and is labelled for as long as it's on; the original is always what's cited.
 */
export function PassageList({ passages, partLabel, modernAvailable }: PassageListProps) {
  const [modern, setModern] = useState(false);
  const prefix = partLabel ? `${partLabel} · ` : null;

  // The text streams in after the page shell, so the browser's own jump to #p-<ref> misses it.
  useEffect(() => {
    if (window.location.hash) {
      document.getElementById(window.location.hash.slice(1))?.scrollIntoView();
    }
  }, []);

  return (
    <div className="flex flex-col gap-5">
      {modernAvailable && (
        <div className="flex flex-wrap items-center justify-between gap-3">
          <button
            type="button"
            aria-pressed={modern}
            onClick={() => setModern(!modern)}
            className={`min-h-11 rounded-full border px-4 text-sm font-medium ${
              modern
                ? "border-accent bg-accent text-surface"
                : "border-rule-strong bg-surface text-ink"
            }`}
          >
            Modern spelling
          </button>
          {modern && (
            <p role="status" className="rounded-full bg-debated-wash px-3 py-1.5 text-xs font-medium text-debated">
              Modern spelling · not the original text
            </p>
          )}
        </div>
      )}

      {passages.map((passage, i) => {
        // Sub-headings within a part, e.g. Hobbes's margin notes, shown where they change.
        const sub =
          prefix && passage.section?.startsWith(prefix) ? passage.section.slice(prefix.length) : null;
        const previousSub = i > 0 ? passages[i - 1].section : partLabel;
        const body = modern && passage.modern_body ? passage.modern_body : passage.body;
        return (
          <section key={passage.ref} id={`p-${passage.ref}`} className="flex flex-col gap-2">
            {sub && passage.section !== previousSub && (
              <h2 className="text-xs font-semibold tracking-[0.06em] text-ink-muted uppercase">
                {sub}
              </h2>
            )}
            <div className="flex gap-2 sm:gap-3">
              <a
                href={`#p-${passage.ref}`}
                aria-label={`Passage ${passage.ref}`}
                className="w-8 flex-none pt-1.5 text-right font-sans text-[11px] text-ink-muted no-underline sm:w-10"
              >
                {passage.ref}
              </a>
              <div className="flex min-w-0 flex-col gap-3 font-serif text-[18px] leading-[1.65]">
                {body.split("\n\n").map((paragraph, j) => (
                  <p key={j}>{paragraph}</p>
                ))}
              </div>
            </div>
          </section>
        );
      })}
    </div>
  );
}
