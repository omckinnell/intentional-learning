import Link from "next/link";
import { Suspense } from "react";

import { BackLink } from "@/components/back-link";
import { DeleteButton, NoteForm } from "@/components/commonplace-controls";
import { getCommonplace, type CommonplaceEntry } from "@/lib/api";
import { readerAccessToken } from "@/lib/supabase/token";

export const metadata = { title: "Commonplace book · Intentional Learning" };

/** The commonplace book (D-007, D-055): everything the reader has kept, newest first. */
export default function CommonplacePage() {
  return (
    <main className="mx-auto flex w-full max-w-xl flex-1 flex-col gap-5 px-6 pt-5 pb-10">
      <BackLink href="/">Today</BackLink>
      <header className="flex flex-col gap-1">
        <h1 className="font-serif text-[28px] leading-tight font-semibold">Commonplace book</h1>
        <p className="text-[15px] leading-relaxed text-ink-muted">
          Passages, ideas and notes you&apos;ve kept. Private to you.
        </p>
      </header>
      <Suspense fallback={<p className="text-ink-muted">Opening your book…</p>}>
        <Book />
      </Suspense>
    </main>
  );
}

async function Book() {
  const token = await readerAccessToken();
  if (!token) {
    return (
      <p className="text-[15px] leading-relaxed text-ink-soft">
        <Link href="/sign-in">Sign in</Link> to keep passages, ideas and notes here.
      </p>
    );
  }
  const entries = await getCommonplace(token);
  if (!entries) return <p className="text-[15px] text-ink-soft">Your book couldn&apos;t be opened just now.</p>;

  return (
    <>
      <NoteForm />
      {entries.length === 0 ? (
        <p className="rounded-2xl border border-rule bg-surface p-5 text-[15px] leading-relaxed text-ink-soft">
          Nothing kept yet. Select words while reading and tap <strong>Keep this</strong>, or keep an
          idea or connection from its card.
        </p>
      ) : (
        <ol className="flex flex-col gap-3">
          {entries.map((e) => (
            <li key={e.id}>
              <EntryCard entry={e} />
            </li>
          ))}
        </ol>
      )}
      <footer className="mt-2 flex flex-wrap items-center justify-between gap-2 border-t border-rule pt-3">
        <a href="/commonplace/export" className="flex min-h-11 items-center text-[14px] font-medium">
          Export as Markdown
        </a>
        {entries.length > 0 && <DeleteButton label="Delete everything" />}
      </footer>
    </>
  );
}

const KIND_NAMES = { passage: "Passage", idea: "Idea", note: "Note", question: "Open question" } as const;

function EntryCard({ entry: e }: { entry: CommonplaceEntry }) {
  // An idea to carry (D-057) is an idea entry in the reader's words alone.
  const carried = e.kind === "idea" && !e.idea && !e.connection;
  const date = new Date(e.created_at).toLocaleDateString("en-GB", { day: "numeric", month: "short", year: "numeric" });
  return (
    <article className="flex flex-col gap-2.5 rounded-[18px] border border-rule bg-surface px-[18px] pt-4 pb-2">
      <p className="text-[11px] font-semibold tracking-[0.06em] text-ink-muted uppercase">
        {e.question ? KIND_NAMES.question : e.connection ? "Connection" : carried ? "Idea to carry" : KIND_NAMES[e.kind]} ·{" "}
        {date}
      </p>
      {e.question && <p className="font-serif text-[18px] leading-snug font-semibold">{e.question}</p>}
      {e.passage && (
        <blockquote className="border-l-2 border-accent pl-3 font-serif text-[16px] leading-[1.6]">
          {e.passage.highlight ?? e.passage.text}
          <footer className="mt-1 flex flex-wrap gap-x-2 font-sans text-[12px] text-ink-muted">
            <Link href={`/read/${e.passage.work_id}/${e.passage.part_key}#p-${e.passage.ref}`}>
              {e.passage.work_title}, {e.passage.ref}
            </Link>
            {e.passage.modern_spelling && <span className="text-debated">Modern spelling · not the original text</span>}
          </footer>
        </blockquote>
      )}
      {e.idea && (
        <p className="font-serif text-[18px] font-semibold">
          <Link href={`/idea/${e.idea.id}`}>{e.idea.label}</Link>
        </p>
      )}
      {e.connection && !e.question && (
        <p className="font-serif text-[16px] leading-snug">
          <Link href={`/idea/${e.connection.source.id}`}>{e.connection.source.label}</Link> {e.connection.verb}{" "}
          <Link href={`/idea/${e.connection.target.id}`}>{e.connection.target.label}</Link>
        </p>
      )}
      {e.body && (
        <div className="text-[15px] leading-relaxed">
          {(e.passage || e.idea || e.connection) && (
            <p className="text-[12px] font-medium text-ink-muted">{e.question ? "Your thoughts" : "Your note"}</p>
          )}
          <p className="whitespace-pre-line text-ink-soft">{e.body}</p>
        </div>
      )}
      <div className="flex justify-end">
        <DeleteButton entryId={e.id} label="Delete" />
      </div>
    </article>
  );
}
