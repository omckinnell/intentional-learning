/** A small source label: "Primary source", "Public domain", an author and date. */
export function Chip({ children }: { children: React.ReactNode }) {
  return (
    <span className="rounded-full border border-rule-strong px-2.5 py-1 text-xs font-medium text-ink-soft">
      {children}
    </span>
  );
}
