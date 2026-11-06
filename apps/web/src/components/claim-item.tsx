import { ClaimLabelChip } from "@/components/claim-label";
import type { Claim } from "@/lib/guide";

/** One claim in the guide's words: its label, the text, and the sources it was checked against. */
export function ClaimItem({ claim }: { claim: Claim }) {
  return (
    <div className="flex flex-col gap-1">
      <ClaimLabelChip label={claim.label} />
      <p className="text-[15px] leading-relaxed">{claim.text}</p>
      <p className="text-[12px] leading-relaxed text-ink-muted">
        {claim.sources.map((s, i) => (
          <span key={s.url}>
            {i > 0 && " · "}
            <a href={s.url} rel="noreferrer">
              {s.title}
            </a>{" "}
            ({s.publisher}, {s.category} source)
          </span>
        ))}
      </p>
    </div>
  );
}
