"use client";

import Link from "next/link";
import { startTransition, useActionState, useEffect, useRef, useState } from "react";

import { ConnectionCards } from "@/components/connection-cards";
import { GuideBlocks } from "@/components/guide-blocks";
import { KeepHighlight, type KeepHighlightHandle } from "@/components/keep-highlight";
import { LEVELS, type ConnectionCard, type Level, type Summaries } from "@/lib/guide";
import { askGuide, explainGuide, type AskOutcome, type Problem } from "@/lib/guide-actions";

type GuideSheetProps = {
  workId: string;
  partKey: string;
  partLabel: string | null;
  summaries: Summaries;
  connections: ConnectionCard[];
  workTitle: string;
  refsOnPage: string[];
  /** null when sign-in isn't configured at all (local development). */
  signedIn: boolean | null;
  /** The level the reader gave this work's starting point at onboarding, if any (D-052). */
  accountLevel: Level | null;
};

const LEVEL_KEY = "guide-level";

const TAB_NAMES = { summary: "Summary", ask: "Ask", connections: "Connections" } as const;

const LEVEL_NAMES: Record<Level, string> = {
  beginner: "New to this",
  intermediate: "Familiar",
  advanced: "Advanced",
};

const PROBLEMS: Record<Problem, string> = {
  "sign-in": "Sign in to ask the guide or have it explain a passage.",
  length: "Ask a question between 3 and 500 characters, or highlight less text.",
  "not-in-passage": "Highlight words within a single passage to have them explained.",
  unavailable: "The guide isn't available right now.",
  failed: "The guide couldn't answer that just now. Try again, or ask it another way.",
};

/**
 * The guide, as a sheet over the reader (D-008: a companion, never a destination). Summary is a
 * reviewed orientation to read before the part (D-038); Ask is cited Q&A (D-033); Connections
 * are the work's published links in the graph (D-049).
 */
