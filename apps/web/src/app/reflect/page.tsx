import Link from "next/link";
import { Suspense } from "react";

import { BackLink } from "@/components/back-link";
import { ReflectResponse } from "@/components/reflect-response";
import { getReflection, type Reflection } from "@/lib/api";
import { readerAccessToken } from "@/lib/supabase/token";

export const metadata = { title: "Reflect · Intentional Learning" };

const WHY: Record<Reflection["why"], string> = {
  carried: "An idea you chose to carry, a few days on.",
  kept: "From something you kept.",
  read: "From something you've read.",
  today: "Today's passage.",
};

/** Marks where an excerpt was cut from its sentence, so it never reads as the whole thought. */
function asCut(excerpt: string): string {
  const start = /^[a-z]/.test(excerpt) ? "…" : "";
  const end = /[.?!"”]$/.test(excerpt) ? "" : "…";
  return `${start}${excerpt}${end}`;
}

/**
 * Reflect (D-059): one passage and one question, on the quieter dusk ground (DESIGN.md).
 * Nothing is required: write, keep, sit with it, or leave.
 */
export default function ReflectPage() {
  return (
    <div className="flex flex-1 flex-col bg-dusk">
      <main className="mx-auto flex w-full max-w-md flex-1 flex-col gap-6 px-6 pt-5 pb-12">
        <BackLink href="/">Today</BackLink>
        <Suspense fallback={<p className="text-ink-muted">A moment…</p>}>
          <Today />
        </Suspense>
      </main>
    </div>
  );
}

async function Today() {
  const token = await readerAccessToken();
  const r = await getReflection(token);
  if (!r) return <p className="text-ink-muted">Nothing to reflect on yet.</p>;

  if (r.kind === "carried" && r.carried) {
    const when = r.carried_at
      ? new Date(r.carried_at).toLocaleDateString("en-GB", { day: "numeric", month: "long" })
      : null;
    return (
      <>
        <p className="text-[13px] text-ink-muted">{WHY.carried}</p>
        <blockquote className="flex flex-col gap-2 text-[20px] leading-relaxed">
          {r.carried}
          <footer className="text-[13px] text-ink-muted">You wrote this{when ? ` on ${when}` : ""}.</footer>
        </blockquote>
        <ul className="flex flex-col gap-1 font-serif text-[20px] leading-snug">
          {r.questions.map((q) => (
            <li key={q}>{q}</li>
          ))}
        </ul>
        <ReflectResponse entry={{ kind: "note", body: "" }} prefix={`Thinking again about “${r.carried}”\n\n`} />
      </>
    );
  }

  const p = r.passage!;
  return (
    <>
      <p className="text-[13px] text-ink-muted">{WHY[r.why]}</p>
      <figure className="flex flex-col gap-2">
        <blockquote className="font-serif text-[21px] leading-[1.6]">{asCut(p.excerpt)}</blockquote>
        <figcaption className="text-[13px] text-ink-muted">
          <Link href={`/read/${p.work_id}/${p.part_key}#p-${p.ref}`}>
            {p.work_title}, {p.ref}
          </Link>
        </figcaption>
      </figure>
      <div className="flex flex-col gap-1.5 border-t border-rule-strong pt-5">
        <p className="font-serif text-[22px] leading-snug font-semibold">{r.question}</p>
        {r.connection && (
          <p className="text-[13px] leading-relaxed text-ink-muted">
            An open question from the connection{" "}
            <Link href={`/idea/${r.connection.source_id}`}>{r.connection.source}</Link> {r.connection.verb}{" "}
            <Link href={`/idea/${r.connection.target_id}`}>{r.connection.target}</Link>. There&apos;s no
            single right answer.
          </p>
        )}
      </div>
      <ReflectResponse
        entry={{
          kind: "question",
          edge_id: r.connection!.id,
          work_id: p.work_id,
          ref: p.ref,
          highlight: p.excerpt,
        }}
      />
    </>
  );
}
