"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";

const icon = {
  width: 22,
  height: 22,
  viewBox: "0 0 24 24",
  fill: "none",
  stroke: "currentColor",
  strokeWidth: 1.6,
  "aria-hidden": true,
} as const;

/** The four tabs (PRD §9, DESIGN.md). The guide is never a tab (D-008). */
const TABS = [
  {
    href: "/",
    name: "Today",
    // Explore, Understand, Reflect and their screens open from Today's doors.
    owns: (p: string) =>
      p === "/" || /^\/(explore|learn|understand|reflect|threads?|connect|session)(\/|$)/.test(p),
    icon: (
      <svg {...icon}>
        <circle cx="12" cy="12" r="4" />
        <path d="M12 3v2M12 19v2M3 12h2M19 12h2M5.6 5.6l1.4 1.4M17 17l1.4 1.4M5.6 18.4 7 17M17 7l1.4-1.4" />
      </svg>
    ),
  },
  {
    href: "/read",
    name: "Library",
    owns: (p: string) => p.startsWith("/read"),
    icon: (
      <svg {...icon}>
        <path d="M4 5.5A1.5 1.5 0 0 1 5.5 4H11v16H5.5A1.5 1.5 0 0 1 4 18.5zM13 4h5.5A1.5 1.5 0 0 1 20 5.5v13a1.5 1.5 0 0 1-1.5 1.5H13z" />
      </svg>
    ),
  },
  {
    href: "/map",
    name: "Map",
    owns: (p: string) => p.startsWith("/map") || p.startsWith("/idea/") || p.startsWith("/progress"),
    icon: (
      <svg {...icon}>
        <circle cx="12" cy="12" r="3" />
        <circle cx="5" cy="6" r="2" />
        <circle cx="19" cy="7" r="2" />
        <circle cx="17" cy="19" r="2" />
        <path d="M9.6 10.4 6.6 7.4M14.6 10.6 17.4 8.4M13.8 14.6l2.2 2.8" />
      </svg>
    ),
  },
  {
    href: "/commonplace",
    name: "Commonplace",
    owns: (p: string) => p.startsWith("/commonplace"),
    icon: (
      <svg {...icon}>
        <path d="M6 4h12v16l-6-4-6 4z" />
      </svg>
    ),
  },
];

/**
 * Where the tabs step aside: inside a text (the reader is source-first and has its own guide
 * button), in onboarding and sign-in, during a session's start and end, and the internal tools.
 */
function hidden(path: string): boolean {
  return (
    /^\/read\/[^/]+\/[^/]+/.test(path) ||
    /^\/(welcome|sign-in|auth|review|session)(\/|$)/.test(path)
  );
}

/** Bottom tabs on phones, a left rail on wide screens (D-062). Render inside <Suspense>. */
export function MainNav() {
  const path = usePathname();
  if (hidden(path)) return null;
  return (
    <>
      {/* Keeps the end of every page clear of the bottom tabs. */}
      <div aria-hidden="true" className="h-16 lg:hidden" />
      <nav
        aria-label="Main"
        data-focus-hide
        className="fixed inset-x-0 bottom-0 z-10 border-t border-rule bg-surface pb-[env(safe-area-inset-bottom)] lg:inset-x-auto lg:top-0 lg:left-0 lg:w-52 lg:border-t-0 lg:border-r lg:pt-8 lg:pb-0"
      >
        <ul className="grid grid-cols-4 lg:flex lg:flex-col lg:gap-1 lg:px-3">
          {TABS.map((tab) => {
            const current = tab.owns(path);
            return (
              <li key={tab.href}>
                <Link
                  href={tab.href}
                  aria-current={current ? "page" : undefined}
                  className={`flex h-16 flex-col items-center justify-center gap-0.5 text-[11px] font-medium no-underline lg:h-11 lg:flex-row lg:justify-start lg:gap-3 lg:rounded-xl lg:px-3 lg:text-[15px] ${
                    current ? "text-accent lg:bg-accent-wash" : "text-ink-muted hover:text-ink"
                  }`}
                >
                  {tab.icon}
                  {tab.name}
                </Link>
              </li>
            );
          })}
        </ul>
      </nav>
    </>
  );
}
