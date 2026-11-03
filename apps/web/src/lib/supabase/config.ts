/**
 * Supabase project settings. Both values are public by design (they ship to the browser);
 * the secret service-role key is never used by the web app.
 */
export const supabaseUrl = process.env.NEXT_PUBLIC_SUPABASE_URL;
export const supabaseKey = process.env.NEXT_PUBLIC_SUPABASE_PUBLISHABLE_KEY;

/** Sign-in is optional while developing: without these, the app runs read-only. */
export const signInConfigured = Boolean(supabaseUrl && supabaseKey);
