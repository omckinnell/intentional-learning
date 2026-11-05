"use client";

import Link from "next/link";
import { useState, useTransition } from "react";

import type { NewEntry } from "@/lib/api";
import { keep, type KeepResult } from "@/lib/commonplace-actions";

/**
 * What the reader can do with today's reflection (DESIGN.md: nothing is saved unless chosen,
 * and "Just sit with it" is a full option): write and keep, sit with it, or simply leave.
 * ``entry`` is what keeping saves; the reader's words become its body, after ``prefix``.
 */
export function ReflectResponse({ entry, prefix = "" }: { entry: NewEntry; prefix?: string }) {
  const [mode, setMode] = useState<"choose" | "write" | "sit">("choose");
  const [result, setResult] = useState<KeepResult | null>(null);
  const [pending, start] = useTransition();
  const [text, setText] = useState(""); // held here, so a failed keep never loses the words
  const quiet = "flex min-h-11 items-center text-[15px] font-medium text-accent";

  if (result === "saved") {
    return (
      <p className="text-[15px] text-ink-soft">
        Kept in your <Link href="/commonplace">commonplace book</Link>.
      </p>
    );
  }
  if (mode === "sit") {
    return (
      <div className="flex flex-col gap-1">
        <p className="text-[15px] leading-relaxed text-ink-soft">Take as long as you like. Nothing is saved.</p>
        <Link href="/" className={quiet}>
          Back to Today
        </Link>
      </div>
    );
  }
  if (mode === "write") {
    const submit = () => {
      const body = text.trim();
      if (!body && entry.kind === "note") return; // a note needs words; a question can be kept bare
      start(async () => setResult(await keep({ ...entry, ...(body ? { body: prefix + body } : {}) } as NewEntry)));
    };
    return (
      <form
        onSubmit={(event) => {
          event.preventDefault();
          submit();
        }}
        className="flex flex-col gap-2"
      >
        <label htmlFor="thoughts" className="text-[14px] text-ink-soft">
          Your thoughts. Only you will see them.
        </label>
        <textarea
          id="thoughts"
          name="thoughts"
          value={text}
          onChange={(event) => setText(event.target.value)}
          rows={5}
          maxLength={2000}
          autoFocus
          className="rounded-xl border border-rule-strong bg-surface px-3 py-2 text-[16px] text-ink"
        />
        {result === "signin" && (
          <p className="text-[14px] text-ink-soft">
            <Link href="/sign-in">Sign in</Link> to keep what you write.
          </p>
        )}
        {result === "error" && (
          <p role="alert" className="text-[14px] text-debated">
            Couldn&apos;t keep that just now. Try again.
          </p>
        )}
        <div className="flex items-center justify-between gap-3">
          <button type="button" onClick={() => setMode("choose")} className={quiet}>
            Never mind
          </button>
          <button
            type="submit"
            disabled={pending}
            className="flex min-h-11 items-center rounded-full bg-accent px-6 text-[15px] font-medium text-surface disabled:opacity-50"
          >
            {pending ? "Keeping…" : "Keep it"}
          </button>
        </div>
      </form>
    );
  }
  return (
    <div className="flex flex-wrap items-center gap-x-6 gap-y-1">
      <button
        type="button"
        onClick={() => setMode("write")}
        className="flex min-h-11 items-center rounded-full border border-rule-strong bg-surface px-5 text-[15px] font-medium text-accent"
      >
        Write about it
      </button>
      <button type="button" onClick={() => setMode("sit")} className={quiet}>
        Just sit with it
      </button>
    </div>
  );
}
