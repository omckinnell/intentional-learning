"use server";

import { headers } from "next/headers";
import { redirect } from "next/navigation";

import { createSupabaseServerClient } from "@/lib/supabase/server";

/** Emails a one-tap sign-in link. Supabase creates the account on first use. */
export async function sendSignInLink(formData: FormData) {
  const email = String(formData.get("email") ?? "").trim();
  if (!email.includes("@")) redirect("/sign-in?error=email");

  const requestHeaders = await headers();
  const origin =
    requestHeaders.get("origin") ?? `http://${requestHeaders.get("host") ?? "localhost:3000"}`;

  const supabase = await createSupabaseServerClient();
  const { error } = await supabase.auth.signInWithOtp({
    email,
    options: { emailRedirectTo: `${origin}/auth/callback` },
  });
  if (!error) redirect("/sign-in?sent=1");

  // Logged for us (never shown to the reader); the email address is deliberately left out.
  console.error("sign-in link not sent:", error.status, error.code, error.message);
  const rateLimited = error.status === 429 || error.code === "over_email_send_rate_limit";
  redirect(rateLimited ? "/sign-in?error=limit" : "/sign-in?error=send");
}
