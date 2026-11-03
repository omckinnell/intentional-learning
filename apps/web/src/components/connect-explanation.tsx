"use client";

import { useState, useTransition } from "react";

import { explainIdeas } from "@/lib/connect-actions";
import type { ConnectExplanation } from "@/lib/guide";

/** "Explain how they connect": the guide's short account, written only from the paths shown. */
export function ConnectExplanationButton({ start, end }: { start: string; end: string }) {
  const [result, setResult] = useState<ConnectExplanation | null>(null);
  const [failed, setFailed] = useState(false);
  const [pending, startTransition] = useTransition();

  if (result?.explanation) {
    return (
      <div className="flex flex-col gap-1.5 rounded-xl bg-surface px-4 py-3.5">
        <p className="text-[11px] font-semibold tracking-[0.06em] text-ink-muted uppercase">
          Guide&apos;s interpretation
        </p>
        <p className="text-[15px] leading-[1.6]">{result.explanation}</p>
        <p className="text-[12px] text-ink-muted">
          Written only from the connections below{result.uses.length ? `, using ${result.uses.length}` : ""}.
        </p>
      </div>
    );
  }
  return (
    <div className="flex flex-col gap-2">
      <button
        type="button"
        disabled={pending}
        onClick={() =>
          startTransition(async () => {
            const r = await explainIdeas(start, end);
            setFailed(!r?.explanation);
            setResult(r);
          })
        }
        className="min-h-12 rounded-full border border-rule-strong bg-surface px-5 text-[15px] font-medium text-accent disabled:opacity-60"
      >
        {pending ? "Reading the connections…" : "Explain how they connect"}
      </button>
      {failed && (
        <p role="alert" className="text-[13px] text-ink-muted">
          The guide couldn&apos;t explain that just now. The connections below still show the way.
        </p>
      )}
    </div>
  );
}
