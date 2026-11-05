import type { ClaimLabel } from "@/lib/api";

/** The four labels every Understand claim carries (PRD §7, DESIGN.md colours). */
const LABELS: Record<ClaimLabel, { name: string; style: string }> = {
  fact: { name: "Established fact", style: "bg-accent-wash text-accent-deep" },
  disputed: { name: "Disputed", style: "bg-debated-wash text-debated" },
  interpretation: { name: "Expert interpretation", style: "bg-neutral-wash text-ink-soft" },
  speculation: { name: "Speculation", style: "border border-dashed border-rule-strong text-ink-muted" },
};

export function ClaimLabelChip({ label }: { label: ClaimLabel }) {
  const { name, style } = LABELS[label];
  return (
    <span className={`inline-block self-start rounded-full px-2 py-0.5 text-[11px] font-semibold tracking-[0.02em] ${style}`}>
      {name}
    </span>
  );
}
