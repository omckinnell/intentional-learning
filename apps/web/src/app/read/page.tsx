import Link from "next/link";
import { connection } from "next/server";
import { Suspense } from "react";

import { BackLink } from "@/components/back-link";
import { getWorks } from "@/lib/api";

export const metadata = { title: "Library · Intentional Learning" };

export default function LibraryPage() {
  return (
    <main className="mx-auto flex w-full max-w-md flex-1 flex-col gap-4 px-6 pt-5 pb-8">
      <BackLink href="/">Today</BackLink>
      <h1 className="font-serif text-[30px] leading-tight font-semibold">Library</h1>
      <Suspense fallback={<p className="text-ink-muted">Loading the library…</p>}>
        <WorkList />
      </Suspense>
    </main>
  );
}

async function WorkList() {
  await connection(); // the library comes from the API at request time, never at build
  const works = await getWorks();
  if (works.length === 0) {
    return <p className="text-ink-muted">No texts are loaded yet.</p>;
  }
  return (
    <ul className="flex flex-col border-t border-rule">
      {works.map((work) => (
        <li key={work.id} className="border-b border-rule">
          <Link
            href={`/read/${work.id}`}
            className="flex flex-col gap-0.5 py-3 text-ink no-underline hover:text-ink"
          >
            <span className="font-serif text-[18px] font-semibold">{work.title}</span>
            <span className="text-[13px] text-ink-muted">
              {[work.author, work.translator && `trans. ${work.translator}`, work.date_label]
                .filter(Boolean)
                .join(" · ")}
            </span>
          </Link>
        </li>
      ))}
    </ul>
  );
}
