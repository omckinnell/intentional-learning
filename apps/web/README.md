# Web

Next.js (App Router) + TypeScript + Tailwind CSS v4. Node version is pinned in `.nvmrc`.

## Setup and run

```bash
cd apps/web
npm install
npm run dev
```

Then open http://localhost:3000.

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
