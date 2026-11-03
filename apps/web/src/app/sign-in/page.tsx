import { Suspense } from "react";

import { BackLink } from "@/components/back-link";
import { signInConfigured } from "@/lib/supabase/config";

import { sendSignInLink } from "./actions";

export const metadata = { title: "Sign in · Intentional Learning" };

const ERRORS: Record<string, string> = {
  email: "That doesn't look like an email address.",
  send: "We couldn't send the link just now. Please try again in a few minutes.",
  limit:
    "Too many sign-in emails have been sent recently. Please wait up to an hour, then try again.",
  link: "That sign-in link has expired or was already used. Request a new one.",
};

export default function SignInPage(props: PageProps<"/sign-in">) {
  return (
    <main className="mx-auto flex w-full max-w-md flex-1 flex-col gap-5 px-7 pt-5 pb-10">
      <BackLink href="/">Today</BackLink>
      <header className="flex flex-col gap-2">
        <h1 className="font-serif text-[28px] leading-tight font-semibold">Sign in</h1>
        <p className="text-[15px] leading-relaxed text-ink-muted">
          Reading is open to everyone. Sign in to keep passages, ideas and questions in your
          commonplace book.
        </p>
      </header>
      {signInConfigured ? (
        <Suspense>
          <SignInForm searchParams={props.searchParams} />
        </Suspense>
      ) : (
        <p className="rounded-2xl border border-rule bg-surface p-4 text-[14px] text-ink-soft">
          Sign-in isn&apos;t set up on this copy of the app yet.
        </p>
      )}
    </main>
  );
}

async function SignInForm({
  searchParams,
}: {
  searchParams: PageProps<"/sign-in">["searchParams"];
}) {
  const params = await searchParams;
  if (params.sent) {
    return (
      <div role="status" className="flex flex-col gap-2 rounded-2xl bg-accent-wash p-4 text-accent-deep">
        <p className="font-medium">Check your email.</p>
        <p className="text-[14px] leading-relaxed">
          We sent you a link. Open it on this device to finish signing in. You can close this page.
        </p>
      </div>
    );
  }
  const error = typeof params.error === "string" ? ERRORS[params.error] : undefined;
  return (
    <form action={sendSignInLink} className="flex flex-col gap-3">
      <label htmlFor="email" className="text-[14px] font-medium">
        Email
      </label>
      <input
        id="email"
        name="email"
        type="email"
        autoComplete="email"
        required
        className="min-h-12 rounded-xl border border-rule-strong bg-surface px-3.5 text-[16px]"
      />
      {error && (
        <p role="alert" className="text-[14px] text-debated">
          {error}
        </p>
      )}
      <button
        type="submit"
        className="min-h-12 rounded-full bg-accent px-5 text-[15px] font-medium text-surface"
      >
        Email me a sign-in link
      </button>
      <p className="text-[13px] leading-relaxed text-ink-muted">
        No password. Your email is held by our sign-in provider, Supabase, and never stored in our
        own database.
      </p>
    </form>
  );
}
