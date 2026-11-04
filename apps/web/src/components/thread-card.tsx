import Link from "next/link";

import type { ThreadSummary } from "@/lib/api";
import { STARTING_POINT_NAMES } from "@/lib/starting-points";

/** "Bridge · Politics & Power → War & Conflict", or "Thread · Politics & Power". */
export function threadKicker(t: ThreadSummary): string {
  return t.bridge
    ? `Bridge · ${STARTING_POINT_NAMES[t.from_point]} → ${STARTING_POINT_NAMES[t.to_point]}`
    : `Thread · ${STARTING_POINT_NAMES[t.from_point]}`;
}

/** A thread in a list: where it goes, why, and its stops at a glance. */
export function ThreadCard({ thread: t }: { thread: ThreadSummary }) {
  return (
    <Link
      href={`/thread/${t.id}`}
      className="flex flex-col gap-1.5 rounded-[18px] border border-rule bg-surface p-[18px] text-ink no-underline hover:border-accent hover:text-ink"
    >
      <span className="text-[11px] font-semibold tracking-[0.06em] text-ink-muted uppercase">{threadKicker(t)}</span>
      <span className="font-serif text-[20px] leading-snug font-semibold text-accent">{t.title}</span>
      <span className="text-[14px] leading-relaxed text-ink-soft">{t.premise}</span>
      <span className="text-[12px] leading-relaxed text-ink-muted">
        {t.stops.length} stops: {t.stops.map((s) => s.label).join(" → ")}
      </span>
    </Link>
  );
}
