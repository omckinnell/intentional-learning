"use client";

import { useState, useTransition } from "react";

import { deleteMyAccount } from "@/lib/account-actions";

/** Delete the account after a deliberate second step; it can't be undone (D-058). */
export function DeleteAccount() {
  const [confirming, setConfirming] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [pending, start] = useTransition();

  if (!confirming) {
    return (
      <button
        type="button"
        onClick={() => setConfirming(true)}
        className="flex min-h-11 items-center self-start text-[15px] font-medium text-debated"
      >
        Delete my account
      </button>
    );
  }
  return (
    <div className="flex flex-col gap-3 rounded-[14px] border border-debated/40 bg-debated-wash p-4">
      <p className="text-[15px] leading-relaxed text-ink">
        This deletes your account, your starting points, what you&apos;ve explored and your whole
        commonplace book, for good. Download your data first if you want a copy.
      </p>
      {error && (
        <p role="alert" className="text-[14px] text-debated">
          {error}
        </p>
      )}
      <div className="flex flex-wrap items-center gap-x-5">
        <button
          type="button"
          disabled={pending}
          onClick={() => start(async () => setError(await deleteMyAccount()))}
          className="flex min-h-11 items-center rounded-full bg-debated px-5 text-[15px] font-medium text-surface disabled:opacity-50"
        >
          {pending ? "Deleting…" : "Delete everything"}
        </button>
        <button
          type="button"
          onClick={() => setConfirming(false)}
          className="flex min-h-11 items-center text-[15px] font-medium text-accent"
        >
          Keep my account
        </button>
      </div>
    </div>
  );
}
