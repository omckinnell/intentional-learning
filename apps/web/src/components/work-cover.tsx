import type { StartingPointId } from "@/lib/starting-points";

const CLOTH: Record<StartingPointId, string> = {
  philosophy: "var(--color-cloth-philosophy)",
  politics: "var(--color-cloth-politics)",
  war: "var(--color-cloth-war)",
  money: "var(--color-cloth-money)",
  revolutions: "var(--color-cloth-revolutions)",
};

const SIZES = {
  sm: { width: "w-14", title: "text-[9px]", author: "text-[5.5px]", gap: "gap-1", pad: "p-1.5" },
  md: { width: "w-28", title: "text-[15px]", author: "text-[8px]", gap: "gap-2", pad: "p-3" },
  lg: { width: "w-36", title: "text-[19px]", author: "text-[9px]", gap: "gap-2.5", pad: "p-3.5" },
} as const;

/** "Hobbes's Leviathan" reads as "Leviathan" on a cover, with the author above it. */
export function coverTitle(title: string): string {
  const match = title.match(/^[A-Z][\w\s.]*?(?:'s|’s|')\s+(.+)$/);
  return match ? match[1] : title;
}

export type CoverWork = {
  title: string;
  author: string | null;
  date_label: string | null;
  starting_point: StartingPointId;
};

/**
 * A typographic cover for a work (D-067): book cloth in its starting point's colour, cream
 * lettering, a fine inset border and a darker spine edge. No images, so nothing to license.
 * Decorative: the title is always also given in text beside or below it.
 */
export function WorkCover({ work, size = "md" }: { work: CoverWork; size?: keyof typeof SIZES }) {
  const s = SIZES[size];
  return (
    <div
      aria-hidden="true"
      className={`relative aspect-[2/3] ${s.width} flex-none overflow-hidden rounded-[4px_8px_8px_4px] shadow-[0_6px_14px_rgba(30,34,38,0.22)]`}
      style={{ background: CLOTH[work.starting_point] }}
    >
      {/* Light from above, and the spine's shadow on the left. */}
      <div className="absolute inset-0 bg-[linear-gradient(180deg,rgba(255,255,255,0.10),rgba(0,0,0,0.12))]" />
      <div className="absolute inset-y-0 left-0 w-[7%] bg-[linear-gradient(90deg,rgba(0,0,0,0.28),rgba(0,0,0,0))]" />
      <div className={`absolute inset-[6%] flex flex-col items-center justify-between rounded-[2px] border border-cream/35 ${s.pad} text-center text-cream`}>
        <span className={`${s.author} leading-tight font-medium tracking-[0.14em] uppercase opacity-80`}>
          {work.author?.split(" (")[0]}
        </span>
        <span className={`flex flex-col items-center ${s.gap}`}>
          <span className={`font-serif ${s.title} leading-[1.15] font-semibold`}>{coverTitle(work.title)}</span>
          <span className="block h-px w-1/3 bg-cream/50" />
        </span>
        <span className={`${s.author} tracking-[0.08em] opacity-70`}>{work.date_label}</span>
      </div>
    </div>
  );
}

/** A thin bar under a cover: how far into the work the reader has got. */
export function CoverProgress({ index, total }: { index: number; total: number }) {
  const share = total > 0 ? (index + 1) / total : 0;
  return (
    <span className="block h-[3px] overflow-hidden rounded-full bg-rule" title={`Part ${index + 1} of ${total}`}>
      <span className="block h-full rounded-full bg-accent" style={{ width: `${share * 100}%` }} />
    </span>
  );
}
