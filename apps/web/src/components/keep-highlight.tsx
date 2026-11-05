"use client";

import Link from "next/link";
import { useImperativeHandle, useRef, useState, useTransition, type Ref } from "react";

import { keep, type KeepResult } from "@/lib/commonplace-actions";

export type KeepHighlightHandle = { open: (highlight: { ref: string; text: string }) => void };

/**
 * Keeping highlighted words (D-055): the source's words with their citation, and an optional
 * note in the reader's own words, kept apart so the two never blur (PRD principle 6).
 */
export function KeepHighlight({
  ref,
  workId,
  workTitle,
  signedIn,
}: {
  ref: Ref<KeepHighlightHandle>;
  workId: string;
  workTitle: string;
  signedIn: boolean | null;
}) {
  const dialog = useRef<HTMLDialogElement>(null);
  const [highlight, setHighlight] = useState<{ ref: string; text: string } | null>(null);
  const [result, setResult] = useState<KeepResult | null>(null);
  const [pending, start] = useTransition();

  useImperativeHandle(ref, () => ({
    open(next) {
      setHighlight(next);
      setResult(signedIn ? null : "signin");
      dialog.current?.showModal();
    },
  }));
  const close = () => dialog.current?.close();

  const submit = (form: FormData) =>
    start(async () => {
      if (!highlight) return;
      const note = String(form.get("note") ?? "").trim();
      setResult(
        await keep({
          kind: "passage",
          work_id: workId,
          ref: highlight.ref,
          highlight: highlight.text,
          ...(note ? { body: note } : {}),
        }),
      );
    });

  return (
    <dialog
      ref={dialog}
      aria-label="Keep this"
      className="fixed inset-x-0 top-auto bottom-0 m-0 w-full max-w-none rounded-t-2xl border border-rule bg-surface text-ink backdrop:bg-ink/30 sm:inset-x-auto sm:top-1/2 sm:bottom-auto sm:left-1/2 sm:max-w-md sm:-translate-x-1/2 sm:-translate-y-1/2 sm:rounded-2xl"
    >
      <div className="flex flex-col gap-4 px-5 pt-4 pb-6">
        <div className="flex items-center justify-between">
          <h2 className="text-[15px] font-semibold">Keep in your commonplace book</h2>
          <button type="button" onClick={close} className="min-h-11 px-1 text-[14px] font-medium text-accent">
            Close
          </button>
        </div>
        {highlight && (
          <blockquote className="border-l-2 border-accent pl-3 font-serif text-[16px] leading-[1.6]">
            {highlight.text}
            <footer className="mt-1 font-sans text-[12px] text-ink-muted">
              {workTitle}, {highlight.ref}
            </footer>
          </blockquote>
        )}
        {result === "signin" ? (
          <p className="text-[15px] text-ink-soft">
            <Link href="/sign-in">Sign in</Link> to keep passages. Your commonplace book is private to you.
          </p>
        ) : result === "saved" ? (
          <p className="text-[15px] text-ink-soft">
            Kept. <Link href="/commonplace">Open your commonplace book</Link>
          </p>
        ) : (
          <form
          // Not a form action: React resets those after submitting, losing the words on failure.
          onSubmit={(event) => {
            event.preventDefault();
            submit(new FormData(event.currentTarget));
          }}
          className="flex flex-col gap-3">
            <label className="flex flex-col gap-1.5 text-[13px] font-medium text-ink-muted">
              Your note (optional)
              <textarea
                name="note"
                rows={3}
                maxLength={2000}
                placeholder="Why this matters to you, or a question it raises"
                className="rounded-xl border border-rule-strong bg-paper px-3 py-2 text-[15px] font-normal text-ink"
              />
            </label>
            {result === "error" && (
              <p role="alert" className="text-[14px] text-debated">
                Couldn&apos;t keep that just now. Try again.
              </p>
            )}
            <button
              type="submit"
              disabled={pending}
              className="flex min-h-11 items-center justify-center rounded-full bg-accent px-6 text-[15px] font-medium text-surface disabled:opacity-50"
            >
              {pending ? "Keeping…" : "Keep"}
            </button>
          </form>
        )}
      </div>
    </dialog>
  );
}
