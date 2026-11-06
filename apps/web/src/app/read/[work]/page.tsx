import Link from "next/link";
import { notFound } from "next/navigation";
import { Suspense } from "react";

import { BackLink } from "@/components/back-link";
import { Chip } from "@/components/chip";
import { WorkCover } from "@/components/work-cover";
import type { StartingPointId } from "@/lib/starting-points";
import { getWork, rightsLabel } from "@/lib/api";

export default function WorkPage(props: PageProps<"/read/[work]">) {
  return (
    <main className="mx-auto flex w-full max-w-xl flex-1 flex-col gap-4 px-6 pt-5 pb-8">
      <BackLink href="/read">Library</BackLink>
      <Suspense fallback={<p className="text-ink-muted">Loading…</p>}>
        <WorkOverview params={props.params} />
      </Suspense>
    </main>
  );
}

async function WorkOverview({ params }: { params: PageProps<"/read/[work]">["params"] }) {
  const { work: workId } = await params;
  const work = await getWork(workId);
  if (!work) notFound();

  return (
    <>
      <header className="flex flex-col gap-3">
        <div className="flex items-end gap-4">
          <WorkCover work={{ ...work, starting_point: work.starting_point as StartingPointId }} size="lg" />
          <h1 className="font-serif text-[26px] leading-tight font-semibold">{work.title}</h1>
        </div>
        <div className="flex flex-wrap gap-2">
          <Chip>Primary source</Chip>
          {work.author && (
            <Chip>{[work.author, work.date_label].filter(Boolean).join(", ")}</Chip>
          )}
          {work.translator && <Chip>Trans. {work.translator}</Chip>}
          <Chip>{rightsLabel(work.rights)}</Chip>
        </div>
      </header>

      <details className="rounded-2xl border border-rule bg-surface px-4 py-3 text-[14px] leading-relaxed">
        <summary className="cursor-pointer font-medium">About this text</summary>
        <div className="mt-2 flex flex-col gap-2 text-ink-soft">
          {work.edition && <p>Edition: {work.edition}</p>}
          {work.citation_scheme && <p>Citations: {work.citation_scheme}</p>}
          {work.text_notes && <p>{work.text_notes}</p>}
          {work.source_url && (
            <p>
              Source: <a href={work.source_url}>{work.source_url}</a>
            </p>
          )}
        </div>
      </details>

      <nav aria-label="Contents">
        <ol className="flex flex-col border-t border-rule">
          {work.parts.map((part) => (
            <li key={part.key} className="border-b border-rule">
              <Link
                href={`/read/${work.id}/${part.key}`}
                className="flex min-h-11 items-center justify-between gap-3 py-2.5 text-ink no-underline hover:text-ink"
              >
                <span className="text-[15px]">{part.label ?? work.title}</span>
                <span className="flex-none text-xs text-ink-muted">
                  {part.passage_count} {part.passage_count === 1 ? "passage" : "passages"}
                </span>
              </Link>
            </li>
          ))}
        </ol>
      </nav>
    </>
  );
}
