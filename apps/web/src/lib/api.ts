/**
 * Typed access to the FastAPI backend (apps/api): reading, summaries and the companion.
 *
 * These types mirror the API's response models by hand for now; once there are more
 * endpoints they'll be generated from its OpenAPI schema (D-009).
 */
import { cacheLife } from "next/cache";

import {
  LEVELS,
  type ConnectExplanation,
  type ConnectResult,
  type ConnectionCard,
  type Idea,
  type Neighbourhood,
  type GuideBlock,
  type Level,
  type Summaries,
} from "@/lib/guide";
import type { Decision, DecisionResult, ReviewQueue } from "@/lib/review";
import type { OnboardingState, StartingPointId } from "@/lib/starting-points";

const API_URL = process.env.API_URL ?? "http://localhost:8000";

export type WorkSummary = {
  id: string;
  title: string;
  author: string | null;
  translator: string | null;
  date_label: string | null;
  starting_point: string;
  passage_count: number;
  modern_spelling_available: boolean;
};

export type PartSummary = {
  key: string;
  label: string | null;
  passage_count: number;
  first_ref: string;
};

export type WorkDetail = WorkSummary & {
  edition: string | null;
  rights: "public_domain" | "open_access" | "link_only";
  source_url: string | null;
  citation_scheme: string | null;
  text_notes: string | null;
  parts: PartSummary[];
};

export type Passage = {
  ref: string;
  seq: number;
  section: string | null;
  body: string;
  modern_body: string | null;
};

export type PartLink = { key: string; label: string | null };

export type PartPage = {
  work_id: string;
  work_title: string;
  citation_scheme: string | null;
  part: PartLink;
  passages: Passage[];
  total: number;
  offset: number;
  limit: number;
  previous_part: PartLink | null;
  next_part: PartLink | null;
  modern_spelling_available: boolean;
};

/** The parsed body, or null for a 404 so pages can call notFound() themselves. */
async function getJson<T>(path: string): Promise<T | null> {
  const response = await fetch(`${API_URL}${path}`);
  if (response.status === 404) return null;
  if (!response.ok) throw new Error(`API ${path} failed: ${response.status}`);
  return response.json() as Promise<T>;
}

export async function getWorks(): Promise<WorkSummary[]> {
  "use cache";
  cacheLife("minutes");
  return (await getJson<WorkSummary[]>("/works")) ?? [];
}

// Texts change only when re-ingested, so a work's metadata and parts can be cached for hours.
export async function getWork(workId: string): Promise<WorkDetail | null> {
  "use cache";
  cacheLife("hours");
  return getJson(`/works/${encodeURIComponent(workId)}`);
}

export async function getPart(
  workId: string,
  partKey: string,
  offset = 0,
): Promise<PartPage | null> {
  "use cache";
  cacheLife("hours");
  const query = offset ? `?offset=${offset}` : "";
  return getJson(
    `/works/${encodeURIComponent(workId)}/parts/${encodeURIComponent(partKey)}${query}`,
  );
}

type PartSummaryOut = {
  level: Level;
  blocks: GuideBlock[];
  levels_available: Level[];
};

/** The part's reviewed orientations at each level that has one (D-038); {} if none yet. */
export async function getSummaries(workId: string, partKey: string): Promise<Summaries> {
  "use cache";
  cacheLife("hours");
  const path = `/works/${encodeURIComponent(workId)}/parts/${encodeURIComponent(partKey)}/summary`;
  const first = await getJson<PartSummaryOut>(path);
  if (!first) {
    // Beginner may be held back by its checks while another level is shown.
    const others = await Promise.all(
      LEVELS.slice(1).map((level) => getJson<PartSummaryOut>(`${path}?level=${level}`)),
    );
    return Object.fromEntries(others.filter((s) => s).map((s) => [s!.level, s!.blocks]));
  }
  const rest = await Promise.all(
    first.levels_available
      .filter((level) => level !== first.level)
      .map((level) => getJson<PartSummaryOut>(`${path}?level=${level}`)),
  );
  return Object.fromEntries(
    [first, ...rest].filter((s) => s).map((s) => [s!.level, s!.blocks]),
  );
}

