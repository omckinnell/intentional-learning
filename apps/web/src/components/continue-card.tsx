import Link from "next/link";

import { getContinue, getOnboarding } from "@/lib/api";
import { FIRST_READS, STARTING_POINT_NAMES, type StartingPointId } from "@/lib/starting-points";
import { readerAccessToken } from "@/lib/supabase/token";

/** "Chapter XIII: OF THE NATURALL CONDITION…" reads as "Chapter XIII" on a card. */
function shortPart(label: string | null): string | null {
  return label ? label.split(":")[0].trim() : null;
}

/**
 * Today's one card besides the doors (PRD §8): the part the reader opened last, or, before
 * they've read anything, a short first read from the starting point they picked first.
 * Render inside <Suspense>: it reads cookies.
 */
export async function ContinueCard() {
  const token = await readerAccessToken();
  const last = token ? await getContinue(token) : null;
  if (last) {
    return (
      <CardLink
        kicker="Continue reading"
        href={`/read/${last.work_id}/${last.part_key}`}
        title={last.work_title}
        part={shortPart(last.part_label)}
        startingPoint={last.starting_point}
      />
    );
  }
  const onboarding = token ? await getOnboarding(token) : null;
  const startingPoint: StartingPointId = onboarding?.starting_points[0]?.starting_point ?? "politics";
  const first = FIRST_READS[startingPoint];
  return (
    <CardLink
      kicker="Start here"
      href={`/read/${first.work_id}/${first.part_key}`}
      title={first.work_title}
      part={first.part_label}
      startingPoint={startingPoint}
    />
  );
}

export function ContinueCardSkeleton() {
  return <div aria-hidden="true" className="mt-2 h-[88px] border-t border-rule" />;
}

function CardLink({
  kicker,
  href,
  title,
  part,
  startingPoint,
}: {
  kicker: string;
  href: string;
  title: string;
  part: string | null;
  startingPoint: StartingPointId;
}) {
  return (
    <Link
      href={href}
      className="mt-2 flex items-center justify-between gap-3 border-t border-rule px-0.5 pt-4 text-ink no-underline hover:text-ink"
    >
      <span className="flex flex-col gap-0.5">
        <span className="text-xs font-medium tracking-[0.06em] text-ink-muted uppercase">{kicker}</span>
        <span className="font-serif text-[17px]">
          {title}
          {part ? `, ${part}` : ""}
        </span>
        <span className="text-[13px] text-ink-muted">{STARTING_POINT_NAMES[startingPoint]}</span>
      </span>
      <svg
        width="20"
        height="20"
        viewBox="0 0 24 24"
        fill="none"
        stroke="currentColor"
        strokeWidth="1.6"
        aria-hidden="true"
        className="flex-none text-ink-muted"
      >
        <path d="M9 6l6 6-6 6" />
      </svg>
    </Link>
  );
}
