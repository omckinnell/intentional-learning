"use client";

import { useRouter } from "next/navigation";
import { useEffect, useRef, type ReactNode } from "react";

/** Swipes shorter than this, or more vertical than horizontal, are scrolling, not turning. */
const SWIPE_PX = 60;
/** Above this many steps, segments would be slivers: show one continuous bar instead. */
const MAX_SEGMENTS = 16;

/**
 * Stories-style steps (D-065), around any step-by-step view: segment bars showing where you
 * are, swipe left for the next step and right for the last (arrow keys on a keyboard), and a
 * short slide in the direction travelled. Buttons below still do the same; nothing advances
 * by itself.
 */
export function StepFrame({
  index,
  total,
  nextHref,
  backHref,
  direction,
  children,
}: {
  index: number;
  total: number;
  nextHref: string | null;
  backHref: string | null;
  direction: "next" | "back";
  children: ReactNode;
}) {
  const router = useRouter();
  const start = useRef<{ x: number; y: number } | null>(null);

  const go = (href: string | null) => {
    if (!href) return;
    navigator.vibrate?.(8); // a light tick where the phone supports it (not iPhone)
    router.push(href);
  };

  useEffect(() => {
    const onKey = (event: KeyboardEvent) => {
      const target = event.target as HTMLElement | null;
      if (target?.closest("input, textarea, [contenteditable], dialog[open]")) return;
      if (event.key === "ArrowRight" && nextHref) router.push(nextHref);
      if (event.key === "ArrowLeft" && backHref) router.push(backHref);
    };
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  }, [nextHref, backHref, router]);

  return (
    <div className="flex flex-col gap-5">
      <Progress index={index} total={total} />
      <div
        key={index}
        className={direction === "back" ? "step-in-back" : "step-in-next"}
        onTouchStart={(event) => {
          const t = event.touches[0];
          start.current = { x: t.clientX, y: t.clientY };
        }}
        onTouchEnd={(event) => {
          const from = start.current;
          start.current = null;
          // Selecting text (to explain or keep it) is not a swipe.
          if (!from || !window.getSelection()?.isCollapsed) return;
          const t = event.changedTouches[0];
          const dx = t.clientX - from.x;
          const dy = t.clientY - from.y;
          if (Math.abs(dx) < SWIPE_PX || Math.abs(dx) < Math.abs(dy) * 1.5) return;
          go(dx < 0 ? nextHref : backHref);
        }}
      >
        <div className="flex flex-col gap-5">{children}</div>
      </div>
    </div>
  );
}

function Progress({ index, total }: { index: number; total: number }) {
  if (total <= 1) return null;
  const label = `Step ${index + 1} of ${total}`;
  return (
    <div role="progressbar" aria-label={label} aria-valuemin={1} aria-valuemax={total} aria-valuenow={index + 1}>
      {total <= MAX_SEGMENTS ? (
        <div className="flex gap-1">
          {Array.from({ length: total }, (_, i) => (
            <span
              key={i}
              className={`h-[3px] flex-1 rounded-full ${i <= index ? "bg-accent" : "bg-rule"}`}
            />
          ))}
        </div>
      ) : (
        <div className="h-[3px] overflow-hidden rounded-full bg-rule">
          <div className="h-full rounded-full bg-accent" style={{ width: `${((index + 1) / total) * 100}%` }} />
        </div>
      )}
    </div>
  );
}
