"use client";

import { startTransition, useActionState, useState, useTransition } from "react";

import { keep, remove } from "@/lib/commonplace-actions";

/** A note in the reader's own words, kept on its own. */
export function NoteForm() {
  const [state, write, pending] = useActionState(
    async (_: { ok: boolean; key: number }, form: FormData) => {
      const body = String(form.get("note") ?? "").trim();
      if (!body) return { ok: false, key: _.key };
      return { ok: (await keep({ kind: "note", body })) === "saved", key: _.key + 1 };
    },
    { ok: true, key: 0 },
  );
  return (
    <form
      // Not a form action: React resets those after submitting, losing the words on failure.
      // A kept note bumps the key instead, which clears the box.
      onSubmit={(event) => {
        event.preventDefault();
        const form = new FormData(event.currentTarget);
        startTransition(() => write(form));
      }}
      className="flex flex-col gap-2"
      key={state.key}
    >
      <label htmlFor="note" className="text-[13px] font-medium text-ink-muted">
        Write a note
      </label>
      <textarea
        id="note"
        name="note"
        rows={2}
        maxLength={2000}
        placeholder="A thought, a question, something to come back to"
        className="rounded-xl border border-rule-strong bg-surface px-3 py-2 text-[15px] text-ink"
      />
      {!state.ok && (
        <p role="alert" className="text-[14px] text-debated">
          Couldn&apos;t keep that note. Try again.
        </p>
      )}
      <button
        type="submit"
        disabled={pending}
        className="flex min-h-11 items-center self-end rounded-full border border-rule-strong px-5 text-[14px] font-medium text-accent disabled:opacity-50"
      >
        {pending ? "Keeping…" : "Keep note"}
      </button>
    </form>
  );
}

/** Delete one entry, or everything, after a second tap to confirm. Deleting can't be undone. */
export function DeleteButton({ entryId, label }: { entryId?: string; label: string }) {
  const [confirming, setConfirming] = useState(false);
  const [pending, start] = useTransition();
  const quiet = "flex min-h-11 items-center px-1 text-[13px] font-medium";
  if (!confirming) {
    return (
      <button type="button" onClick={() => setConfirming(true)} className={`${quiet} text-ink-muted`}>
        {label}
      </button>
    );
  }
  return (
    <span className="flex items-center gap-3 text-[13px]">
      <span className="text-ink-muted">{entryId ? "Delete for good?" : "Delete everything for good?"}</span>
      <button
        type="button"
        disabled={pending}
        onClick={() => start(async () => void (await remove(entryId)))}
        className={`${quiet} text-debated`}
      >
        {pending ? "Deleting…" : "Delete"}
      </button>
      <button type="button" onClick={() => setConfirming(false)} className={`${quiet} text-accent`}>
        Keep it
      </button>
    </span>
  );
}
