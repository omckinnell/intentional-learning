import { connection } from "next/server";
import { Suspense } from "react";

import { BackLink } from "@/components/back-link";
import { ThreadCard } from "@/components/thread-card";
import { getThreads } from "@/lib/api";

export const metadata = { title: "Threads · Intentional Learning" };

/** Every thread (D-056): bridges between starting points first, then threads within one. */
export default function ThreadsPage() {
  return (
    <main className="mx-auto flex w-full max-w-md flex-1 flex-col gap-4 px-6 pt-5 pb-10">
      <BackLink href="/explore">Explore</BackLink>
      <header className="flex flex-col gap-1">
        <h1 className="font-serif text-[28px] leading-tight font-semibold">Threads</h1>
        <p className="text-[15px] leading-relaxed text-ink-muted">
          Short routes of three to six stops, each step a reviewed connection. Bridges lead from
          one starting point into another.
        </p>
      </header>
      <Suspense fallback={<p className="text-ink-muted">Loading threads…</p>}>
        <Threads />
      </Suspense>
    </main>
  );
}

async function Threads() {
  await connection(); // threads come from the API at request time, never at build
  const threads = await getThreads();
  const bridges = threads.filter((t) => t.bridge);
  const within = threads.filter((t) => !t.bridge);
  return (
    <>
      <h2 className="mt-2 text-[13px] font-medium tracking-[0.06em] text-ink-muted uppercase">Bridges</h2>
      <ul className="flex flex-col gap-3">
        {bridges.map((t) => (
          <li key={t.id}>
            <ThreadCard thread={t} />
          </li>
        ))}
      </ul>
      {within.length > 0 && (
        <>
          <h2 className="mt-2 text-[13px] font-medium tracking-[0.06em] text-ink-muted uppercase">
            Within one starting point
          </h2>
          <ul className="flex flex-col gap-3">
            {within.map((t) => (
              <li key={t.id}>
                <ThreadCard thread={t} />
              </li>
            ))}
          </ul>
        </>
      )}
      <p className="mt-2 text-center text-[14px] text-ink-muted">That&apos;s every thread so far.</p>
    </>
  );
}
