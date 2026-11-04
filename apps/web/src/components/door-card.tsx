import Link from "next/link";
import type { ReactNode } from "react";

type DoorCardProps = {
  title: string;
  prompt: string;
  hint: string;
  icon: ReactNode;
  /** Where the door leads; doors not built yet have none and say so in their hint. */
  href?: string;
};

/** One of the three entry points on Today: Explore, Understand, Reflect. */
export function DoorCard({ title, prompt, hint, icon, href }: DoorCardProps) {
  const body = (
    <>
      <span
        aria-hidden="true"
        className="flex size-11 flex-none items-center justify-center rounded-full bg-accent-wash text-accent"
      >
        {icon}
      </span>
      <div className="flex flex-col gap-1">
        <h2 className="font-serif text-[22px] font-semibold text-ink">{title}</h2>
        <p className="text-[15px] leading-snug text-ink-muted">{prompt}</p>
        <p className={`text-[13px] font-medium ${href ? "text-accent" : "text-ink-muted"}`}>{hint}</p>
      </div>
    </>
  );
  const frame = "flex items-start gap-3.5 rounded-[18px] border border-rule bg-surface p-[18px]";
  return href ? (
    <Link href={href} className={`${frame} no-underline hover:border-accent`}>
      {body}
    </Link>
  ) : (
    <article className={frame}>{body}</article>
  );
}
