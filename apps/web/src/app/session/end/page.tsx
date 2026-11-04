import { BackLink } from "@/components/back-link";
import { SessionEndView } from "@/components/session-end";

export const metadata = { title: "Session end · Intentional Learning" };

/** The end of a reading session (D-057). The session itself lives on the reader's device. */
export default function SessionEndPage() {
  return (
    <main className="mx-auto flex w-full max-w-md flex-1 flex-col gap-4 px-6 pt-5 pb-10">
      <BackLink href="/">Today</BackLink>
      <h1 className="font-serif text-[28px] leading-tight font-semibold">Wrapping up</h1>
      <SessionEndView />
    </main>
  );
}
