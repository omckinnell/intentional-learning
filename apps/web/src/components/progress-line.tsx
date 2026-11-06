import Link from "next/link";

import { getProgress } from "@/lib/api";
import { readerAccessToken } from "@/lib/supabase/token";

/** One quiet line on Today (D-066): how much of the map you've lit, and your reading run. */
export async function ProgressLine() {
  const token = await readerAccessToken();
  const progress = token ? await getProgress(token) : null;
  if (!progress) return null;
  const run = progress.streak.current;
  return (
    <Link
      href="/progress"
      className="flex min-h-11 items-center justify-between gap-3 rounded-[14px] bg-accent-wash px-4 py-2.5 text-[14px] text-accent-deep no-underline hover:text-accent-deep"
    >
      <span>
        <span className="font-semibold">Your map:</span> {progress.explored} of {progress.total} ideas
        {run > 0 ? ` · ${run}-day run` : ""}
      </span>
      <span aria-hidden="true">→</span>
    </Link>
  );
}
