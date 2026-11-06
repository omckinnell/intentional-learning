"use server";

import { getStepAt } from "@/lib/api";

/** The step holding a passage, for links that point at one (#p-<ref>). */
export async function findStep(workId: string, partKey: string, ref: string): Promise<number | null> {
  return getStepAt(workId, partKey, ref);
}
