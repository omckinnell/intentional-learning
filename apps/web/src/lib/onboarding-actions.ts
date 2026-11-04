"use server";

import { redirect } from "next/navigation";

import { putOnboarding } from "@/lib/api";
import type { OnboardingState } from "@/lib/starting-points";
import { readerAccessToken } from "@/lib/supabase/token";

/** Save the reader's onboarding answers, then go to Today. Returns an error message if not saved. */
export async function saveOnboarding(answers: Omit<OnboardingState, "done">): Promise<string> {
  const token = await readerAccessToken();
  if (!token) return "Sign in first, so your answers can be kept.";
  if (!(await putOnboarding(token, answers))) return "Couldn't save that just now. Try again.";
  redirect("/");
}
