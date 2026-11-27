import Link from "next/link";
import { notFound } from "next/navigation";
import { Suspense } from "react";

import { BackLink } from "@/components/back-link";
import { Card } from "@/components/connection-cards";
import { KeepButton } from "@/components/keep-button";
import { LocalMap } from "@/components/local-map";
import { MarkExplored } from "@/components/mark-explored";
import { PrimerSection } from "@/components/primer";
import { ThreadCard } from "@/components/thread-card";
import { getCommonplace, getExplored, getIdea, getThreads } from "@/lib/api";
import { readerAccessToken } from "@/lib/supabase/token";
import { typeLabel } from "@/lib/guide";

type Props = PageProps<"/idea/[id]">;

/**
 * An idea's page: what it is first, from its primer where one is written (D-069), then its local
 * map, one step out (D-005), and every way onward as a card (D-051). Connections only mean
 * something once the reader knows both ends.
 */
export default function IdeaPage(props: Props) {
  return (
    <main className="mx-auto flex w-full max-w-xl flex-1 flex-col gap-5 px-7 pt-5 pb-10">
      <BackLink href="/">Today</BackLink>
      <Suspense fallback={<p className="text-ink-muted">Opening the map…</p>}>
        <Idea params={props.params} />
      </Suspense>
    </main>
  );
}

async function Idea({ params }: Pick<Props, "params">) {
  const { id } = await params;
  const data = await getIdea(id);
  if (!data) notFound();
  const { idea, connections } = data;
  const token = await readerAccessToken();
  const [explored, book] = token
    ? await Promise.all([getExplored(token), getCommonplace(token)])
    : [new Set<string>(), null];
  const kept = Boolean(book?.some((e) => e.idea?.id === idea.id));
  // Every screen can lead into a thread (PRD §7): the ones that pass through this idea.
  const threads = (await getThreads()).filter((t) => t.stops.some((s) => s.id === idea.id));

  return (
    <>
      <MarkExplored nodeId={idea.id} how="seen" label={idea.label} />
      <header className="flex flex-col gap-1.5">
        <p className="text-[11px] font-semibold tracking-[0.06em] text-ink-muted uppercase">
          {typeLabel(idea.type)}
          {idea.date_label ? ` · ${idea.date_label}` : ""}
        </p>
        <h1 className="font-serif text-[26px] leading-tight font-semibold">{idea.label}</h1>
        <p className="text-[15px] leading-relaxed text-ink-soft">{idea.summary}</p>
        <div className="mt-1 flex flex-wrap items-center gap-x-5 gap-y-1">
          {idea.readable && (
            <Link
              href={`/read/${idea.id}`}
              className="flex min-h-11 items-center rounded-full bg-accent px-5 text-[15px] font-medium text-surface no-underline hover:text-surface"
            >
              Read it
            </Link>
          )}
          {idea.explainer_id && (
            <Link
              href={`/understand/${idea.explainer_id}`}
              className="flex min-h-11 items-center rounded-full bg-accent px-5 text-[15px] font-medium text-surface no-underline hover:text-surface"
            >
              Read the explainer
            </Link>
          )}
          {idea.primer && !idea.readable && (
            <Link
              href={`/learn/${idea.id}`}
              className="flex min-h-11 items-center rounded-full bg-accent px-5 text-[15px] font-medium text-surface no-underline hover:text-surface"
            >
              Learn it step by step
            </Link>
          )}
          <KeepButton entry={{ kind: "idea", node_id: idea.id }} what={idea.label} saved={kept} />
        </div>
      </header>

      {idea.primer && <PrimerSection primer={idea.primer} />}

      {connections.length > 0 ? (
        <>
          {idea.primer && (
            <h2 className="-mb-2 border-t border-rule pt-5 font-serif text-[19px] leading-snug font-semibold">
              How it connects
            </h2>
          )}
          <LocalMap ideaId={idea.id} ideaLabel={idea.label} connections={connections} explored={explored} />
          <p className="-mt-2 text-[12px] leading-relaxed text-ink-muted">
            {token
              ? "Solid: ideas you've explored. Dashed: ones you haven't yet."
              : "Sign in to see which of these you've explored."}{" "}
            Tap an idea to move the map there.
          </p>

          {threads.length > 0 && (
            <section className="flex flex-col gap-3">
              <h2 className="text-[11px] font-semibold tracking-[0.06em] text-ink-muted uppercase">
                {threads.length === 1 ? "A thread" : `${threads.length} threads`} through {idea.label}
              </h2>
              {threads.map((t) => (
                <ThreadCard key={t.id} thread={t} />
              ))}
            </section>
          )}

          <section className="flex flex-col gap-3">
            <h2 className="text-[11px] font-semibold tracking-[0.06em] text-ink-muted uppercase">
              {connections.length} {connections.length === 1 ? "way" : "ways"} onward
            </h2>
            {connections.map((card) => (
              <Card key={card.id} card={card} workId={idea.id} />
            ))}
            <p className="text-center text-[12px] text-ink-muted">
              That&apos;s every connection for {idea.label}, for now.{" "}
              <Link href={`/connect?start=${idea.id}`}>Connect it to something else</Link>
            </p>
          </section>
        </>
      ) : (
        <p className="text-[15px] text-ink-muted">No published connections for {idea.label} yet.</p>
      )}
    </>
  );
}
