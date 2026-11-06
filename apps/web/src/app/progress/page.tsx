import Link from "next/link";
import { Suspense } from "react";

import { getProgress, type Progress } from "@/lib/api";
import { STARTING_POINT_NAMES } from "@/lib/starting-points";
import { readerAccessToken } from "@/lib/supabase/token";

export const metadata = { title: "Your progress · Intentional Learning" };

/**
 * Your progress (D-066): the map you've lit, a streak, and milestones. Yours alone: nothing here
 * is ranked against anyone, and nothing scolds you for a day off.
 */
export default function ProgressPage() {
  return (
    <main className="mx-auto flex w-full max-w-xl flex-1 flex-col gap-6 px-6 pt-7 pb-10">
      <header className="flex flex-col gap-1">
        <Link href="/map" className="flex min-h-11 items-center self-start text-[14px] font-medium">
          ← Your map
        </Link>
        <h1 className="font-serif text-[28px] leading-tight font-semibold">Your progress</h1>
        <p className="text-[15px] leading-relaxed text-ink-muted">Only you see this.</p>
      </header>
      <Suspense fallback={<p className="text-ink-muted">Counting…</p>}>
        <Body />
      </Suspense>
    </main>
  );
}

async function Body() {
  const token = await readerAccessToken();
  if (!token) {
    return (
      <p className="text-[15px] leading-relaxed text-ink-soft">
        <Link href="/sign-in">Sign in</Link> and every idea you open lights up your map, with
        milestones along the way.
      </p>
    );
  }
  const progress = await getProgress(token);
  if (!progress) return <p className="text-ink-muted">Your progress couldn&apos;t be loaded just now.</p>;
  const earned = progress.milestones.filter((m) => m.earned);
  const ahead = progress.milestones.filter((m) => !m.earned);

  return (
    <>
      <MapCard progress={progress} />
      <StreakCard streak={progress.streak} />
      <section className="flex flex-col gap-3">
        <h2 className="font-serif text-[20px] font-semibold">
          Milestones <span className="text-[15px] font-normal text-ink-muted">· {earned.length} of {progress.milestones.length}</span>
        </h2>
        <ul className="grid grid-cols-2 gap-2.5">
          {[...earned, ...ahead].map((m) => (
            <li
              key={m.id}
              className={`flex flex-col gap-1 rounded-[16px] border p-3.5 ${
                m.earned ? "border-accent bg-accent-wash" : "border-dashed border-rule-strong bg-surface"
              }`}
            >
              <span aria-hidden="true" className={`text-[20px] ${m.earned ? "text-accent" : "text-rule-strong"}`}>
                {m.earned ? "✦" : "✧"}
              </span>
              <span className="font-serif text-[16px] leading-snug font-semibold">{m.title}</span>
              <span className="text-[12px] leading-snug text-ink-muted">
                {m.earned ? "Earned" : m.how}
              </span>
              {!m.earned && m.target > 1 && (
                <span className="mt-1 h-[3px] overflow-hidden rounded-full bg-rule">
                  <span className="block h-full rounded-full bg-accent" style={{ width: `${(m.done / m.target) * 100}%` }} />
                </span>
              )}
            </li>
          ))}
        </ul>
      </section>
    </>
  );
}

function MapCard({ progress }: { progress: Progress }) {
  const share = progress.total ? progress.explored / progress.total : 0;
  const r = 34;
  const circumference = 2 * Math.PI * r;
  return (
    <section className="flex flex-col gap-4 rounded-[18px] border border-rule bg-surface p-[18px]">
      <div className="flex items-center gap-4">
        <svg width="84" height="84" viewBox="0 0 84 84" aria-hidden="true" className="flex-none -rotate-90">
          <circle cx="42" cy="42" r={r} fill="none" stroke="var(--color-rule)" strokeWidth="7" />
          <circle
            cx="42"
            cy="42"
            r={r}
            fill="none"
            stroke="var(--color-accent)"
            strokeWidth="7"
            strokeLinecap="round"
            strokeDasharray={`${share * circumference} ${circumference}`}
          />
        </svg>
        <div className="flex flex-col">
          <span className="font-serif text-[30px] leading-none font-semibold">
            {progress.explored}
            <span className="text-[17px] font-normal text-ink-muted"> of {progress.total}</span>
          </span>
          <span className="mt-1 text-[14px] text-ink-soft">ideas lit on your map</span>
          <Link href="/map?view=whole" className="mt-1 text-[13px] font-medium">
            See the whole map
          </Link>
        </div>
      </div>
      <ul className="flex flex-col gap-2">
        {progress.regions.map((region) => (
          <li key={region.starting_point} className="flex flex-col gap-1">
            <span className="flex justify-between text-[13px]">
              <span>{STARTING_POINT_NAMES[region.starting_point]}</span>
              <span className="text-ink-muted">
                {region.explored} / {region.total}
              </span>
            </span>
            <span className="h-[5px] overflow-hidden rounded-full bg-rule">
              <span
                className="block h-full rounded-full bg-accent"
                style={{ width: `${region.total ? (region.explored / region.total) * 100 : 0}%` }}
              />
            </span>
          </li>
        ))}
      </ul>
    </section>
  );
}

function StreakCard({ streak }: { streak: Progress["streak"] }) {
  return (
    <section className="flex items-center gap-4 rounded-[18px] border border-rule bg-surface p-[18px]">
      <span aria-hidden="true" className="flex size-14 flex-none items-center justify-center rounded-full bg-accent-wash font-serif text-[24px] font-semibold text-accent-deep">
        {streak.current}
      </span>
      <div className="flex flex-col gap-0.5">
        <span className="font-serif text-[18px] font-semibold">
          {streak.current === 0 ? "Start a new run today" : `${streak.current}-day reading run`}
        </span>
        <span className="text-[13px] text-ink-muted">
          {streak.today ? "You've read today." : streak.current > 0 ? "Read something today to keep it going." : "Open any step or idea."}
          {streak.best > 1 ? ` Best: ${streak.best} days.` : ""}
        </span>
      </div>
    </section>
  );
}
