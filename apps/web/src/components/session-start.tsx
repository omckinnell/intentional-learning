"use client";

import { useRouter } from "next/navigation";
import { useState } from "react";

import { save } from "@/lib/session";

const LENGTHS: { minutes: number | null; name: string }[] = [
  { minutes: 5, name: "5 min" },
  { minutes: 15, name: "15 min" },
  { minutes: 30, name: "30 min" },
  { minutes: null, name: "No timer" },
];

/** Choose a length and focus mode, then go straight to the reading (D-057). */
export function SessionStart({ readHref, readLabel }: { readHref: string; readLabel: string }) {
  const router = useRouter();
  const [minutes, setMinutes] = useState<number | null>(15);
  const [focus, setFocus] = useState(true);

  const start = () => {
    save({ startedAt: new Date().toISOString(), minutes, focus });
    router.push(readHref);
  };

  return (
    <div className="flex flex-col gap-5">
      <fieldset className="flex flex-col gap-2">
        <legend className="mb-2 text-[15px] font-semibold">How long?</legend>
        <div className="grid grid-cols-4 gap-2">
          {LENGTHS.map((l) => (
            <label
              key={l.name}
              className={`flex min-h-11 cursor-pointer items-center justify-center rounded-full border px-2 text-center text-[14px] font-medium has-focus-visible:outline-2 has-focus-visible:outline-accent ${
                minutes === l.minutes ? "border-accent bg-accent-wash text-accent-deep" : "border-rule-strong text-ink"
              }`}
            >
              <input
                type="radio"
                name="length"
                checked={minutes === l.minutes}
                onChange={() => setMinutes(l.minutes)}
                className="sr-only"
              />
              {l.name}
            </label>
          ))}
        </div>
        <p className="text-[13px] text-ink-muted">
          When the time is up you&apos;ll get a gentle note, never an interruption.
        </p>
      </fieldset>
      <label className="flex min-h-11 cursor-pointer items-start gap-3 rounded-[14px] border border-rule bg-surface px-4 py-3">
        <input
          type="checkbox"
          checked={focus}
          onChange={() => setFocus((f) => !f)}
          className="mt-1 size-5 flex-none accent-accent"
        />
        <span className="flex flex-col gap-0.5">
          <span className="text-[15px] font-medium">Focus mode</span>
          <span className="text-[13px] leading-snug text-ink-muted">
            Hides the guide while you read. Keep this still works.
          </span>
        </span>
      </label>
      <button
        type="button"
        onClick={start}
        className="flex min-h-11 items-center justify-center rounded-full bg-accent px-6 text-[15px] font-medium text-surface"
      >
        Start with {readLabel}
      </button>
    </div>
  );
}
