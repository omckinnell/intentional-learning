import Link from "next/link";

import { ClaimItem } from "@/components/claim-item";
import type { Primer } from "@/lib/guide";

/** When a primer's facts were last checked, as the page shows it. */
export function checkedOn(primer: Primer) {
  return new Date(`${primer.as_of}T12:00:00Z`).toLocaleDateString("en-GB", {
    day: "numeric",
    month: "long",
    year: "numeric",
  });
}

/** One part of an idea's primer (D-069): a heading and its labelled, cited claims. */
export function PrimerPart({ part }: { part: Primer["parts"][number] }) {
  return (
    <section aria-labelledby={`primer-${part.part}`} className="flex flex-col gap-3">
      <h2 id={`primer-${part.part}`} className="font-serif text-[19px] leading-snug font-semibold">
        {part.heading}
      </h2>
      <ul className="flex flex-col gap-3.5">
        {part.claims.map((claim) => (
          <li key={claim.text}>
            <ClaimItem claim={claim} />
          </li>
        ))}
      </ul>
    </section>
  );
}

/** Texts we hold that bear on the idea: the sources' own words, one tap away. */
export function PrimerLibrary({ primer }: { primer: Primer }) {
  if (primer.library.length === 0) return null;
  return (
    <section aria-labelledby="primer-library" className="flex flex-col gap-2">
      <h2 id="primer-library" className="text-[11px] font-semibold tracking-[0.06em] text-ink-muted uppercase">
        In its own words, in the library
      </h2>
      <ul className="flex flex-col gap-2">
        {primer.library.map((link) => (
          <li key={`${link.work_id}-${link.ref}`} className="border-l-2 border-accent pl-3 text-[14px] leading-relaxed">
            <Link
              href={link.ref ? `/read/${link.work_id}/${link.part_key}#p-${link.ref}` : `/read/${link.work_id}`}
              className="font-serif text-[16px]"
            >
              {link.work_title}
            </Link>
            <span className="block text-ink-soft">{link.why}</span>
          </li>
        ))}
      </ul>
    </section>
  );
}

/** The whole primer, for the idea page: every part, the library, and when it was checked. */
export function PrimerSection({ primer }: { primer: Primer }) {
  return (
    <div className="flex flex-col gap-6">
      <p className="text-[13px] leading-relaxed text-ink-muted">
        Written by the guide, each claim labelled and checked against the sources under it, last on{" "}
        {checkedOn(primer)}.
      </p>
      {primer.parts.map((part) => (
        <PrimerPart key={part.part} part={part} />
      ))}
      <PrimerLibrary primer={primer} />
    </div>
  );
}
