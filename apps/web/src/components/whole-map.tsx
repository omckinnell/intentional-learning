"use client";

import Link from "next/link";
import { useLayoutEffect, useRef, useState } from "react";

import type { Graph } from "@/lib/api";
import { STARTING_POINT_NAMES } from "@/lib/starting-points";

const ZOOMS = [1, 1.8, 3];
// Labels shrink in map units as you zoom in, so they stay about the same size on screen.
const LABEL_SIZE = 34;
// How many connections an idea needs for its name to show at each zoom; tapping always shows.
const LABEL_MIN_DEGREE = [8, 3, 0];

function radius(degree: number): number {
  return 6 + Math.sqrt(degree) * 3.2;
}

/**
 * The whole map (D-063): every idea and connection as one network, each starting point its own
 * neighbourhood. Scroll to pan, zoom with the buttons, tap an idea to light up its connections.
 * Decorative for screen readers, which get the list of ideas under it instead.
 */
export function WholeMap({ graph, explored }: { graph: Graph; explored: string[] }) {
  const [zoom, setZoom] = useState(0);
  const box = useRef<HTMLDivElement>(null);
  // The point at the centre of the view, as a fraction of the map, kept when zooming.
  const focus = useRef({ x: 0.5, y: 0.5 });
  const zoomTo = (next: number) => {
    const el = box.current;
    if (el) {
      focus.current = {
        x: (el.scrollLeft + el.clientWidth / 2) / el.scrollWidth,
        y: (el.scrollTop + el.clientHeight / 2) / el.scrollHeight,
      };
    }
    setZoom(next);
  };
  useLayoutEffect(() => {
    const el = box.current;
    if (!el) return;
    el.scrollLeft = focus.current.x * el.scrollWidth - el.clientWidth / 2;
    el.scrollTop = focus.current.y * el.scrollHeight - el.clientHeight / 2;
  }, [zoom]);
  const [selected, setSelected] = useState<string | null>(null);
  const seen = new Set(explored);
  const byId = new Map(graph.nodes.map((n) => [n.id, n]));
  const touching = new Set(
    selected
      ? graph.edges.flatMap((e) => (e.source === selected || e.target === selected ? [e.source, e.target] : []))
      : [],
  );
  const near = (id: string) => !selected || id === selected || touching.has(id);
  const picked = selected ? byId.get(selected) : undefined;

  return (
    <div className="flex flex-col gap-2">
      <div className="flex items-center justify-between gap-3 text-[13px] text-ink-muted">
        <span>
          {graph.nodes.length} ideas · {graph.edges.length} connections
        </span>
        <span className="flex gap-1.5">
          <button
            type="button"
            aria-label="Zoom out"
            disabled={zoom === 0}
            onClick={() => zoomTo(Math.max(0, zoom - 1))}
            className="flex size-11 items-center justify-center rounded-full border border-rule-strong bg-surface text-[18px] text-ink disabled:opacity-40"
          >
            −
          </button>
          <button
            type="button"
            aria-label="Zoom in"
            disabled={zoom === ZOOMS.length - 1}
            onClick={() => zoomTo(Math.min(ZOOMS.length - 1, zoom + 1))}
            className="flex size-11 items-center justify-center rounded-full border border-rule-strong bg-surface text-[18px] text-ink disabled:opacity-40"
          >
            +
          </button>
        </span>
      </div>

      <div
        ref={box}
        className="aspect-square max-h-[70dvh] w-full overflow-auto overscroll-contain rounded-2xl border border-rule bg-surface"
      >
        <svg
          viewBox="0 0 1000 1000"
          style={{ width: `${ZOOMS[zoom] * 100}%`, minWidth: `${ZOOMS[zoom] * 100}%` }}
          className="block h-auto"
          aria-hidden="true"
          onClick={() => setSelected(null)}
        >
          {graph.regions.map((r) => (
            <text
              key={r.starting_point}
              x={r.x}
              y={r.y}
              textAnchor={r.anchor}
              fontSize={40 / ZOOMS[zoom]}
              fontWeight="600"
              fill="var(--color-rule-strong)"
              opacity="0.9"
              style={{ fontFamily: "var(--font-serif)" }}
            >
              {STARTING_POINT_NAMES[r.starting_point]}
            </text>
          ))}
          {graph.edges.map((e) => {
            const a = byId.get(e.source)!;
            const b = byId.get(e.target)!;
            const lit = selected !== null && (e.source === selected || e.target === selected);
            return (
              <line
                key={e.id}
                x1={a.x}
                y1={a.y}
                x2={b.x}
                y2={b.y}
                stroke={lit ? "var(--color-accent)" : "var(--color-rule-strong)"}
                strokeWidth={lit ? 2.6 : 1.2}
                strokeDasharray={e.review === "ai_reviewed" ? "5 4" : undefined}
                opacity={selected && !lit ? 0.15 : 1}
              />
            );
          })}
          {graph.nodes.map((n) => {
            const r = radius(n.degree);
            const done = seen.has(n.id);
            // With an idea picked, only it and its neighbours are named.
            const showLabel = selected !== null ? near(n.id) : n.degree >= LABEL_MIN_DEGREE[zoom];
            const size = LABEL_SIZE / ZOOMS[zoom];
            return (
              <g
                key={n.id}
                opacity={near(n.id) ? 1 : 0.2}
                onClick={(event) => {
                  event.stopPropagation();
                  setSelected(n.id === selected ? null : n.id);
                }}
                className="cursor-pointer"
              >
                <circle cx={n.x} cy={n.y} r={r + 10} fill="transparent" />
                <circle
                  cx={n.x}
                  cy={n.y}
                  r={r}
                  fill={done ? "var(--color-accent)" : "var(--color-surface)"}
                  stroke={n.id === selected ? "var(--color-accent-deep)" : done ? "var(--color-accent)" : "var(--color-ink-muted)"}
                  strokeWidth={n.id === selected ? 4 : 1.8}
                  strokeDasharray={done ? undefined : "3 3"}
                />
                {showLabel && (
                  <text
                    x={n.x}
                    y={n.y + r + size}
                    textAnchor="middle"
                    fontSize={size}
                    fill="var(--color-ink)"
                    stroke="var(--color-surface)"
                    strokeWidth={size / 4}
                    paintOrder="stroke"
                    style={{ fontFamily: "var(--font-sans)" }}
                  >
                    {n.label.length > 26 ? `${n.label.slice(0, 25).trimEnd()}…` : n.label}
                  </text>
                )}
              </g>
            );
          })}
        </svg>
      </div>

      {picked ? (
        <div className="flex items-center justify-between gap-3 rounded-2xl border border-rule bg-surface px-4 py-3">
          <div className="flex min-w-0 flex-col">
            <span className="text-[11px] font-semibold tracking-[0.06em] text-ink-muted uppercase">
              {picked.type} · {STARTING_POINT_NAMES[picked.starting_point]} · {picked.degree}{" "}
              {picked.degree === 1 ? "connection" : "connections"}
            </span>
            <span className="truncate font-serif text-[18px] font-semibold">{picked.label}</span>
          </div>
          <Link
            href={`/idea/${picked.id}`}
            className="flex min-h-11 flex-none items-center rounded-full bg-accent px-5 text-[14px] font-medium text-surface no-underline hover:text-surface"
          >
            Open
          </Link>
        </div>
      ) : (
        <p className="text-[13px] leading-relaxed text-ink-muted">
          Tap an idea to light up its connections. Bigger dots have more. Solid: explored. Dashed
          lines: connections the AI found and reviewed alone.
        </p>
      )}
    </div>
  );
}
