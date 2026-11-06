import Link from "next/link";
import { Suspense } from "react";

import { BackLink } from "@/components/back-link";
import { DeleteAccount } from "@/components/delete-account";
import { readerAccessToken } from "@/lib/supabase/token";

export const metadata = { title: "Your data · Intentional Learning" };

/**
 * The plain-language data page (PRD §13, D-058): what we keep, what we don't, how it shapes
 * what you see, what goes to the AI provider, and how to take it with you or delete it.
 * Keep it true: when what's stored changes, this page changes in the same PR.
 */
export default function PrivacyPage(props: PageProps<"/privacy">) {
  return (
    <main className="mx-auto flex w-full max-w-xl flex-1 flex-col gap-6 px-6 pt-5 pb-12 text-[15px] leading-relaxed">
      <BackLink href="/">Today</BackLink>
      <Suspense>
        <Deleted searchParams={props.searchParams} />
      </Suspense>
      <header className="flex flex-col gap-1">
        <h1 className="font-serif text-[28px] leading-tight font-semibold">Your data</h1>
        <p className="text-ink-muted">What we keep, why, and how to take it with you or delete it.</p>
      </header>

      <Section title="What we keep">
        <ul className="flex flex-col gap-2.5">
          <Item name="Your sign-in email.">
            Held by Supabase, the service that sends your sign-in links. Our own database never
            stores it: it knows you only by a random id.
          </Item>
          <Item name="Where you start.">
            Your starting points, a level for each, and anywhere you asked not to be led.
          </Item>
          <Item name="What you've explored.">
            Which ideas you&apos;ve opened, and the chapter you last opened in each work.
          </Item>
          <Item name="Your commonplace book.">Everything you keep there, with your notes.</Item>
          <Item name="The days you read.">Just the dates, for your reading run. Never what or for how long.</Item>
          <Item name="What the guide costs.">
            For each request to the guide: when, which feature, how much text it used and what that
            cost us. Not what you asked.
          </Item>
        </ul>
      </Section>

      <Section title="What we don't keep">
        <ul className="flex list-disc flex-col gap-1.5 pl-5">
          <li>Your questions to the guide, or the words you highlight to explain. They&apos;re used to write the answer, then dropped.</li>
          <li>Reading sessions. They live on your device only.</li>
          <li>How long you spend here. Time in the app isn&apos;t something we try to increase.</li>
        </ul>
        <p>We don&apos;t show ads, and we never sell what you read.</p>
      </Section>

      <Section title="How it shapes what you see">
        <p>
          Explore&apos;s suggestions come from what you&apos;ve explored, your starting points and
          where you asked not to go, and every suggestion says why it&apos;s there. Reflect picks its
          passage from what you&apos;ve kept or read, and says which. Your level sets
          how the guide&apos;s summaries are pitched. You can change both under{" "}
          <Link href="/welcome">Starting points</Link>.
        </p>
      </Section>

      <Section title="What goes to the AI provider">
        <p>
          When you ask the guide a question, highlight words to explain, or ask how two ideas
          connect, we send your question or highlighted words, and the passages or connections
          they&apos;re about, to Anthropic, which makes the Claude models that write the
          guide&apos;s answers. Nothing that identifies you is sent with them. Anthropic&apos;s own
          handling is in its{" "}
          <a href="https://www.anthropic.com/legal/privacy" rel="noreferrer">
            privacy policy
          </a>
          .
        </p>
      </Section>

      <Section title="Take it with you, or delete it">
        <Suspense fallback={<p className="text-ink-muted">Checking your account…</p>}>
          <Controls />
        </Suspense>
      </Section>
    </main>
  );
}

function Section({ title, children }: { title: string; children: React.ReactNode }) {
  return (
    <section className="flex flex-col gap-2">
      <h2 className="font-serif text-[20px] font-semibold">{title}</h2>
      {children}
    </section>
  );
}

function Item({ name, children }: { name: string; children: React.ReactNode }) {
  return (
    <li>
      <span className="font-semibold">{name}</span> <span className="text-ink-soft">{children}</span>
    </li>
  );
}

async function Controls() {
  const token = await readerAccessToken();
  if (!token) {
    return (
      <p className="text-ink-soft">
        <Link href="/sign-in">Sign in</Link> to download or delete your data. Without an account,
        nothing you do here is linked to you.
      </p>
    );
  }
  return (
    <div className="flex flex-col gap-2">
      <a
        href="/privacy/export"
        className="flex min-h-11 items-center self-start rounded-full border border-rule-strong px-5 font-medium"
      >
        Download all my data
      </a>
      <p className="text-[13px] text-ink-muted">
        One file with everything above. Your commonplace book also{" "}
        <Link href="/commonplace">exports on its own</Link> as Markdown.
      </p>
      <div className="mt-2">
        <DeleteAccount />
      </div>
    </div>
  );
}

async function Deleted({ searchParams }: Pick<PageProps<"/privacy">, "searchParams">) {
  const { deleted } = await searchParams;
  if (deleted !== "all" && deleted !== "data") return null;
  return (
    <p role="status" className="rounded-[14px] bg-accent-wash p-4 text-accent-deep">
      Your account and everything in it are deleted
      {deleted === "all"
        ? ", including your sign-in email."
        : ". Your sign-in email is still held by our sign-in service and will be removed by hand."}
    </p>
  );
}
