import Link from "next/link";
import { Suspense } from "react";

import { AccountStatus } from "@/components/account-status";
import { DoorCard } from "@/components/door-card";

const iconProps = {
  width: 24,
  height: 24,
  viewBox: "0 0 24 24",
  fill: "none",
  stroke: "currentColor",
  strokeWidth: 1.6,
} as const;

export default function TodayPage() {
  return (
    <main className="mx-auto flex w-full max-w-md flex-1 flex-col gap-3 px-6 pt-7 pb-6">
      <header className="mb-3 flex flex-col gap-1.5">
        <p className="text-[13px] font-medium tracking-[0.06em] text-ink-muted uppercase">Today</p>
        <h1 className="font-serif text-[30px] leading-tight font-semibold">
          What would you like to do?
        </h1>
      </header>

      <DoorCard
        title="Explore"
        prompt="I want to discover something interesting."
        hint="Three ideas picked for you"
        icon={
          <svg {...iconProps}>
            <circle cx="12" cy="12" r="9" />
            <path d="M15.5 8.5l-2 5-5 2 2-5z" />
          </svg>
        }
      />
      <DoorCard
        title="Understand"
        prompt="I want to understand something happening in the world."
        hint="Why are interest rates where they are?"
        icon={
          <svg {...iconProps}>
            <circle cx="11" cy="11" r="6.5" />
            <path d="M16 16l4.5 4.5" />
          </svg>
        }
      />
      <DoorCard
        title="Reflect"
        prompt="I want to slow down and think."
        hint="A short passage from Epictetus"
        icon={
          <svg {...iconProps}>
            <path d="M19 14.5A7.5 7.5 0 0 1 9.5 5a7.5 7.5 0 1 0 9.5 9.5z" />
          </svg>
        }
      />

      <Link
        href="/read/hobbes_leviathan/13"
        className="mt-2 flex items-center justify-between gap-3 border-t border-rule px-0.5 pt-4 text-ink no-underline hover:text-ink"
      >
        <span className="flex flex-col gap-0.5">
          <span className="text-xs font-medium tracking-[0.06em] text-ink-muted uppercase">
            Continue reading
          </span>
          <span className="font-serif text-[17px]">Hobbes, Leviathan, ch. 13</span>
          <span className="text-[13px] text-ink-muted">Politics &amp; Power</span>
        </span>
        <svg
          width="20"
          height="20"
          viewBox="0 0 24 24"
          fill="none"
          stroke="currentColor"
          strokeWidth="1.6"
          aria-hidden="true"
          className="text-ink-muted"
        >
          <path d="M9 6l6 6-6 6" />
        </svg>
      </Link>
      <div className="flex flex-wrap gap-x-6">
        <Link href="/read" className="flex min-h-11 items-center text-[14px] font-medium">
          Browse the library
        </Link>
        <Link href="/connect" className="flex min-h-11 items-center text-[14px] font-medium">
          Connect two ideas
        </Link>
      </div>

      <Suspense>
        <AccountStatus />
      </Suspense>

      <p className="mt-auto pt-6 text-center text-[13px] text-ink-muted">
        That&apos;s everything for today.
      </p>
    </main>
  );
}
