import Link from "next/link";
import { Suspense } from "react";

import { BackLink } from "@/components/back-link";
import { REVIEW_LABELS } from "@/components/connection-cards";
import { ThreadCard } from "@/components/thread-card";
import { getExplore, type Explore } from "@/lib/api";
import { STARTING_POINT_NAMES } from "@/lib/starting-points";
import { readerAccessToken } from "@/lib/supabase/token";

export const metadata = { title: "Explore · Intentional Learning" };

/** Explore (D-054): at most three suggestions, each saying why, and then a visible end. */
export default function ExplorePage() {
  return (
    <main className="mx-auto flex w-full max-w-md flex-1 flex-col gap-4 px-6 pt-5 pb-10">
      <BackLink href="/">Today</BackLink>
      <header className="flex flex-col gap-1">
        <h1 className="font-serif text-[28px] leading-tight font-semibold">Explore</h1>
        <p className="text-[15px] leading-relaxed text-ink-muted">
          Three ideas, each picked for a reason you can see.
        </p>
      </header>
      <Suspense fallback={<p className="text-ink-muted">Finding three…</p>}>
        <Suggestions />
      </Suspense>
    </main>
  );
}

async function Suggestions() {
  const token = await readerAccessToken();
  const explore = await getExplore(token);
  const { suggestions } = explore;

  return (
    <>
      {suggestions.length > 0 && (
        <ol className="flex flex-col gap-3">
          {suggestions.map((s) => (
            <li key={s.idea.id}>
              <SuggestionCard suggestion={s} />
            </li>
          ))}
        </ol>
      )}
      <p className="px-0.5 text-center text-[14px] leading-relaxed text-ink-muted">
        {endLine(explore, Boolean(token))}
      </p>
      {explore.featured && (
        <section aria-labelledby="featured" className="flex flex-col gap-2">
          <h2 id="featured" className="text-[13px] font-medium tracking-[0.06em] text-ink-muted uppercase">
            A bridge for you
          </h2>
          <ThreadCard thread={explore.featured} />
          <Link href="/threads" className="flex min-h-11 items-center self-start text-[14px] font-medium">
            All threads
          </Link>
        </section>
      )}
      <Link
        href="/connect"
        className="flex items-center justify-between gap-3 border-t border-rule px-0.5 pt-4 text-ink no-underline hover:text-ink"
      >
        <span className="flex flex-col gap-0.5">
          <span className="font-serif text-[17px]">Connect two ideas</span>
          <span className="text-[13px] text-ink-muted">Pick any two and see how they link</span>
        </span>
        <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.6" aria-hidden="true" className="flex-none text-ink-muted">
          <path d="M9 6l6 6-6 6" />
        </svg>
      </Link>
    </>
  );
}

/** The list always ends visibly; it never loads more (PRD §7). */
function endLine(explore: Explore, signedIn: boolean): string {
  if (!signedIn) return "That's all three. Sign in and suggestions follow from what you've read.";
  if (explore.suggestions.length === 0) {
    return "Nothing new to suggest from what you've explored. Try connecting two ideas, or browse the library.";
  }
  if (explore.exhausted) return "That's everything connected to what you've explored so far.";
  return "That's all three. Explore one, and the next ones grow from there.";
}

function SuggestionCard({ suggestion: s }: { suggestion: Explore["suggestions"][number] }) {
  const where = STARTING_POINT_NAMES[s.idea.starting_point];
  return (
    <article className="flex flex-col gap-2.5 rounded-[18px] border border-rule bg-surface p-[18px]">
      <p className="flex flex-wrap items-center gap-x-2 gap-y-1 text-[11px] font-semibold tracking-[0.06em] text-ink-muted uppercase">
        <span>{s.idea.type}</span>
        <span aria-hidden="true">·</span>
        <span>{where}</span>
        {s.bridge && (
          <span className="rounded-full bg-accent-wash px-2 py-0.5 tracking-normal text-accent-deep normal-case">
            Bridge into {where}
          </span>
        )}
      </p>
      <h2 className="font-serif text-[21px] leading-snug font-semibold">
        <Link href={`/idea/${s.idea.id}`}>{s.idea.label}</Link>
      </h2>
      <p className="text-[15px] leading-relaxed text-ink-soft">{s.idea.summary}</p>
      <div className="rounded-[12px] bg-paper px-3.5 py-3 text-[14px] leading-relaxed">
        <p className="font-semibold text-ink">Why this</p>
        {s.reason ? (
          <>
            <p className="text-ink-soft">
              <span className="font-medium text-ink">
                {s.reason.source} {s.reason.verb} {s.reason.target}.
              </span>{" "}
              {s.reason.explanation}
            </p>
            <p className="mt-1 text-[12px] text-ink-muted">{REVIEW_LABELS[s.reason.review]}</p>
          </>
        ) : (
          <p className="text-ink-soft">
            A way into {where}: it connects to {s.connections} other ideas in the library.
          </p>
        )}
      </div>
      <div className="flex flex-wrap items-center gap-x-5 gap-y-1">
        <Link
          href={`/learn/${s.idea.id}`}
          className="flex min-h-11 items-center rounded-full bg-accent px-5 text-[14px] font-medium text-surface no-underline hover:text-surface"
        >
          Start learning
        </Link>
        {s.idea.readable && s.first_part && (
          <Link href={`/read/${s.idea.id}/${s.first_part}`} className="flex min-h-11 items-center text-[14px] font-medium">
            Read it · about {s.first_part_minutes} min
          </Link>
        )}
      </div>
    </article>
  );
}