/** A work's published connections, those evidenced in ``partKey`` first (D-049). */
export async function getConnections(workId: string, partKey: string): Promise<ConnectionCard[]> {
  "use cache";
  cacheLife("minutes"); // the judge can publish new ones at any time (D-048)
  const query = `?part=${encodeURIComponent(partKey)}`;
  return (await getJson<ConnectionCard[]>(`/works/${encodeURIComponent(workId)}/connections${query}`)) ?? [];
}

/** Ideas with at least one published connection, for choosing two to connect. */
export async function getIdeas(): Promise<Idea[]> {
  "use cache";
  cacheLife("minutes");
  return (await getJson<Idea[]>("/ideas")) ?? [];
}

/** Paths between two ideas through the published graph (D-050); null if an id is unknown. */
export async function getPaths(start: string, end: string): Promise<ConnectResult | null> {
  "use cache";
  cacheLife("minutes");
  const query = new URLSearchParams({ start, end });
  return getJson(`/connect?${query}`);
}

/** The guide's explanation of those paths. A paid call, so it's never cached. */
export async function explainConnection(
  accessToken: string,
  start: string,
  end: string,
): Promise<ConnectExplanation | null> {
  const response = await fetch(`${API_URL}/connect/explain`, {
    method: "POST",
    headers: { Authorization: `Bearer ${accessToken}`, "Content-Type": "application/json" },
    body: JSON.stringify({ start, end }),
    cache: "no-store",
  });
  return response.ok ? ((await response.json()) as ConnectExplanation) : null;
}

/** An idea and its neighbours, for its page and local map (D-051); null if unknown. */
export async function getIdea(ideaId: string): Promise<Neighbourhood | null> {
  "use cache";
  cacheLife("minutes");
  return getJson(`/ideas/${encodeURIComponent(ideaId)}`);
}

/** The ideas this reader has explored. Per person, so never cached. */
export async function getExplored(accessToken: string): Promise<Set<string>> {
  const response = await fetch(`${API_URL}/me/explored`, {
    headers: { Authorization: `Bearer ${accessToken}` },
    cache: "no-store",
  });
  if (!response.ok) return new Set();
  return new Set(((await response.json()) as { ids: string[] }).ids);
}

/** What exploring an idea did to the reader's map (D-066), or null if it couldn't be saved. */
export type ExploredResult = { new: boolean; explored: number; total: number };

export async function postExplored(
  accessToken: string,
  nodeId: string,
  how: "seen" | "read",
): Promise<ExploredResult | null> {
  const response = await fetch(`${API_URL}/me/explored`, {
    method: "POST",
    headers: { Authorization: `Bearer ${accessToken}`, "Content-Type": "application/json" },
    body: JSON.stringify({ node_id: nodeId, how }),
    cache: "no-store",
  });
  return response.ok ? ((await response.json()) as ExploredResult) : null;
}

export type CompanionAnswer = { answerable: boolean; blocks: GuideBlock[] };

export type AskResponse = {
  answer: CompanionAnswer;
  checks: { quotes_removed: number; citations_removed: number; passages_used: number };
};

type CompanionResult = { ok: true; data: AskResponse } | { ok: false; status: number };

/** A paid companion call for the signed-in reader. Never cached: each one is its own request. */
async function postCompanion(
  accessToken: string,
  workId: string,
  partKey: string,
  action: "ask" | "explain",
  body: object,
): Promise<CompanionResult> {
  const response = await fetch(
    `${API_URL}/works/${encodeURIComponent(workId)}/parts/${encodeURIComponent(partKey)}/${action}`,
    {
      method: "POST",
      headers: { Authorization: `Bearer ${accessToken}`, "Content-Type": "application/json" },
      body: JSON.stringify(body),
      cache: "no-store",
    },
  );
  if (!response.ok) return { ok: false, status: response.status };
  return { ok: true, data: (await response.json()) as AskResponse };
}

