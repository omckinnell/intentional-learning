import Link from "next/link";
import { connection } from "next/server";
import { Suspense } from "react";

import { LocalMap } from "@/components/local-map";
import { WholeMap } from "@/components/whole-map";
import { getGraph, getIdea, getMyMap, type MapIdea } from "@/lib/api";
import { STARTING_POINTS } from "@/lib/starting-points";
import { readerAccessToken } from "@/lib/supabase/token";

export const metadata = { title: "Map · Intentional Learning" };

/** Where the map opens before the reader has explored anything: the wireframe's Leviathan. */
const DEFAULT_CENTRE = "hobbes_leviathan";

/**
 * The Map tab (D-062): the local map, one step out (D-005), centred on the idea the reader
 * explored last, with everything they've explored and the frontier around it.
 */
export default function MapPage(props: PageProps<"/map">) {
  return (
    <main className="mx-auto flex w-full max-w-xl flex-1 flex-col gap-5 px-6 pt-7 pb-10 lg:max-w-3xl">
      <header className="flex flex-col gap-1">
        <div className="flex items-baseline justify-between gap-3">
          <h1 className="font-serif text-[28px] leading-tight font-semibold">Your map</h1>
          <Link href="/progress" className="flex min-h-11 items-center text-[14px] font-medium">
            Your progress
          </Link>
        </div>
      </header>
      <Suspense fallback={<p className="text-ink-muted">Drawing your map…</p>}>
        <MapView searchParams={props.searchParams} />
      </Suspense>
    </main>
  );
}

/** "Around you" (the local map, D-005) or the whole network (D-063). */
function ViewSwitch({ whole }: { whole: boolean }) {
  const tab = (on: boolean) =>
    `flex min-h-11 flex-1 items-center justify-center rounded-full text-[14px] font-medium no-underline ${
      on ? "bg-surface text-accent-deep shadow-[0_1px_3px_rgba(30,34,38,0.12)]" : "text-ink-muted hover:text-ink"
    }`;
  return (
    <nav aria-label="Map view" className="flex gap-1 rounded-full bg-neutral-wash p-1">
      <Link href="/map" aria-current={whole ? undefined : "page"} className={tab(!whole)}>
        Around you
      </Link>
      <Link href="/map?view=whole" aria-current={whole ? "page" : undefined} className={tab(whole)}>
        Whole map
      </Link>
    </nav>
  );
}

async function MapView({ searchParams }: Pick<PageProps<"/map">, "searchParams">) {
  await connection(); // the map comes from the API at request time, never at build
  const whole = (await searchParams).view === "whole";
  const token = await readerAccessToken();
  const mine = token ? await getMyMap(token) : null;
  if (whole) return <Whole explored={mine?.explored.map((i) => i.id) ?? []} />;
  const centre = mine?.centre ?? DEFAULT_CENTRE;
  const data = await getIdea(centre);
  if (!data) return <p className="text-ink-muted">The map couldn&apos;t be drawn just now.</p>;
  const explored = new Set(mine?.explored.map((i) => i.id) ?? []);

  return (
    <>
      <ViewSwitch whole={false} />
      <p className="text-[15px] leading-relaxed text-ink-soft">
        One idea and its neighbours. Solid: explored. Dashed: not yet.{" "}
        {mine && mine.explored.length > 0
          ? `You've explored ${mine.explored.length} ${mine.explored.length === 1 ? "idea" : "ideas"}, and ${mine.frontier.length} more are one step away. Centred on the last one you opened.`
          : token
            ? "Open an idea or read a chapter and it appears here. For now, the map starts at Leviathan."
            : "Sign in and the map fills in as you explore. For now, it starts at Leviathan."}
      </p>
      <LocalMap ideaId={data.idea.id} ideaLabel={data.idea.label} connections={data.connections} explored={explored} />
      <Link
        href={`/idea/${data.idea.id}`}
        className="-mt-2 flex min-h-11 items-center self-start text-[15px] font-medium"
      >
        Open {data.idea.label} and its ways onward
      </Link>
      {mine && mine.explored.length > 0 && (
        <>
          <IdeaList title="Explored" ideas={mine.explored} explored />
          {mine.frontier.length > 0 && <IdeaList title="One step away" ideas={mine.frontier} explored={false} />}
        </>
      )}
    </>
  );
}

function IdeaList({ title, ideas, explored }: { title: string; ideas: MapIdea[]; explored: boolean }) {
  return (
    <section className="flex flex-col gap-2">
      <h2 className="text-[11px] font-semibold tracking-[0.06em] text-ink-muted uppercase">
        {title} · {ideas.length}
      </h2>
      <ul className="flex flex-wrap gap-2">
        {ideas.map((idea) => (
          <li key={idea.id}>
            <Link
              href={`/idea/${idea.id}`}
              className={`flex min-h-11 items-center rounded-2xl px-4 py-2 text-[14px] leading-snug font-medium no-underline ${
                explored
                  ? "border border-accent bg-accent-wash text-accent-deep"
                  : "border border-dashed border-ink-muted bg-surface text-ink"
              }`}
            >
              {idea.label}
            </Link>
          </li>
        ))}
      </ul>
    </section>
  );
}

async function Whole({ explored }: { explored: string[] }) {
  const graph = await getGraph();
  if (!graph) return <p className="text-ink-muted">The map couldn&apos;t be drawn just now.</p>;
  return (
    <>
      <ViewSwitch whole />
      <WholeMap graph={graph} explored={explored} />
      <details className="text-[14px]">
        <summary className="flex min-h-11 cursor-pointer items-center font-medium text-accent">
          List every idea, by starting point
        </summary>
        <div className="flex flex-col gap-4 pt-2">
          {STARTING_POINTS.map((sp) => {
            const ideas = graph.nodes
              .filter((n) => n.starting_point === sp.id)
              .sort((a, b) => a.label.localeCompare(b.label));
            return (
              <section key={sp.id} className="flex flex-col gap-1">
                <h2 className="text-[11px] font-semibold tracking-[0.06em] text-ink-muted uppercase">
                  {sp.name} · {ideas.length}
                </h2>
                <ul className="flex flex-col">
                  {ideas.map((n) => (
                    <li key={n.id}>
                      <Link href={`/idea/${n.id}`} className="flex min-h-11 items-center">
                        {n.label}
                        <span className="ml-2 text-[12px] text-ink-muted">
                          {n.degree} {n.degree === 1 ? "connection" : "connections"}
                        </span>
                      </Link>
                    </li>
                  ))}
                </ul>
              </section>
            );
          })}
        </div>
      </details>
    </>
  );
}
