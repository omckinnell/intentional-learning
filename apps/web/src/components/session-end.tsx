"use client";

import Link from "next/link";
import { useRouter } from "next/navigation";
import { useEffect, useState, useSyncExternalStore, useTransition } from "react";

import { KeepButton } from "@/components/keep-button";
import { keep, type KeepResult } from "@/lib/commonplace-actions";
import { parse, readRaw, save, subscribe } from "@/lib/session";
import { endOfSession, type SessionEnd } from "@/lib/session-actions";

/**
 * The end of a session (D-057, DESIGN.md "Session end"): what you read, not how long; one
 * optional idea to carry; one next step, saved for later and never started automatically.
 */
export function SessionEndView() {
  const router = useRouter();
  const raw = useSyncExternalStore(subscribe, readRaw, () => undefined);
  const session = raw === undefined ? undefined : parse(raw);
  const [end, setEnd] = useState<SessionEnd | null>(null);
  const [, start] = useTransition();
  const since = session?.startedAt;

  useEffect(() => {
    if (since) start(async () => setEnd(await endOfSession(since)));
  }, [since]);

  if (session === undefined) return null; // before the device's storage has been read
  if (!session) {
    return (
      <p className="text-[15px] leading-relaxed text-ink-soft">
        No session is running. <Link href="/session">Start one</Link> whenever you like.
      </p>
    );
  }

  const lastRead = end?.signedIn ? end.summary?.parts[0] : undefined;
  const finish = () => {
    save(null);
    router.push("/");
  };
  const keepReading = () => {
    save({ ...session, minutes: null });
    if (lastRead) router.push(`/read/${lastRead.work_id}/${lastRead.part_key}`);
    else router.back();
  };

  return (
    <div className="flex flex-col gap-6">
      {!end ? (
        <p className="text-ink-muted">Gathering what you read…</p>
      ) : !end.signedIn ? (
        <p className="text-[15px] leading-relaxed text-ink-soft">
          <Link href="/sign-in">Sign in</Link> to see what you read in a session and keep an idea
          to carry.
        </p>
      ) : (
        <>
          <WhatYouRead end={end} />
          <Carry />
          {end.next && <NextStep next={end.next} />}
        </>
      )}
      <div className="flex flex-col gap-1 border-t border-rule pt-4">
        <button
          type="button"
          onClick={finish}
          className="flex min-h-11 items-center justify-center rounded-full bg-accent px-6 text-[15px] font-medium text-surface"
        >
          Finish
        </button>
        <button type="button" onClick={keepReading} className="flex min-h-11 items-center justify-center text-[15px] font-medium text-accent">
          Keep reading anyway
        </button>
      </div>
    </div>
  );
}

function WhatYouRead({ end }: { end: Extract<SessionEnd, { signedIn: true }> }) {
  const s = end.summary;
  const nothing = !s || (s.parts.length === 0 && s.explored.length === 0 && s.kept === 0);
  return (
    <section aria-labelledby="read" className="flex flex-col gap-2">
      <h2 id="read" className="text-[13px] font-medium tracking-[0.06em] text-ink-muted uppercase">
        What you read
      </h2>
      {nothing ? (
        <p className="text-[15px] text-ink-soft">Nothing opened this time, and that&apos;s fine.</p>
      ) : (
        <ul className="flex flex-col gap-1.5 text-[15px] leading-relaxed">
          {s.parts.map((p) => (
            <li key={p.work_id}>
              <Link href={`/read/${p.work_id}/${p.part_key}`} className="font-serif text-[17px]">
                {p.work_title}
                {p.part_label ? `, ${p.part_label.split(":")[0]}` : ""}
              </Link>
            </li>
          ))}
          {s.explored.length > 0 && (
            <li className="text-ink-soft">
              New to you:{" "}
              {s.explored.map((e, i) => (
                <span key={e.id}>
                  {i > 0 && ", "}
                  <Link href={`/idea/${e.id}`}>{e.label}</Link>
                </span>
              ))}
            </li>
          )}
          {s.kept > 0 && (
            <li className="text-ink-soft">
              {s.kept === 1 ? "One thing" : `${s.kept} things`} kept in your{" "}
              <Link href="/commonplace">commonplace book</Link>
            </li>
          )}
        </ul>
      )}
    </section>
  );
}

/** One optional idea to carry, in the reader's own words; kept in the commonplace book. */
function Carry() {
  const [result, setResult] = useState<KeepResult | null>(null);
  const [pending, start] = useTransition();
  const submit = (form: FormData) => {
    const body = String(form.get("carry") ?? "").trim();
    if (body) start(async () => setResult(await keep({ kind: "idea", body })));
  };
  return (
    <section aria-labelledby="carry" className="flex flex-col gap-2">
      <h2 id="carry" className="text-[13px] font-medium tracking-[0.06em] text-ink-muted uppercase">
        One idea to carry
      </h2>
      {result === "saved" ? (
        <p className="text-[15px] text-ink-soft">
          Kept in your <Link href="/commonplace">commonplace book</Link>.
        </p>
      ) : (
        <form
          // Not a form action: React resets those after submitting, losing the words on failure.
          onSubmit={(event) => {
            event.preventDefault();
            submit(new FormData(event.currentTarget));
          }}
          className="flex flex-col gap-2">
          <label htmlFor="carry-text" className="text-[14px] text-ink-soft">
            Optional. In a sentence, what will you take away?
          </label>
          <textarea
            id="carry-text"
            name="carry"
            rows={2}
            maxLength={2000}
            className="rounded-xl border border-rule-strong bg-surface px-3 py-2 text-[15px] text-ink"
          />
          {result === "error" && (
            <p role="alert" className="text-[14px] text-debated">
              Couldn&apos;t keep that just now. Try again.
            </p>
          )}
          <button
            type="submit"
            disabled={pending}
            className="flex min-h-11 items-center self-end rounded-full border border-rule-strong px-5 text-[14px] font-medium text-accent disabled:opacity-50"
          >
            {pending ? "Keeping…" : "Keep it"}
          </button>
        </form>
      )}
    </section>
  );
}

function NextStep({ next }: { next: NonNullable<Extract<SessionEnd, { signedIn: true }>["next"]> }) {
  return (
    <section aria-labelledby="next" className="flex flex-col gap-2">
      <h2 id="next" className="text-[13px] font-medium tracking-[0.06em] text-ink-muted uppercase">
        Next time, perhaps
      </h2>
      <div className="flex flex-col gap-1 rounded-[18px] border border-rule bg-surface px-[18px] pt-3.5 pb-1">
        <p className="font-serif text-[18px] font-semibold">
          <Link href={`/idea/${next.idea.id}`}>{next.idea.label}</Link>
        </p>
        <p className="text-[14px] leading-relaxed text-ink-soft">
          {next.reason
            ? `${next.reason.source} ${next.reason.verb} ${next.reason.target}.`
            : next.idea.summary}
        </p>
        <KeepButton entry={{ kind: "idea", node_id: next.idea.id }} what={next.idea.label} label="Save for later" />
      </div>
    </section>
  );
}