/** Ask the companion about a part (D-033). */
export function askCompanion(accessToken: string, workId: string, partKey: string, question: string) {
  return postCompanion(accessToken, workId, partKey, "ask", { question });
}

/** Explain words the reader highlighted in one passage (D-040). */
export function explainHighlight(
  accessToken: string,
  workId: string,
  partKey: string,
  ref: string,
  text: string,
) {
  return postCompanion(accessToken, workId, partKey, "explain", { ref, text });
}

/** The review queue (D-046): null status codes mean signed out (401) or not a reviewer (403). */
export async function getReviewQueue(
  accessToken: string,
): Promise<{ ok: true; data: ReviewQueue } | { ok: false; status: number }> {
  const response = await fetch(`${API_URL}/review/next`, {
    headers: { Authorization: `Bearer ${accessToken}` },
    cache: "no-store",
  });
  if (!response.ok) return { ok: false, status: response.status };
  return { ok: true, data: (await response.json()) as ReviewQueue };
}

export async function postDecision(
  accessToken: string,
  edgeId: string,
  decision: Decision,
): Promise<DecisionResult | null> {
  const response = await fetch(`${API_URL}/review/${encodeURIComponent(edgeId)}`, {
    method: "POST",
    headers: { Authorization: `Bearer ${accessToken}`, "Content-Type": "application/json" },
    body: JSON.stringify(decision),
    cache: "no-store",
  });
  return response.ok ? ((await response.json()) as DecisionResult) : null;
}

export type Me = { id: string; display_name: string | null; created_at: string };

/** The signed-in reader's account (created on first call). Never cached: it's per person. */
export async function getMe(accessToken: string): Promise<Me | null> {
  const response = await fetch(`${API_URL}/me`, {
    headers: { Authorization: `Bearer ${accessToken}` },
    cache: "no-store",
  });
  return response.ok ? (response.json() as Promise<Me>) : null;
}

const RIGHTS_LABELS: Record<WorkDetail["rights"], string> = {
  public_domain: "Public domain",
  open_access: "Open access",
  link_only: "Link only",
};

export function rightsLabel(rights: WorkDetail["rights"]): string {
  return RIGHTS_LABELS[rights];
}

/** The reader's starting points, levels and avoid-list, or null if it can't be read. */
export async function getOnboarding(accessToken: string): Promise<OnboardingState | null> {
  try {
    const response = await fetch(`${API_URL}/me/onboarding`, {
      headers: { Authorization: `Bearer ${accessToken}` },
      cache: "no-store",
    });
    return response.ok ? ((await response.json()) as OnboardingState) : null;
  } catch {
    return null; // the API is down; callers carry on without the answers
  }
}

export async function putOnboarding(
  accessToken: string,
  answers: Omit<OnboardingState, "done">,
): Promise<boolean> {
  const response = await fetch(`${API_URL}/me/onboarding`, {
    method: "PUT",
    headers: { Authorization: `Bearer ${accessToken}`, "Content-Type": "application/json" },
    body: JSON.stringify(answers),
    cache: "no-store",
  });
  return response.ok;
}

export async function postReading(accessToken: string, workId: string, partKey: string): Promise<void> {
  await fetch(`${API_URL}/me/reading`, {
    method: "POST",
    headers: { Authorization: `Bearer ${accessToken}`, "Content-Type": "application/json" },
    body: JSON.stringify({ work_id: workId, part_key: partKey }),
    cache: "no-store",
  });
}

/** The part the reader opened most recently (Today's "continue reading"). */
export type ContinueReading = {
  work_id: string;
  work_title: string;
  part_key: string;
  part_label: string | null;
  starting_point: StartingPointId;
};

