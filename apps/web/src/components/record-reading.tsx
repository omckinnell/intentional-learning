"use client";

import { useEffect } from "react";

import { recordReading } from "@/lib/explored-actions";

/** Records the part once it has opened, for "continue reading" and the map; renders nothing. */
export function RecordReading({ workId, partKey }: { workId: string; partKey: string }) {
  useEffect(() => {
    recordReading(workId, partKey).catch(() => {});
  }, [workId, partKey]);
  return null;
}