export function GuideSheet({
  workId,
  partKey,
  partLabel,
  summaries,
  connections,
  workTitle,
  refsOnPage,
  signedIn,
  accountLevel,
}: GuideSheetProps) {
  const dialog = useRef<HTMLDialogElement>(null);
  const [tab, setTab] = useState<"summary" | "ask" | "connections">("summary");
  const [level, setLevel] = useState<Level>(accountLevel ?? "beginner");
  const refs = new Set(refsOnPage);
  const close = () => dialog.current?.close();

  // Signed-in readers start at the level they gave this starting point at onboarding (D-052);
  // changing it here lasts while the page is open. Otherwise it's remembered on this device.
  const open = () => {
    if (!accountLevel) {
      try {
        const saved = localStorage.getItem(LEVEL_KEY);
        if (saved && (LEVELS as string[]).includes(saved)) setLevel(saved as Level);
      } catch {}
    }
    dialog.current?.showModal();
  };
  const chooseLevel = (next: Level) => {
    setLevel(next);
    if (accountLevel) return;
    try {
      localStorage.setItem(LEVEL_KEY, next);
    } catch {}
  };

  type Request = FormData | { ref: string; text: string };
  const [history, ask, asking] = useActionState(
    async (previous: AskOutcome[], request: Request) => [
      ...previous,
      request instanceof FormData
        ? await askGuide(workId, partKey, String(request.get("question") ?? ""))
        : await explainGuide(workId, partKey, request.ref, request.text),
    ],
    [],
  );

  // Highlight-to-explain (D-040): words selected within one passage offer an Explain button.
  const [highlight, setHighlight] = useState<{ ref: string; text: string } | null>(null);
  useEffect(() => {
    const onSelection = () => setHighlight(highlightIn(window.getSelection()));
    document.addEventListener("selectionchange", onSelection);
    return () => document.removeEventListener("selectionchange", onSelection);
  }, []);
  const keepDialog = useRef<KeepHighlightHandle>(null);
  const explain = () => {
    if (!highlight) return;
    setTab("ask");
    dialog.current?.showModal();
    window.getSelection()?.removeAllRanges();
    // Signed-out readers see the Ask tab's sign-in prompt instead of a request that can't succeed.
    if (signedIn) startTransition(() => ask(highlight));
  };

  const available = LEVELS.filter((l) => summaries[l]);
  const blocks = summaries[level];

  return (
    <>
      {highlight && (
        <div className="fixed bottom-20 left-1/2 z-10 flex -translate-x-1/2 gap-2">
          <button
            type="button"
            data-focus-hide
            onClick={explain}
            className="min-h-12 rounded-full bg-accent px-5 text-[15px] font-medium whitespace-nowrap text-surface shadow-[0_2px_10px_rgba(30,34,38,0.18)]"
          >
            Explain this
          </button>
          <button
            type="button"
            onClick={() => {
              keepDialog.current?.open(highlight);
              window.getSelection()?.removeAllRanges();
            }}
            className="min-h-12 rounded-full border border-rule-strong bg-surface px-5 text-[15px] font-medium whitespace-nowrap text-accent shadow-[0_2px_10px_rgba(30,34,38,0.12)]"
          >
            Keep this
          </button>
        </div>
      )}
      <KeepHighlight ref={keepDialog} workId={workId} workTitle={workTitle} signedIn={signedIn} />
      <button
        type="button"
        data-focus-hide
        onClick={open}
        className="fixed bottom-5 left-1/2 z-10 min-h-12 -translate-x-1/2 rounded-full border border-rule-strong bg-surface px-6 text-[15px] font-medium text-accent shadow-[0_2px_10px_rgba(30,34,38,0.12)]"
      >
        Guide
      </button>

      <dialog
        ref={dialog}
        aria-label="Guide"
        // A bottom sheet on phones; a panel down the right-hand side from lg up.
        className="fixed inset-x-0 top-auto bottom-0 m-0 h-[85dvh] max-h-[85dvh] w-full max-w-none overflow-y-auto rounded-t-2xl border border-rule bg-surface text-ink backdrop:bg-ink/30 lg:inset-y-0 lg:right-0 lg:left-auto lg:h-dvh lg:max-h-none lg:w-[28rem] lg:rounded-none lg:border-y-0 lg:border-r-0"
      >
        <div className="flex flex-col gap-5 px-5 pt-4 pb-8">
          <div className="flex items-center justify-between gap-3">
            <div role="tablist" aria-label="Guide" className="flex gap-1 rounded-full bg-neutral-wash p-1">
              {(["summary", "ask", "connections"] as const).map((t) => (
                <button
                  key={t}
                  type="button"
                  role="tab"
                  aria-selected={tab === t}
                  onClick={() => setTab(t)}
                  className={`min-h-10 rounded-full px-4 text-[14px] font-medium ${
                    tab === t ? "bg-surface text-ink shadow-sm" : "text-ink-muted"
                  }`}
                >
                  {TAB_NAMES[t]}
                </button>
              ))}
            </div>
            <button type="button" onClick={close} className="min-h-11 px-2 text-[14px] font-medium text-ink-muted">
              Close
            </button>
          </div>

          {tab === "connections" ? (
            <section role="tabpanel" aria-label="Connections">
              <ConnectionCards
                cards={connections}
                workId={workId}
                workTitle={workTitle}
                partLabel={partLabel}
                onCite={close}
              />
            </section>
          ) : tab === "summary" ? (
            <section role="tabpanel" aria-label="Summary" className="flex flex-col gap-4">
              {available.length === 0 ? (
                <p className="text-[15px] text-ink-muted">
                  There&apos;s no summary for {partLabel ?? "this part"} yet. You can still ask the guide about it.
                </p>
              ) : (
                <>
                  <div role="radiogroup" aria-label="Reading level" className="flex flex-wrap gap-2">
                    {LEVELS.map((l) => (
                      <button
                        key={l}
                        type="button"
                        role="radio"
                        aria-checked={level === l}
                        disabled={!summaries[l]}
                        onClick={() => chooseLevel(l)}
                        className={`min-h-10 rounded-full border px-3.5 text-[13px] font-medium disabled:opacity-40 ${
                          level === l ? "border-accent bg-accent-wash text-accent-deep" : "border-rule-strong text-ink"
                        }`}
                      >
                        {LEVEL_NAMES[l]}
                      </button>
                    ))}
                  </div>
                  {blocks ? (
                    <GuideBlocks blocks={blocks} refsOnPage={refs} onCite={close} />
                  ) : (
                    <p className="text-[15px] text-ink-muted">
                      No summary at this level for this part. Try {LEVEL_NAMES[available[0]].toLowerCase()}.
                    </p>
                  )}
                  <p className="border-t border-rule pt-3 text-[12px] leading-relaxed text-ink-muted">
                    A short orientation to read before the part, not instead of it. Written by the guide
                    (AI), checked against the text, and reviewed.
                  </p>
                </>
              )}
            </section>
          ) : (
            <section role="tabpanel" aria-label="Ask" className="flex flex-col gap-5">
              {history.map((outcome, i) => (
                <article key={i} className="flex flex-col gap-3 border-b border-rule pb-5">
                  {outcome.highlightRef ? (
                    <p className="text-[14px] text-ink-muted">
                      Explain{" "}
                      <span className="font-serif text-[15px] text-ink">&ldquo;{outcome.question}&rdquo;</span>{" "}
                      ({outcome.highlightRef})
                    </p>
                  ) : (
                    <p className="font-medium">{outcome.question}</p>
                  )}
                  {outcome.ok ? (
                    <>
                      <GuideBlocks blocks={outcome.data.answer.blocks} refsOnPage={refs} onCite={close} />
                      {outcome.data.checks.quotes_removed > 0 && (
                        <p className="text-[12px] text-ink-muted">
                          {outcome.data.checks.quotes_removed === 1
                            ? "One quote was left out because it didn't match the text exactly."
                            : `${outcome.data.checks.quotes_removed} quotes were left out because they didn't match the text exactly.`}
                        </p>
                      )}
                    </>
                  ) : (
                    <p role="alert" className="text-[14px] text-ink-muted">
                      {PROBLEMS[outcome.problem]}
                      {outcome.problem === "sign-in" && (
                        <>
                          {" "}
                          <Link href="/sign-in">Sign in</Link>
                        </>
                      )}
                    </p>
                  )}
                </article>
              ))}

              {signedIn ? (
                <form action={ask} className="flex flex-col gap-3">
                  <label htmlFor="guide-question" className="text-[14px] text-ink-muted">
                    Ask about {partLabel ?? "this text"}. The guide answers from the text and shows you where.
                  </label>
                  <textarea
                    id="guide-question"
                    name="question"
                    required
                    minLength={3}
                    maxLength={500}
                    rows={3}
                    disabled={asking}
                    className="rounded-lg border border-rule-strong bg-paper px-3 py-2.5 text-[16px] leading-snug"
                  />
                  <button
                    type="submit"
                    disabled={asking}
                    className="min-h-12 rounded-full bg-accent px-5 text-[15px] font-medium text-surface disabled:opacity-60"
                  >
                    {asking ? "Reading the passages…" : "Ask"}
                  </button>
                  <p className="text-[12px] leading-relaxed text-ink-muted">
                    It explains and cites; it won&apos;t write essays or graded work.
                  </p>
                </form>
              ) : signedIn === false ? (
                <p className="text-[15px] text-ink-muted">
                  <Link href="/sign-in">Sign in</Link> to ask the guide about this text or have it
                  explain words you highlight. Reading and summaries stay open to everyone.
                </p>
              ) : (
                <p className="text-[15px] text-ink-muted">Asking needs sign-in, which isn&apos;t set up here.</p>
              )}
            </section>
          )}
        </div>
      </dialog>
    </>
  );
}

const MAX_HIGHLIGHT = 600;

/** The passage and words a selection covers, if it lies within one passage of the text. */
function highlightIn(selection: Selection | null): { ref: string; text: string } | null {
  if (!selection || selection.isCollapsed || !selection.anchorNode || !selection.focusNode) return null;
  const passageOf = (node: Node) =>
    (node instanceof Element ? node : node.parentElement)?.closest<HTMLElement>('section[id^="p-"]');
  const passage = passageOf(selection.anchorNode);
  if (!passage || passage !== passageOf(selection.focusNode)) return null;
  const ref = passage.id.slice(2);
  // Drop the passage's own citation number if the selection began on it.
  let text = selection.toString().replace(/\s+/g, " ").trim();
  if (text.startsWith(`${ref} `)) text = text.slice(ref.length + 1);
  if (text.length < 1) return null;
  if (text.length > MAX_HIGHLIGHT) text = text.slice(0, text.lastIndexOf(" ", MAX_HIGHLIGHT));
  return { ref, text };
}
