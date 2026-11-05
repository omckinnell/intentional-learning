"use client";

import { useRouter } from "next/navigation";
import { useEffect } from "react";

import { findStep } from "@/lib/step-actions";

/**
 * Links across the app point at passages (#p-<ref>). In step view the passage may be in another
 * step, so this opens the step that holds it; renders nothing.
 */
export function StepAnchor({ workId, partKey, refs }: { workId: string; partKey: string; refs: string[] }) {
  const router = useRouter();
  useEffect(() => {
    const open = () => {
      const hash = window.location.hash;
      if (!hash.startsWith("#p-")) return;
      const ref = decodeURIComponent(hash.slice(3));
      if (refs.includes(ref)) {
        document.getElementById(`p-${ref}`)?.scrollIntoView();
        return;
      }
      findStep(workId, partKey, ref)
        .then((index) => {
          if (index !== null) router.replace(`/read/${workId}/${partKey}?step=${index}${hash}`);
        })
        .catch(() => {});
    };
    open();
    // A link to another passage on the same page only changes the hash.
    window.addEventListener("hashchange", open);
    return () => window.removeEventListener("hashchange", open);
  }, [workId, partKey, refs, router]);
  return null;
}
