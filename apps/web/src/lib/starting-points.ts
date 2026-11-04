import type { Level } from "@/lib/guide";

/** The five doors into one shared graph (D-015), in the order onboarding shows them. */
export type StartingPointId = "philosophy" | "politics" | "war" | "money" | "revolutions";

export const STARTING_POINTS: { id: StartingPointId; name: string; blurb: string }[] = [
  { id: "philosophy", name: "Philosophy & the Good Life", blurb: "How to live well: Plato, Epictetus, Marcus Aurelius" },
  { id: "politics", name: "Politics & Power", blurb: "Who should rule, and why: Machiavelli, Hobbes, Locke" },
  { id: "war", name: "War & Conflict", blurb: "Why wars start and what they cost: Thucydides, Lincoln" },
  { id: "money", name: "Money & Markets", blurb: "How economies work and break: Keynes after the Great War" },
  { id: "revolutions", name: "Revolutions & Industry", blurb: "How the modern world was made: 1776, 1789, Burke" },
];

export const STARTING_POINT_NAMES = Object.fromEntries(
  STARTING_POINTS.map((p) => [p.id, p.name]),
) as Record<StartingPointId, string>;

export const LEVEL_HINTS: Record<Level, { name: string; hint: string }> = {
  beginner: { name: "New to it", hint: "Plain words, and the background you need" },
  intermediate: { name: "Read some", hint: "You know the names; you want the arguments" },
  advanced: { name: "Know it well", hint: "Straight to the argument and where it's disputed" },
};

/** The reader's onboarding answers (D-052). */
export type OnboardingState = {
  done: boolean;
  starting_points: { starting_point: StartingPointId; level: Level }[];
  avoid: StartingPointId[];
};

/** A short, self-contained first read for each starting point: Today's "start here" (5b). */
export const FIRST_READS: Record<
  StartingPointId,
  { work_id: string; work_title: string; part_key: string; part_label: string | null }
> = {
  philosophy: { work_id: "epictetus_enchiridion", work_title: "Epictetus' Enchiridion", part_key: "1", part_label: "Section I" },
  politics: { work_id: "hobbes_leviathan", work_title: "Hobbes's Leviathan", part_key: "13", part_label: "Chapter XIII" },
  war: { work_id: "gettysburg_address", work_title: "The Gettysburg Address", part_key: "all", part_label: null },
  money: { work_id: "keynes_ecp", work_title: "Keynes's The Economic Consequences of the Peace", part_key: "1", part_label: "Chapter I" },
  revolutions: { work_id: "declaration_independence", work_title: "The Declaration of Independence", part_key: "all", part_label: null },
};
