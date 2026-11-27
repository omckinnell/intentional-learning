/**
 * Shapes of the guide's writing, shared by server and client code. Kept apart from api.ts so
 * client components can use them without pulling in the cached server fetches.
 */

export type Level = "beginner" | "intermediate" | "advanced";
export const LEVELS: Level[] = ["beginner", "intermediate", "advanced"];

/** One block of the guide's writing: the source's words, the guide's own, or labelled notes. */
export type GuideBlock =
  | { kind: "quote"; ref: string; text: string }
  | { kind: "interpretation"; text: string; refs: string[] }
  | { kind: "disagreement"; text: string }
  | { kind: "background"; text: string };

/** A part's reviewed orientations, by level; levels without one are missing. */
export type Summaries = Partial<Record<Level, GuideBlock[]>>;

export type CardNode = { id: string; label: string; type: string; summary: string; readable: boolean };

/** A published connection, with how it was found and checked (D-049). */
export type ConnectionCard = {
  id: string;
  source: CardNode;
  verb: string;
  target: CardNode;
  explanation: string;
  evidence: string;
  evidence_link: { work_id: string; part_key: string; ref: string } | null;
  in_this_part: boolean;
  debated: boolean;
  debate_note: string | null;
  open_question: string | null;
  review: "curated" | "human_reviewed" | "ai_reviewed";
};

export type Idea = { id: string; label: string; type: string };

/** Paths between two ideas, each a list of connections from start to end (D-050). */
export type ConnectResult = { start: Idea; end: Idea; paths: ConnectionCard[][] };

export type ConnectExplanation = ConnectResult & { explanation: string | null; uses: string[] };

export type IdeaDetail = {
  id: string;
  label: string;
  type: string;
  summary: string;
  date_label: string | null;
  starting_point: string;
  readable: boolean;
  primer: Primer | null; // what the idea is, before what it connects to (D-069)
  explainer_id: string | null; // a standing question's Understand explainer, in place of a primer
};

/** Understand (D-060) and idea primers (D-069): every claim labelled and cited. */
export type ClaimLabel = "fact" | "disputed" | "interpretation" | "speculation";

export type Claim = {
  text: string;
  label: ClaimLabel;
  sources: { title: string; publisher: string; date: string; url: string; category: string }[];
};

/** A node type as a reader sees it: "StandingQuestion" becomes "Standing question". */
export function typeLabel(type: string): string {
  return type.replace(/(?<=[a-z])([A-Z])/g, (letter) => ` ${letter.toLowerCase()}`);
}

/** An idea's primer (D-069): four short parts in the guide's words, every claim labelled and cited. */
export type Primer = {
  as_of: string;
  parts: { part: "what" | "story" | "mattered" | "debate"; heading: string; claims: Claim[] }[];
  library: { work_id: string; work_title: string; ref: string | null; part_key: string | null; why: string }[];
};

/** An idea with every published connection touching it: one step out (D-005). */
export type Neighbourhood = { idea: IdeaDetail; connections: ConnectionCard[] };
