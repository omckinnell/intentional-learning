import type { ConnectionCard } from "@/lib/guide";

const W = 420;
const H = 340;
const CX = W / 2;
const CY = H / 2;
const RX = 78; // an ellipse leaves room at the sides for labels
const RY = 122;

type Neighbour = { id: string; label: string; explored: boolean };

function shorten(label: string, max = 15): string {
  return label.length > max ? `${label.slice(0, max - 1).trimEnd()}…` : label;
}

/**
 * One idea and its neighbours, one step out only (D-005, D-051). Ideas the reader has explored
 * are solid; the rest are dashed: the frontier. Decorative for screen readers, which get the
 * list of ways onward under it instead.
 */
export function LocalMap({
  ideaId,
  ideaLabel,
  connections,
  explored,
}: {
  ideaId: string;
  ideaLabel: string;
  connections: ConnectionCard[];
  explored: Set<string>;
}) {
  const neighbours = [
    ...new Map(
      connections.map((c) => {
        const other = c.source.id === ideaId ? c.target : c.source;
        return [other.id, { id: other.id, label: other.label, explored: explored.has(other.id) }];
      }),
    ).values(),
  ] satisfies Neighbour[];

  const placed = neighbours.map((n, i) => {
    const angle = (i / neighbours.length) * 2 * Math.PI - Math.PI / 2;
    const x = CX + RX * Math.cos(angle);
    const y = CY + RY * Math.sin(angle);
    const side = Math.cos(angle);
    const anchor: "start" | "end" | "middle" = side > 0.1 ? "start" : side < -0.1 ? "end" : "middle";
    const lx = x + (anchor === "start" ? 16 : anchor === "end" ? -16 : 0);
    const ly = anchor === "middle" ? y + (Math.sin(angle) > 0 ? 26 : -18) : y + 4;
    return { ...n, x, y, anchor, lx, ly };
  });

  return (
    <svg
      viewBox={`0 0 ${W} ${H}`}
      className="w-full rounded-2xl border border-rule bg-surface"
      aria-hidden="true"
    >
      {placed.map((n) => (
        <line key={`l-${n.id}`} x1={CX} y1={CY} x2={n.x} y2={n.y} stroke="var(--color-rule-strong)" strokeWidth="1.2" />
      ))}
      {placed.map((n) => (
        <a key={n.id} href={`/idea/${n.id}`} tabIndex={-1}>
          <circle
            cx={n.x}
            cy={n.y}
            r="12"
            fill={n.explored ? "var(--color-accent)" : "var(--color-surface)"}
            stroke={n.explored ? "var(--color-accent)" : "var(--color-ink-muted)"}
            strokeWidth="1.6"
            strokeDasharray={n.explored ? undefined : "3 3"}
          />
          <text
            x={n.lx}
            y={n.ly}
            textAnchor={n.anchor}
            fontSize="15"
            fill="var(--color-ink)"
            style={{ fontFamily: "var(--font-sans)" }}
          >
            {shorten(n.label)}
          </text>
        </a>
      ))}
      <circle cx={CX} cy={CY} r="24" fill="var(--color-accent)" />
      <text
        x={CX}
        y={CY + 42}
        textAnchor="middle"
        fontSize="16"
        fontWeight="600"
        fill="var(--color-ink)"
        style={{ fontFamily: "var(--font-serif)" }}
      >
        {shorten(ideaLabel, 30)}
      </text>
    </svg>
  );
}
