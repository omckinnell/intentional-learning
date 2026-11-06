"use client";

import Link from "next/link";
import { useEffect, useState } from "react";

import type { ExploredResult } from "@/lib/api";
import { markExplored } from "@/lib/explored-actions";

/**
 * Marks an idea explored once the page has opened (D-051). The first time, it says so: a small
 * "new on your map" moment (D-066) that fades by itself and asks nothing of the reader.
 */
export function MarkExplored({ nodeId, how, label }: { nodeId: string; how: "seen" | "read"; label?: string }) {
  const [lit, setLit] = useState<ExploredResult | null>(null);

  useEffect(() => {
    let timer: number | undefined;
    markExplored(nodeId, how)
      .then((result) => {
        if (result?.new && label) {
          setLit(result);
          timer = window.setTimeout(() => setLit(null), 4500);
        }
      })
      .catch(() => {});
    return () => window.clearTimeout(timer);
  }, [nodeId, how, label]);

  if (!lit) return null;
  return (
    <Link
      href="/progress"
      role="status"
      className="toast-in fixed bottom-24 left-1/2 z-30 flex w-max max-w-[calc(100vw-2rem)] -translate-x-1/2 items-center gap-2.5 rounded-full border border-accent/30 bg-surface px-4 py-2.5 text-[14px] text-ink no-underline shadow-[0_4px_16px_rgba(30,34,38,0.16)] hover:text-ink lg:bottom-8"
    >
      <span aria-hidden="true" className="flex size-6 flex-none items-center justify-center rounded-full bg-accent text-[13px] text-surface">
        ✦
      </span>
      <span>
        <span className="font-semibold">New on your map:</span> {label}
        <span className="text-ink-muted">
          {" "}
          · {lit.explored} of {lit.total}
        </span>
      </span>
    </Link>
  );
}
