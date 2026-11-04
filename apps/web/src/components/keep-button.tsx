"use client";

import Link from "next/link";
import { useState, useTransition } from "react";

import type { NewEntry } from "@/lib/api";
import { keep, type KeepResult } from "@/lib/commonplace-actions";

/** Keeps an idea or connection in the commonplace book; says so once it's kept (D-055). */
export function KeepButton({
  entry,
  what,
  label = "Keep",
  saved = false,
  className = "",
}: {
  entry: NewEntry;
  /** What's being kept, for screen readers: a page may have many Keep buttons. */
  what: string;
  /** The button's words; "Keep" unless the context calls for another, like "Save for later". */
  label?: string;
  saved?: boolean;
  className?: string;
}) {
  const [result, setResult] = useState<KeepResult | null>(saved ? "saved" : null);
  const [pending, start] = useTransition();
  const base = `flex min-h-11 items-center text-[14px] font-medium ${className}`;

  if (result === "saved") {
    return (
      <Link href="/commonplace" className={base}>
        Kept in your commonplace book
      </Link>
    );
  }
  if (result === "signin") {
    return (
      <Link href="/sign-in" className={base}>
        Sign in to keep this
      </Link>
    );
  }
  return (
    <button
      type="button"
      disabled={pending}
      onClick={() => start(async () => setResult(await keep(entry)))}
      aria-label={pending || result === "error" ? undefined : `${label} ${what}`}
      className={`${base} text-accent`}
    >
      {pending ? "Keeping…" : result === "error" ? "Couldn't keep that. Try again" : label}
    </button>
  );
}
