"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import { useEffect, useSyncExternalStore } from "react";

import { minutesLeft, parse, readRaw, save, subscribe } from "@/lib/session";

const TICK_MS = 15_000;

/** The time now, to the last quarter-minute: a calm clock, not a countdown in seconds. */
function useClock(): number {
  return useSyncExternalStore(
    (onTick) => {
      const id = window.setInterval(onTick, TICK_MS);
      return () => window.clearInterval(id);
    },
    () => Math.floor(Date.now() / TICK_MS) * TICK_MS,
    () => 0,
  );
}

/**
 * A quiet strip at the top of every page while a session is on (D-057). When the chosen time is
 * up it says so and offers to wrap up, but never interrupts: the reader can keep going.
 */
export function SessionBar() {
  const session = parse(useSyncExternalStore(subscribe, readRaw, () => null));
  const now = useClock();
  const path = usePathname();
  const focus = Boolean(session?.focus);

  // Focus mode hides the guide and other ways away from the text (globals.css).
  useEffect(() => {
    document.documentElement.dataset.focus = focus ? "on" : "off";
  }, [focus]);

  if (!session || now === 0 || path.startsWith("/session")) return null;
  const left = minutesLeft(session, now);
  const over = left === 0;

  return (
    <div
      role="status"
      className={`sticky top-0 z-20 flex min-h-11 flex-wrap items-center justify-between gap-x-3 border-b px-5 text-[13px] ${
        over ? "border-accent bg-accent-wash text-accent-deep" : "border-rule bg-surface text-ink-muted"
      }`}
    >
      <span>
        {over
          ? "Time's up. Wrap up when you reach a good place to stop."
          : left === null
            ? "Reading session"
            : `${session.minutes}-minute session · about ${left} min left`}
        {focus && !over ? " · focus on" : ""}
      </span>
      <span className="flex items-center gap-4">
        {over && (
          <button
            type="button"
            onClick={() => save({ ...session, minutes: null })}
            className="flex min-h-11 items-center font-medium text-accent"
          >
            Keep going
          </button>
        )}
        <Link href="/session/end" className="flex min-h-11 items-center font-medium">
          {over ? "Wrap up" : "End"}
        </Link>
      </span>
    </div>
  );
}