export async function getContinue(accessToken: string): Promise<ContinueReading | null> {
  try {
    const response = await fetch(`${API_URL}/me/continue`, {
      headers: { Authorization: `Bearer ${accessToken}` },
      cache: "no-store",
    });
    return response.ok ? ((await response.json()) as ContinueReading | null) : null;
  } catch {
    return null;
  }
}

export type SuggestedIdea = {
  id: string;
  label: string;
  type: string;
  summary: string;
  date_label: string | null;
  starting_point: StartingPointId;
  readable: boolean;
};

/** Explore's suggestions (D-054): at most three, each with the connection that's its reason. */
export type Explore = {
  suggestions: {
    idea: SuggestedIdea;
    via: SuggestedIdea | null;
    reason: {
      connection_id: string;
      source: string;
      verb: string;
      target: string;
      explanation: string;
      review: ConnectionCard["review"];
    } | null;
    connections: number;
    bridge: boolean;
    first_part: string | null;
    first_part_minutes: number | null;
  }[];
  featured: ThreadSummary | null;
  explored: number;
  exhausted: boolean;
};

/** The signed-in reader's suggestions, from what they've explored; otherwise ways in for anyone. */
export async function getExplore(accessToken: string | null): Promise<Explore> {
  const response = await fetch(`${API_URL}${accessToken ? "/me/explore" : "/explore"}`, {
    headers: accessToken ? { Authorization: `Bearer ${accessToken}` } : {},
    cache: "no-store",
  });
  if (!response.ok) throw new Error(`API explore failed: ${response.status}`);
  return response.json() as Promise<Explore>;
}

/** Something kept in the commonplace book (D-055). */
export type CommonplaceEntry = {
  id: string;
  kind: "passage" | "idea" | "note" | "question";
  body: string | null;
  created_at: string;
  passage: {
    work_id: string;
    work_title: string;
    ref: string;
    part_key: string;
    text: string;
    highlight: string | null;
    modern_spelling: boolean;
  } | null;
  idea: { id: string; label: string; type: string } | null;
  connection: {
    id: string;
    source: { id: string; label: string; type: string };
    verb: string;
    target: { id: string; label: string; type: string };
  } | null;
  question: string | null;
};

export type NewEntry =
  | { kind: "passage"; work_id: string; ref: string; highlight?: string; body?: string }
  | { kind: "question"; edge_id: string; work_id?: string; ref?: string; highlight?: string; body?: string }
  | { kind: "idea"; node_id?: string; edge_id?: string; body?: string }
  | { kind: "note"; body: string };

export async function getCommonplace(accessToken: string): Promise<CommonplaceEntry[] | null> {
  const response = await fetch(`${API_URL}/me/commonplace`, {
    headers: { Authorization: `Bearer ${accessToken}` },
    cache: "no-store",
  });
  return response.ok ? ((await response.json()) as CommonplaceEntry[]) : null;
}

export async function postCommonplace(accessToken: string, entry: NewEntry): Promise<boolean> {
  const response = await fetch(`${API_URL}/me/commonplace`, {
    method: "POST",
    headers: { Authorization: `Bearer ${accessToken}`, "Content-Type": "application/json" },
    body: JSON.stringify(entry),
    cache: "no-store",
  });
  return response.ok;
}

/** Delete one entry, or with no id, the whole book. */
export async function deleteCommonplace(accessToken: string, entryId?: string): Promise<boolean> {
  const response = await fetch(`${API_URL}/me/commonplace${entryId ? `/${entryId}` : ""}`, {
    method: "DELETE",
    headers: { Authorization: `Bearer ${accessToken}` },
    cache: "no-store",
  });
  return response.ok;
}

export async function exportCommonplace(accessToken: string): Promise<Response> {
  return fetch(`${API_URL}/me/commonplace/export`, {
    headers: { Authorization: `Bearer ${accessToken}` },
    cache: "no-store",
  });
}

