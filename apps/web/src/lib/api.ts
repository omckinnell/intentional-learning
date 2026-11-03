/**
 * Typed access to the reading endpoints of the FastAPI backend (apps/api).
 *
 * These types mirror the API's response models by hand for now; once there are more
 * endpoints they'll be generated from its OpenAPI schema (D-009).
 */
import { cacheLife } from "next/cache";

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
