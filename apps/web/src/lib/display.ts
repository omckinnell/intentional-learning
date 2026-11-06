/**
 * Display settings (D-068): theme, text size and spacing. A per-device convenience kept in
 * browser storage, never on our servers; applied to <html> as data-theme and CSS variables.
 */
export type Theme = "auto" | "paper" | "night";
export type TextSize = "s" | "m" | "l" | "xl";
export type Spacing = "normal" | "relaxed";
export type Display = { theme: Theme; size: TextSize; spacing: Spacing };

export const DEFAULT_DISPLAY: Display = { theme: "auto", size: "m", spacing: "normal" };
export const DISPLAY_KEY = "display-settings";
export const SCALES: Record<TextSize, number> = { s: 0.9, m: 1, l: 1.15, xl: 1.3 };
export const LEADING: Record<Spacing, number> = { normal: 1.6, relaxed: 1.85 };

/** Apply settings to the page. The same logic runs inline before first paint (see layout). */
export function applyDisplay(d: Display): void {
  const html = document.documentElement;
  html.dataset.theme = d.theme;
  html.style.setProperty("--reading-scale", String(SCALES[d.size]));
  html.style.setProperty("--reading-leading", String(LEADING[d.spacing]));
}

/**
 * Runs in <head> before the page draws, so night readers never see a flash of white. Kept as a
 * string because it must run before React; the values mirror SCALES and LEADING above.
 */
export const DISPLAY_BOOT = `(function(){try{var d=JSON.parse(localStorage.getItem("${DISPLAY_KEY}")||"{}");var h=document.documentElement;h.dataset.theme=d.theme||"auto";var s={s:0.9,m:1,l:1.15,xl:1.3}[d.size];if(s)h.style.setProperty("--reading-scale",s);var l={normal:1.6,relaxed:1.85}[d.spacing];if(l)h.style.setProperty("--reading-leading",l);}catch(e){}})();`;