/** A thread or bridge (D-056): 3-6 stops, each joined to the next by a reviewed connection. */
export type ThreadSummary = {
  id: string;
  title: string;
  premise: string;
  bridge: boolean;
  from_point: StartingPointId;
  to_point: StartingPointId;
  stops: {
    id: string;
    label: string;
    type: string;
    summary: string;
    starting_point: StartingPointId;
    readable: boolean;
  }[];
};

export type ThreadDetail = ThreadSummary & { steps: ConnectionCard[] };

export async function getThreads(): Promise<ThreadSummary[]> {
  "use cache";
  cacheLife("minutes");
  return (await getJson<ThreadSummary[]>("/threads")) ?? [];
}

export async function getThread(threadId: string): Promise<ThreadDetail | null> {
  "use cache";
  cacheLife("minutes");
  return getJson(`/threads/${encodeURIComponent(threadId)}`);
}

/** What the reader did since a session began (D-057): never how long it took. */
export type SessionSummary = {
  parts: { work_id: string; work_title: string; part_key: string; part_label: string | null }[];
  explored: { id: string; label: string; type: string }[];
  kept: number;
};

export async function getSessionSummary(accessToken: string, since: string): Promise<SessionSummary | null> {
  const response = await fetch(`${API_URL}/me/session?since=${encodeURIComponent(since)}`, {
    headers: { Authorization: `Bearer ${accessToken}` },
    cache: "no-store",
  });
  return response.ok ? ((await response.json()) as SessionSummary) : null;
}

/** Everything we hold about the reader, as the API's JSON file (D-058). */
export async function exportAccount(accessToken: string): Promise<Response> {
  return fetch(`${API_URL}/me/export`, {
    headers: { Authorization: `Bearer ${accessToken}` },
    cache: "no-store",
  });
}

/** Delete the reader's account; null if it failed. */
export async function deleteAccount(accessToken: string): Promise<{ sign_in_removed: boolean } | null> {
  const response = await fetch(`${API_URL}/me`, {
    method: "DELETE",
    headers: { Authorization: `Bearer ${accessToken}` },
    cache: "no-store",
  });
  return response.ok ? ((await response.json()) as { sign_in_removed: boolean }) : null;
}

/** Reflect (D-059): today's passage and open question, or an idea the reader carried. */
export type Reflection = {
  kind: "passage" | "carried";
  why: "carried" | "kept" | "read" | "today";
  passage: { work_id: string; work_title: string; ref: string; part_key: string; excerpt: string } | null;
  question: string | null;
  connection: {
    id: string;
    source_id: string;
    target_id: string;
    source: string;
    verb: string;
    target: string;
  } | null;
  carried: string | null;
  carried_at: string | null;
  questions: string[];
};

export async function getReflection(accessToken: string | null): Promise<Reflection | null> {
  const response = await fetch(`${API_URL}${accessToken ? "/me/reflect" : "/reflect"}`, {
    headers: accessToken ? { Authorization: `Bearer ${accessToken}` } : {},
    cache: "no-store",
  });
  return response.ok ? ((await response.json()) as Reflection) : null;
}

/** Understand (D-060): standing questions, every claim labelled and cited. */
export type ClaimLabel = "fact" | "disputed" | "interpretation" | "speculation";

export type Claim = {
  text: string;
  label: ClaimLabel;
  sources: { title: string; publisher: string; date: string; url: string; category: string }[];
};

export type QuestionSummary = {
  id: string;
  title: string;
  starting_point: StartingPointId;
  as_of: string;
  review_by: string;
  summary: string;
};

export type QuestionDetail = QuestionSummary & {
  node_id: string | null;
  ideas: { id: string; label: string; type: string }[];
  parts: {
    part: string;
    heading: string;
    claims: Claim[];
    library: { work_id: string; work_title: string; ref: string | null; part_key: string | null; why: string }[];
  }[];
};

