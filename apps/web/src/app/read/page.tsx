import Link from "next/link";
import { connection } from "next/server";
import { Suspense } from "react";

import { CoverProgress, WorkCover } from "@/components/work-cover";
import { getReadingProgress, getWorks, type WorkSummary } from "@/lib/api";
import { STARTING_POINTS, type StartingPointId } from "@/lib/starting-points";
import { readerAccessToken } from "@/lib/supabase/token";

export const metadata = { title: "Library · Intentional Learning" };

export default function LibraryPage() {
  return (
    <main className="mx-auto flex w-full max-w-3xl flex-1 flex-col gap-6 pt-7 pb-8">
      <h1 className="px-6 font-serif text-[30px] leading-tight font-semibold">Library</h1>
      <Suspense fallback={<p className="px-6 text-ink-muted">Loading the library…</p>}>
        <Shelves />
      </Suspense>
    </main>
  );
}

/** The library as shelves (D-067): one per starting point, covers you can swipe along. */
async function Shelves() {
  await connection(); // the library comes from the API at request time, never at build
  const token = await readerAccessToken();
  const [works, progress] = await Promise.all([getWorks(), token ? getReadingProgress(token) : []]);
  if (works.length === 0) {
    return <p className="px-6 text-ink-muted">No texts are loaded yet.</p>;
  }
  const reached = new Map(progress.map((p) => [p.work_id, p]));
  const reading = progress
    .map((p) => works.find((w) => w.id === p.work_id))
    .filter((w): w is WorkSummary => Boolean(w));

  return (
    <>
      {reading.length > 0 && <Shelf title="Reading now" works={reading} reached={reached} />}
      {STARTING_POINTS.map((sp) => (
        <Shelf
          key={sp.id}
          title={sp.name}
          works={works.filter((w) => w.starting_point === sp.id)}
          reached={reached}
        />
      ))}
      <p className="px-6 text-center text-[14px] text-ink-muted">That&apos;s the whole library, for now.</p>
    </>
  );
}

function Shelf({
  title,
  works,
  reached,
}: {
  title: string;
  works: WorkSummary[];
  reached: Map<string, { part_index: number; parts_total: number }>;
}) {
  if (works.length === 0) return null;
  return (
    <section aria-label={title} className="flex flex-col gap-3">
      <h2 className="px-6 text-[13px] font-semibold tracking-[0.06em] text-ink-muted uppercase">{title}</h2>
      <ul className="flex snap-x scroll-px-6 gap-4 overflow-x-auto px-6 pb-3 [scrollbar-width:none]">
        {works.map((work) => {
          const at = reached.get(work.id);
          return (
            <li key={work.id} className="flex w-28 flex-none snap-start flex-col gap-2">
              <Link href={`/read/${work.id}`} className="flex flex-col gap-2 text-ink no-underline hover:text-ink">
                <WorkCover work={{ ...work, starting_point: work.starting_point as StartingPointId }} />
                {at && <CoverProgress index={at.part_index} total={at.parts_total} />}
                <span className="flex flex-col">
                  <span className="text-[13px] leading-snug font-medium">{work.title}</span>
                  <span className="text-[12px] text-ink-muted">{work.date_label}</span>
                </span>
              </Link>
            </li>
          );
        })}
      </ul>
    </section>
  );
}
