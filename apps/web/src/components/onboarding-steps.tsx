"use client";

import { useState, useTransition } from "react";

import { LEVELS, type Level } from "@/lib/guide";
import { saveOnboarding } from "@/lib/onboarding-actions";
import {
  LEVEL_HINTS,
  STARTING_POINTS,
  type OnboardingState,
  type StartingPointId,
} from "@/lib/starting-points";

const primary =
  "flex min-h-11 items-center justify-center rounded-full bg-accent px-6 text-[15px] font-medium text-surface disabled:opacity-50";
const quiet = "flex min-h-11 items-center px-1 text-[15px] font-medium text-accent";

/**
 * Onboarding's three screens (PRD §8, D-052): where to start, at what level, and anything to
 * steer clear of. Only the first needs an answer; the other two have sensible defaults.
 */
export function OnboardingSteps({ initial }: { initial: OnboardingState }) {
  const [step, setStepState] = useState<1 | 2 | 3>(1);
  const setStep = (next: 1 | 2 | 3) => {
    setStepState(next);
    window.scrollTo(0, 0);
  };
  const [chosen, setChosen] = useState<StartingPointId[]>(
    initial.starting_points.map((c) => c.starting_point),
  );
  const [levels, setLevels] = useState<Partial<Record<StartingPointId, Level>>>(
    Object.fromEntries(initial.starting_points.map((c) => [c.starting_point, c.level])),
  );
  const [avoid, setAvoid] = useState<StartingPointId[]>(initial.avoid);
  const [error, setError] = useState<string | null>(null);
  const [saving, startSaving] = useTransition();

  const ordered = STARTING_POINTS.filter((p) => chosen.includes(p.id));
  const others = STARTING_POINTS.filter((p) => !chosen.includes(p.id));

  const toggle = (id: StartingPointId) =>
    setChosen((c) => (c.includes(id) ? c.filter((x) => x !== id) : [...c, id]));

  const save = () =>
    startSaving(async () => {
      setError(
        await saveOnboarding({
          starting_points: ordered.map((p) => ({
            starting_point: p.id,
            level: levels[p.id] ?? "beginner",
          })),
          avoid: avoid.filter((id) => !chosen.includes(id)),
        }),
      );
    });

  // With all five chosen there's nothing left to avoid, so step 3 is skipped.
  const lastStep = others.length === 0 ? 2 : 3;

  return (
    <div className="flex flex-col gap-5">
      <p className="text-[13px] font-medium tracking-[0.06em] text-ink-muted uppercase">
        Step {step} of {lastStep}
      </p>

      {step === 1 && (
        <section className="flex flex-col gap-3" aria-labelledby="step-1">
          <h1 id="step-1" className="font-serif text-[28px] leading-tight font-semibold">
            Where would you like to start?
          </h1>
          <p className="text-[15px] leading-relaxed text-ink-soft">
            Pick one or more. They&apos;re doors into one library, so you can wander between them.
          </p>
          <ul className="flex flex-col gap-2.5">
            {STARTING_POINTS.map((p) => {
              const on = chosen.includes(p.id);
              return (
                <li key={p.id}>
                  <label
                    className={`flex min-h-11 cursor-pointer items-start gap-3 rounded-[18px] border p-4 ${
                      on ? "border-accent bg-accent-wash" : "border-rule bg-surface"
                    }`}
                  >
                    <input
                      type="checkbox"
                      checked={on}
                      onChange={() => toggle(p.id)}
                      className="mt-1 size-5 flex-none accent-accent"
                    />
                    <span className="flex flex-col gap-0.5">
                      <span className="font-serif text-[19px] font-semibold">{p.name}</span>
                      <span className="text-[14px] leading-snug text-ink-muted">{p.blurb}</span>
                    </span>
                  </label>
                </li>
              );
            })}
          </ul>
          <button
            type="button"
            onClick={() => setChosen(STARTING_POINTS.map((p) => p.id))}
            className={`${quiet} self-start`}
          >
            Not sure? Start with a mix
          </button>
          <button
            type="button"
            disabled={chosen.length === 0}
            onClick={() => setStep(2)}
            className={primary}
          >
            Next
          </button>
        </section>
      )}

      {step === 2 && (
        <section className="flex flex-col gap-4" aria-labelledby="step-2">
          <h1 id="step-2" className="font-serif text-[28px] leading-tight font-semibold">
            How much have you read?
          </h1>
          <p className="text-[15px] leading-relaxed text-ink-soft">
            This sets how the guide&apos;s summaries are pitched. You can change it on any page.
          </p>
          {ordered.map((p) => {
            const current = levels[p.id] ?? "beginner";
            return (
              <fieldset key={p.id} className="flex flex-col gap-2">
                <legend className="mb-2 font-serif text-[18px] font-semibold">{p.name}</legend>
                <div className="grid grid-cols-3 gap-2">
                  {LEVELS.map((l) => (
                    <label
                      key={l}
                      className={`flex min-h-11 cursor-pointer items-center justify-center rounded-full border px-2 text-center text-[14px] font-medium has-focus-visible:outline-2 has-focus-visible:outline-accent ${
                        current === l
                          ? "border-accent bg-accent-wash text-accent-deep"
                          : "border-rule-strong text-ink"
                      }`}
                    >
                      <input
                        type="radio"
                        name={`level-${p.id}`}
                        checked={current === l}
                        onChange={() => setLevels((ls) => ({ ...ls, [p.id]: l }))}
                        className="sr-only"
                      />
                      {LEVEL_HINTS[l].name}
                    </label>
                  ))}
                </div>
                <p className="text-[13px] text-ink-muted">{LEVEL_HINTS[current].hint}</p>
              </fieldset>
            );
          })}
          <div className="flex items-center justify-between gap-3">
            <button type="button" onClick={() => setStep(1)} className={quiet}>
              Back
            </button>
            {lastStep === 2 ? (
              <button type="button" disabled={saving} onClick={save} className={primary}>
                {saving ? "Saving…" : "Done"}
              </button>
            ) : (
              <button type="button" onClick={() => setStep(3)} className={primary}>
                Next
              </button>
            )}
          </div>
        </section>
      )}

      {step === 3 && (
        <section className="flex flex-col gap-3" aria-labelledby="step-3">
          <h1 id="step-3" className="font-serif text-[28px] leading-tight font-semibold">
            Anywhere you&apos;d rather not go?
          </h1>
          <p className="text-[15px] leading-relaxed text-ink-soft">
            Suggestions will sometimes lead from what you picked into these. That&apos;s often
            where the surprises are. Tick any you&apos;d rather never be led into. You can still
            read anything in the library.
          </p>
          <ul className="flex flex-col gap-2.5">
            {others.map((p) => (
              <li key={p.id}>
                <label className="flex min-h-11 cursor-pointer items-center gap-3 rounded-[14px] border border-rule bg-surface px-4 py-3">
                  <input
                    type="checkbox"
                    checked={avoid.includes(p.id)}
                    onChange={() =>
                      setAvoid((a) => (a.includes(p.id) ? a.filter((x) => x !== p.id) : [...a, p.id]))
                    }
                    className="size-5 flex-none accent-accent"
                  />
                  <span className="text-[16px]">{p.name}</span>
                </label>
              </li>
            ))}
          </ul>
          <div className="flex items-center justify-between gap-3">
            <button type="button" onClick={() => setStep(2)} className={quiet}>
              Back
            </button>
            <button type="button" disabled={saving} onClick={save} className={primary}>
              {saving ? "Saving…" : "Done"}
            </button>
          </div>
        </section>
      )}

      {error && (
        <p role="alert" className="text-[14px] text-debated">
          {error}
        </p>
      )}
    </div>
  );
}