export async function getQuestions(): Promise<QuestionSummary[]> {
  "use cache";
  cacheLife("minutes");
  return (await getJson<QuestionSummary[]>("/understand")) ?? [];
}

export async function getQuestion(questionId: string): Promise<QuestionDetail | null> {
  "use cache";
  cacheLife("minutes");
  return getJson(`/understand/${encodeURIComponent(questionId)}`);
}

/** The reader's map (D-062): where to centre it, what they've explored, and the frontier. */
export type MapIdea = { id: string; label: string; type: string; starting_point: StartingPointId };
export type MyMap = { centre: string | null; explored: MapIdea[]; frontier: MapIdea[] };

export async function getMyMap(accessToken: string): Promise<MyMap | null> {
  try {
    const response = await fetch(`${API_URL}/me/map`, {
      headers: { Authorization: `Bearer ${accessToken}` },
      cache: "no-store",
    });
    return response.ok ? ((await response.json()) as MyMap) : null;
  } catch {
    return null;
  }
}

/** The whole map (D-063): every idea with a published connection, as the API lays it out. */
export type Graph = {
  nodes: { id: string; label: string; type: string; starting_point: StartingPointId; x: number; y: number; degree: number }[];
  edges: { id: string; source: string; target: string; review: ConnectionCard["review"] }[];
  regions: { starting_point: StartingPointId; x: number; y: number; anchor: "start" | "middle" | "end" }[];
};

export async function getGraph(): Promise<Graph | null> {
  "use cache";
  cacheLife("minutes");
  return getJson<Graph>("/graph");
}

/** One step of a part (D-064): a few passages and the guide's short note on them. */
export type StepPage = {
  work_id: string;
  work_title: string;
  citation_scheme: string | null;
  part: PartLink;
  index: number;
  total: number;
  passages: Passage[];
  note: string | null;
  note_model: string | null;
  previous_part: PartLink | null;
  next_part: PartLink | null;
  modern_spelling_available: boolean;
};

export async function getStep(workId: string, partKey: string, index: number): Promise<StepPage | null> {
  "use cache";
  cacheLife("minutes");
  return getJson(
    `/works/${encodeURIComponent(workId)}/parts/${encodeURIComponent(partKey)}/steps/${index}`,
  );
}

/** Which step of a part holds a passage, so links to a passage open the right step. */
export async function getStepAt(workId: string, partKey: string, ref: string): Promise<number | null> {
  const found = await getJson<{ index: number }>(
    `/works/${encodeURIComponent(workId)}/parts/${encodeURIComponent(partKey)}/steps?ref=${encodeURIComponent(ref)}`,
  );
  return found?.index ?? null;
}

/** Personal progress (D-066): your map, milestones and streak. Never compared with anyone. */
export type Progress = {
  explored: number;
  total: number;
  regions: { starting_point: StartingPointId; explored: number; total: number }[];
  streak: { current: number; best: number; today: boolean };
  milestones: { id: string; title: string; how: string; done: number; target: number; earned: boolean }[];
};

export async function getProgress(accessToken: string): Promise<Progress | null> {
  try {
    const response = await fetch(`${API_URL}/me/progress`, {
      headers: { Authorization: `Bearer ${accessToken}` },
      cache: "no-store",
    });
    return response.ok ? ((await response.json()) as Progress) : null;
  } catch {
    return null;
  }
}

/** How far into each work the reader has got (D-067), latest first. */
export type WorkProgress = { work_id: string; part_key: string; part_index: number; parts_total: number };

export async function getReadingProgress(accessToken: string): Promise<WorkProgress[]> {
  try {
    const response = await fetch(`${API_URL}/me/reading`, {
      headers: { Authorization: `Bearer ${accessToken}` },
      cache: "no-store",
    });
    return response.ok ? ((await response.json()) as WorkProgress[]) : [];
  } catch {
    return [];
  }
}
