import type { ReactNode } from "react";

type DoorCardProps = {
  title: string;
  prompt: string;
  hint: string;
  icon: ReactNode;
};

/** One of the three entry points on Today: Explore, Understand, Reflect. */
export function DoorCard({ title, prompt, hint, icon }: DoorCardProps) {
  return (
    <article className="flex items-start gap-3.5 rounded-[18px] border border-rule bg-surface p-[18px]">
      <span
        aria-hidden="true"
        className="flex size-11 flex-none items-center justify-center rounded-full bg-accent-wash text-accent"
      >
        {icon}
      </span>
      <div className="flex flex-col gap-1">
        <h2 className="font-serif text-[22px] font-semibold">{title}</h2>
        <p className="text-[15px] leading-snug text-ink-muted">{prompt}</p>
        <p className="text-[13px] font-medium text-accent">{hint}</p>
      </div>
    </article>
  );
}
