import { BackLink } from "@/components/back-link";
import { DisplaySettings } from "@/components/display-settings";

export const metadata = { title: "Display · Intentional Learning" };

/** Display settings (D-068): theme, text size and spacing, saved on this device. */
export default function SettingsPage() {
  return (
    <main className="mx-auto flex w-full max-w-md flex-1 flex-col gap-5 px-6 pt-5 pb-10">
      <BackLink href="/">Today</BackLink>
      <header className="flex flex-col gap-1">
        <h1 className="font-serif text-[28px] leading-tight font-semibold">Display</h1>
        <p className="text-[15px] leading-relaxed text-ink-muted">Saved on this device.</p>
      </header>
      <DisplaySettings />
    </main>
  );
}
