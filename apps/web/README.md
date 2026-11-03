# Web

Next.js (App Router) + TypeScript + Tailwind CSS v4. Node version is pinned in `.nvmrc`.

## Setup and run

```bash
cd apps/web
npm install
npm run dev
```

Then open http://localhost:3000.

The reading pages need the API running (see [apps/api](../api/README.md)); set `API_URL` if it isn't at `http://localhost:8000`.

## Routes

| Route | Page |
|---|---|
| `/` | Today: the three doors (static for now), continue reading, library link |
| `/read` | Library: every work with text |
| `/read/[work]` | A work: source chips, "About this text" (edition, citation scheme, notes), contents |
| `/read/[work]/[part]` | The reader: one book or chapter, citations in the margin, optional modern spelling (D-028), previous and next links |

Pages that depend on the URL fetch from the API at request time inside `<Suspense>`, so `npm run build` never needs the API. Fetched text is cached for an hour with `"use cache"` (Next.js 16 Cache Components), since it only changes when texts are re-ingested.

## Check

```bash
npm run lint && npm run typecheck && npm run build
```

CI runs the same commands on every pull request. `typecheck` runs `next typegen` first, because Next.js generates route types such as `LayoutProps`.

## Design tokens

The Reading Room tokens (D-023) live in `src/app/globals.css` as Tailwind theme values, so they're used as classes: `bg-paper`, `bg-surface`, `text-ink`, `text-ink-muted`, `border-rule`, `text-accent`, `bg-debated-wash`, `font-serif`, `font-sans`. The full table, with contrast ratios, is in [docs/DESIGN.md](../../docs/DESIGN.md).

Fonts (Literata and IBM Plex Sans) load through `next/font`, which self-hosts them at build time, so readers' browsers never contact Google.

## Next.js version note

This is Next.js 16, which differs from older versions. The bundled docs in `node_modules/next/dist/docs/` are the reference (see `AGENTS.md`).
