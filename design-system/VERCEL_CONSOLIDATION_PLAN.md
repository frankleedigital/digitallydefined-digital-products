# VERCEL FUNCTION CONSOLIDATION REPORT & REDUCTION PLAN
**Goal:** Reduce Vercel serverless functions from 13 down to exactly **1** (`api/index.js`), solving the Vercel Hobby tier function limit error permanently while maintaining 100% backward compatibility with the React dashboard.

---

## `/api/` File-by-File Consolidation Map

| Path in `/api/` | Purpose | Active Usage | Route Count | Can Merge into `api/index.js`? | Target Action Name in `api/index.js` |
|---|---|---|---|---|---|
| `api/index.js` | Unified dispatch gateway | High (handles 95% of dashboard actions) | Multi-action | **YES** (Already the core router) | *(Main Dispatcher)* |
| `api/active-model/index.js` | Returns active AI model state | Medium (AI panel) | 1 | **YES** | `ai.active-model` |
| `api/business-partner/index.js` | AI Business Partner chat handler | High (Command tab) | 1 | **YES** | `business.partner` (already mirrored) |
| `api/cron-kb.js` | Scheduled KB sync | Low (Vercel Cron) | 1 | **YES** | `cron.kb` |
| `api/cron-social.js` | Scheduled social publisher cron | Low (Vercel Cron) | 1 | **YES** | `cron.social` |
| `api/fastapi/[[...path]]/index.js` | Proxy to FastAPI microservices | Low / Legacy | 1+ | **YES** | `fastapi.*` (already proxied) |
| `api/gumroad-webhook.js` | Direct Gumroad sale receiver | High (Sales automation) | 1 | **YES** | `webhook.gumroad` |
| `api/health.js` | Health check endpoint | Low | 1 | **YES** | `status` (already exists) |
| `api/hermes-mcp.js` | Hermes MCP tool bridge | Low | 1 | **YES** | `hermes.mcp` |
| `api/intelligence/index.js` | Business intelligence summary | Medium | 1 | **YES** | `intelligence` (already exists) |
| `api/models/index.js` | Lists available AI models | Medium | 1 | **YES** | `ai.models` |
| `api/quiz/index.js` | Quiz submission endpoint | High (Public funnel) | 1 | **YES** | `quiz.submit` (already exists) |
| `api/set-model/index.js` | Changes active AI model | Medium | 1 | **YES** | `ai.set-model` |

---

## Migration Plan: 13 to 1 Vercel Functions

### Phase 1: Route Absorption into `api/index.js`
Every satellite folder and file under `/api/` will be converted into an action handler inside `api/index.js` (or delegated to `src/routes/`). 
- Example: `api/active-model/index.js` logic moves to `if (action === 'ai.active-model') { ... }` inside `api/index.js`.
- Example: `api/gumroad-webhook.js` logic moves to `if (action === 'webhook.gumroad') { ... }` inside `api/index.js`.

### Phase 2: Physical File Deletion from `/api/`
Once absorbed into `api/index.js`, delete the following physical directories and files:
- `api/active-model/`
- `api/business-partner/`
- `api/cron-kb.js`
- `api/cron-social.js`
- `api/fastapi/`
- `api/gumroad-webhook.js`
- `api/health.js`
- `api/hermes-mcp.js`
- `api/intelligence/`
- `api/models/`
- `api/quiz/`
- `api/set-model/`

### Phase 3: Vercel Rewrites Configuration (`vercel.json`)
Configure Vercel rewrites so any webhook or cron path maps correctly to the single serverless function:
```json
{
  "rewrites": [
    { "source": "/api/(.*)", "destination": "/api/index.js" }
  ]
}
```

### Result:
- **Total Vercel Functions:** Exactly **1** (`api/index.js`).
- **Hobby Tier Limit Status:** Fully compliant (1 / 12 functions used).
- **Dashboard & Webhooks:** 100% operational with zero broken links.
