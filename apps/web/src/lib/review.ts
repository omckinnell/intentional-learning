/** Shapes for the internal review tool (D-046), shared by server and client code. */

export const REJECT_REASONS = [
  "keyword-only",
  "wrong type",
  "factually wrong",
  "too obvious",
  "other",
] as const;
export type RejectReason = (typeof REJECT_REASONS)[number];

export type ReviewNode = { id: string; label: string; type: string; summary: string };

export type ReviewItem = {
  id: string;
  source: ReviewNode;
  type: string;
  type_meaning: string;
  target: ReviewNode;
  explanation: string;
  evidence: string;
  evidence_link: { work_id: string; part_key: string; ref: string } | null;
};

export type ReviewQueue = { item: ReviewItem | null; remaining: number; reviewed: number };

export type Decision = { verdict: "include" | "reject" | "skip"; reason?: RejectReason | null };

/** The judge's view, revealed once the reviewer has decided. */
export type DecisionResult = {
  edge_id: string;
  verdict: Decision["verdict"];
  judge_verdict: "include" | "reject" | null;
  judge_reason: string | null;
  judge_rationale: string | null;
};
