import Link from "next/link";
import { connection } from "next/server";
import { Suspense } from "react";

import { LocalMap } from "@/components/local-map";
import { getIdea, getMyMap, type MapIdea } from "@/lib/api";
import { readerAccessToken } from "@/lib/supabase/token";

export const metadata = { title: "Map · Intentional Learning" };

/** Where the map opens before the reader has explored anything: the wireframe's Leviathan. */
const DEFAULT_CENTRE = "hobbes_leviathan";

/**
 * The Map tab (D-062): the local map, one step out (D-005), centred on the idea the reader
 * explored last, with everything they've explored and the frontier around it.
 */
export default function MapPage() {
  return (
    <main className="mx-auto flex w-full max-w-xl flex-1 flex-col gap-5 px-6 pt-7 pb-10">
      <header className="flex flex-col gap-1">
        <h1 className="font-serif text-[28px] leading-tight font-semibold">Your map</h1>
        <p className="text-[15px] leading-relaxed text-ink-muted">
          One idea and its neighbours. Solid: explored. Dashed: not yet.
        </p>
      </header>
      <Suspense fallback={<p className="text-ink-muted">Drawing your map…</p>}>
        <MapView />
      </Suspense>
    </main>
  );
}

async function MapView() {
  await connection(); // the map comes from the API at request time, never at build
  const token = await readerAccessToken();
  const mine = token ? await getMyMap(token) : null;
  const centre = mine?.centre ?? DEFAULT_CENTRE;
  const data = await getIdea(centre);
  if (!data) return <p className="text-ink-muted">The map couldn&apos;t be drawn just now.</p>;
  const explored = new Set(mine?.explored.map((i) => i.id) ?? []);

  return (
    <>
      <p className="text-[15px] leading-relaxed text-ink-soft">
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
