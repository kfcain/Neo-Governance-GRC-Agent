# Sourceline Academy — AI × GRC Lab

**Separate learning site.** Not part of the Neo Governance runtime package (evidence lake, Trust Center, collectors). See `../PACKAGE.md`.

Dedicated Sourceline Academy **track / subsite** for AI governance, agent tracing, TPRM, multi-cloud investigation, and ZTNA/CSPM/DLP × agents.

Sister surface to [sourceline-academy.vercel.app](https://sourceline-academy.vercel.app) — same brand system (Syne / Outfit / ConMon tokens), separate curriculum.

## Run locally

```bash
npm install
npm run dev
# http://localhost:5180
# http://localhost:5180/boards.html
```

## Deploy (Vercel)

```bash
npx vercel deploy --prod --yes
```

Suggested project name: `sourceline-ai-grc`. `vercel.json` already rewrites `/boards` → `boards.html` and SPA fallbacks.

## Routes

| Hash / path | Content |
|---|---|
| `#/` | Home |
| `#/learn/:id` | Curriculum lessons + progress |
| `#/boards` | Board index → studio |
| `/boards.html` | Live tldraw capability boards |
| `#/guide` · `#/guide/multicloud` | Operating model + multi-cloud deep guide |
| `#/practice` | Lab command blocks |

Progress key: `sourceline-ai-grc-progress-v1` (isolated from main academy).

Trust Center / evidence lake live in the **package** (`../trust/`), not here.
