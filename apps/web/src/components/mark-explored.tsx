"use client";

import { useEffect } from "react";

import { markExplored } from "@/lib/explored-actions";

/** Marks an idea explored once the page has opened; renders nothing (D-051). */
export function MarkExplored({ nodeId, how }: { nodeId: string; how: "seen" | "read" }) {
  useEffect(() => {
    markExplored(nodeId, how).catch(() => {});
  }, [nodeId, how]);
  return null;
}
