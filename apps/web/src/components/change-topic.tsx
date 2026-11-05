import type { PartLink } from "@/lib/api";
import type { ConnectionCard } from "@/lib/guide";

import { TopicSheet } from "@/components/topic-sheet";

/**
 * The reader's "Change topic" (D-064): skip ahead to the next chapter, or follow one of this
 * part's connections out of the work.
 */
export function ChangeTopic({
  workId,
  workTitle,
  nextPart,
  connections,
}: {
  workId: string;
  workTitle: string;
  nextPart: PartLink | null;
  connections: ConnectionCard[];
}) {
  return (
    <TopicSheet
      groups={[
        {
          title: `Skip ahead in ${workTitle}`,
          choices: nextPart ? [{ href: `/read/${workId}/${nextPart.key}`, label: nextPart.label ?? "Next part" }] : [],
        },
        {
          title: "Follow a connection",
          choices: connections.slice(0, 4).map((c) => {
            const other = c.source.id === workId ? c.target : c.source;
            return {
              href: other.readable ? `/read/${other.id}` : `/learn/${other.id}`,
              label: other.label,
              detail: `${c.source.label} ${c.verb} ${c.target.label}`,
            };
          }),
        },
      ]}
      footer={{ href: "/explore", label: "Something else entirely: Explore" }}
    />
  );
}
