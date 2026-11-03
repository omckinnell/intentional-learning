import Link from "next/link";
import { Suspense } from "react";

import { BackLink } from "@/components/back-link";
import { ConnectExplanationButton } from "@/components/connect-explanation";
import { Card } from "@/components/connection-cards";
import { getIdeas, getPaths } from "@/lib/api";
import type { Idea } from "@/lib/guide";
import { readerAccessToken } from "@/lib/supabase/token";

export const metadata = { title: "Connect two ideas · Intentional Learning" };

const TYPE_NAMES: Record<string, string> = {
  Work: "Works",
  Concept: "Concepts",
  Event: "Events",
  Era: "Eras",
  School: "Schools of thought",
  Person: "People",
  Institution: "Institutions",
  Passage: "Passages",
  StandingQuestion: "Questions",
};

/** Connect two ideas (D-050): routes through the reviewed graph, or an honest "not yet". */
export default function ConnectPage(props: PageProps<"/connect">) {
  return (
    <main className="mx-auto flex w-full max-w-xl flex-1 flex-col gap-5 px-7 pt-5 pb-10">
      <BackLink href="/">Today</BackLink>
      <header className="flex flex-col gap-1">
        <h1 className="font-serif text-[26px] leading-tight font-semibold">Connect two ideas</h1>
        <p className="text-[14px] leading-relaxed text-ink-muted">
          Pick two ideas to see how the library links them, through reviewed connections only.
        </p>
      </header>
      <Suspense fallback={<p className="text-ink-muted">Loading ideas…</p>}>
        <Connect searchParams={props.searchParams} />
      </Suspense>
    </main>
  );
}

function IdeaSelect({ name, label, ideas, value }: { name: string; label: string; ideas: Idea[]; value?: string }) {
  const groups = Object.entries(
    ideas.reduce<Record<string, Idea[]>>((acc, idea) => {
      (acc[idea.type] ??= []).push(idea);
      return acc;
    }, {}),
  );
  return (
    <label className="flex flex-col gap-1.5 text-[13px] font-medium text-ink-muted">
      {label}
      <select
        name={name}
        defaultValue={value ?? ""}
        required
        className="min-h-12 rounded-lg border border-rule-strong bg-surface px-3 text-[16px] text-ink"
      >
        <option value="" disabled>
          Choose an idea
        </option>
        {groups.map(([type, items]) => (
          <optgroup key={type} label={TYPE_NAMES[type] ?? type}>
            {items.map((idea) => (
              <option key={idea.id} value={idea.id}>
                {idea.label}
              </option>
            ))}
          </optgroup>
        ))}
      </select>
    </label>
  );
}

async function Connect({ searchParams }: Pick<PageProps<"/connect">, "searchParams">) {
  const params = await searchParams;
  const start = typeof params.start === "string" ? params.start : undefined;
  const end = typeof params.end === "string" ? params.end : undefined;
  const ideas = await getIdeas();
  const result = start && end && start !== end ? await getPaths(start, end) : null;
  const signedIn = result && result.paths.length ? Boolean(await readerAccessToken()) : false;

  return (
    <>
      {/* A plain GET form: it works before any JavaScript loads. */}
      <form action="/connect" className="flex flex-col gap-3">
        <IdeaSelect name="start" label="From" ideas={ideas} value={start} />
        <IdeaSelect name="end" label="To" ideas={ideas} value={end} />
        <button type="submit" className="min-h-12 rounded-full bg-accent px-5 text-[15px] font-medium text-surface">
          Connect
        </button>
      </form>

      {start && end && start === end && (
        <p className="text-[15px] text-ink-muted">Choose two different ideas.</p>
      )}

      {result &&
        (result.paths.length === 0 ? (
          <p className="rounded-2xl border border-rule bg-surface p-5 text-[15px] leading-relaxed text-ink-soft">
            {result.start.label} and {result.end.label} aren&apos;t connected in the library yet, within
            three steps. That&apos;s an honest answer, not a gap in the search: as more reviewed connections
            are added, a route may appear.
          </p>
        ) : (
          <section className="flex flex-col gap-4">
            {signedIn ? (
              <ConnectExplanationButton start={result.start.id} end={result.end.id} />
            ) : (
              <p className="text-[13px] text-ink-muted">
                <Link href="/sign-in">Sign in</Link> to have the guide explain how they connect.
              </p>
            )}
            {result.paths.map((path, i) => (
              <div key={i} className="flex flex-col gap-2.5">
                <p className="text-[11px] font-semibold tracking-[0.06em] text-ink-muted uppercase">
                  {result.paths.length > 1 ? `Route ${i + 1} · ` : ""}
                  {path.length} {path.length === 1 ? "connection" : "connections"}
                </p>
                {path.map((card) => (
                  <Card key={card.id} card={card} />
                ))}
              </div>
            ))}
            <p className="text-center text-[12px] text-ink-muted">
              {result.paths.length === 1 ? "That's the only route" : `Those are the ${result.paths.length} shortest routes`}{" "}
              within three steps.
            </p>
          </section>
        ))}
    </>
  );
}
