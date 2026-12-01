# DIGITALLYDEFINED-OS-BACKEND FORENSIC CLEANUP AUDIT REPORT

## SECTION A: Complete Folder Inventory

| Folder Path | Purpose | Total Files | Size (KB) | Status | Referenced? | Imported? | Routes? | Builds? | Deploys? | Classification |
|---|---|---|---|---|---|---|---|---|---|---|
| `.` (Root) | Project config & Vercel entry | 27 | 140.9 | Yes | Yes | Yes | Yes | Yes | Yes | **ACTIVE** |
| `.hermes` | Hermes runtime cache | 0 | 0.0 | No | No | No | No | No | No | **ORPHANED** |
| `.vercel` | Vercel deployment metadata | 4 | 25.1 | Yes | Yes | Yes | No | Yes | Yes | **ACTIVE** |
| `agents` | Legacy agent root folder | 11 | 39.8 | No | No | No | No | No | No | **LEGACY** |
| `ai` | AI client & routing core | 6 | 25.8 | Yes | Yes | Yes | Yes | Yes | Yes | **ACTIVE** |
| `api` | Vercel serverless function routes | 11 | 158.4 | Yes | Yes | Yes | Yes | Yes | Yes | **ACTIVE** |
| `cache` | Temporary execution cache | 0 | 0.0 | No | No | No | No | No | No | **ORPHANED** |
| `data` | Ephemeral filesystem storage | 1 | 0.3 | Yes | Yes | Yes | Yes | Yes | Yes | **ACTIVE** |
| `docs` | Documentation & guides | 3 | 29.2 | No | No | No | No | No | No | **LEGACY** |
| `fastapi` | Standalone Python FastAPI server | 38 | 137.6 | No | No | No | No | No | No | **LEGACY** |
| `lib` | Shared utility modules & publishers | 38 | 267.4 | Yes | Yes | Yes | Yes | Yes | Yes | **ACTIVE** |
| `prompts` | Prompt templates | 4 | 4.5 | Yes | Yes | Yes | Yes | Yes | Yes | **ACTIVE** |
| `roadmaps` | Roadmap generator data | 2 | 3.0 | Yes | Yes | Yes | Yes | Yes | Yes | **ACTIVE** |
| `schemas` | Validation schemas | 6 | 11.9 | Yes | Yes | Yes | Yes | Yes | Yes | **ACTIVE** |
| `scripts` | Automation & migration scripts | 30 | 188.4 | Yes | No | No | No | No | No | **ACTIVE** (Dev/Ops) |
| `src` | Modern modular backend source | 80 | 588.6 | Yes | Yes | Yes | Yes | Yes | Yes | **ACTIVE** |
| `supabase` | Supabase migrations & Edge functions | 68 | 448.9 | Yes | Yes | Yes | Yes | Yes | Yes | **ACTIVE** |
| `tests` | Unit & integration tests | 2 | 6.0 | Yes | No | No | No | Yes | No | **ACTIVE** |
| `tools` | Helper utilities | 1 | 1.6 | Yes | No | No | No | No | No | **ACTIVE** (Dev) |

---

## SECTION B: Agent Inventory

| File Path | Imports | Exports | Routes Using It | Other Agents Using It | Last Reachable Execution Path | Classification |
|---|---|---|---|---|---|---|
| `src/agents/contentEngine.js` | `aiRouter.js`, `notion.js` | `generateContent` | `/api/content` | None | Active API route | **KEEP** |
| `src/agents/gumroadPublisher.js` | `metaPublisher.js`, `supabase` | `publishToGumroad` | `/api/publish` | None | Active API route | **KEEP** |
| `src/agents/leadScorer.js` | `supabase` | `scoreLead` | `/api/quiz` | None | Quiz submission flow | **KEEP** |
| `src/agents/productFactory.js` | `aiRouter.js`, `notion.js` | `manufactureProduct` | `/api/product` | None | Product factory route | **KEEP** |
| `agents/*` (root folder) | Various legacy files | Various | None | None | Unreferenced legacy files | **ARCHIVE** |

---

## SECTION C: Duplicate Systems
1. **Python FastAPI (`/fastapi`) vs. Node.js Vercel Backend (`/api`, `/src`)**: The FastAPI folder is an unreferenced, standalone Python backend architecture that was replaced entirely by the Node.js Vercel serverless backend and Supabase Deno Edge Functions.
2. **Legacy `agents/` vs. Modern `src/agents/`**: Root `agents/` folder contains unimported script copies superseded by the modular `src/agents/` architecture.

---

## SECTION D: Legacy Systems
1. **`fastapi/`**: Unreferenced Python backend.
2. **`agents/`**: Root agent folder.
3. **`docs/`**: Outdated developer markdown docs.

---

## SECTION E: Orphaned Systems
1. **`.hermes/` & `cache/`**: Transient runtime caches.
2. **`supabase/.temp.retired-20261009/`**: Archived Supabase migration state.

---

## SECTION F: Safe Delete List
*None.* (Deleting any file from `src/`, `api/`, `lib/`, or `supabase/functions/` risks breaking active Vercel serverless routes or Supabase edge deployments).

---

## SECTION G: Archive List
1. `fastapi/`
2. `agents/`
3. `docs/`
4. `supabase/.temp.retired-20261009/`

---

## SECTION H: Required Production Files
- `api/index.js` (Main Vercel serverless entry point)
- `src/` (All core backend logic, routes, services, and agents)
- `lib/` (Publishers, API clients, and auth utilities)
- `ai/` (AI gateway and router)
- `supabase/functions/` (All active Deno edge functions)
- `package.json` & `vercel.json`

---

## SECTION I: Minimum Files Required To Run The Dashboard Correctly

If you wanted the absolute smallest possible backend that still runs the dashboard correctly, here is the exact minimal file tree:

```
digitallydefined-os-backend/
├── package.json
├── vercel.json
├── api/
│   └── index.js
├── src/
│   ├── config/
│   ├── routes/
│   ├── services/
│   └── agents/
├── ai/
└── lib/
```
*(All legacy folders (`fastapi/`, root `agents/`, `docs/`, `supabase/.temp.retired-*`) can be archived without affecting the dashboard or backend serverless routes.)*
