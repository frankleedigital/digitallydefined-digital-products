# DIGITALLYDEFINED-OS-BACKEND VERCEL VS. SUPABASE ARCHITECTURE AUDIT

## A. Vercel Function Inventory (13 Detected — Exceeds 12-Function Hobby Limit)
Vercel automatically treats every subdirectory/file inside the `/api/` directory as a distinct serverless function endpoint:

1. `api/active-model/index.js` — Active model state reader.
2. `api/business-partner/index.js` — AI Business Partner dedicated endpoint.
3. `api/cron-kb.js` — Scheduled Knowledge Base ingestion cron.
4. `api/cron-social.js` — Scheduled social media syndication cron.
5. `api/fastapi/[[...path]]/index.js` — Catch-all proxy for legacy FastAPI microservices.
6. `api/gumroad-webhook.js` — Direct Gumroad sale event webhook receiver.
7. `api/health.js` — System health check.
8. `api/hermes-mcp.js` — Hermes MCP bridge route.
9. `api/index.js` — **The Unified Dispatcher Core** (handles 95% of dashboard API requests, action routing, AI agents, Breevo, Notion, GA4).
10. `api/intelligence/index.js` — Business intelligence summary endpoint.
11. `api/models/index.js` — AI model discovery endpoint.
12. `api/quiz/index.js` — Dedicated quiz funnel submission route.
13. `api/set-model/index.js` — AI model switching endpoint.

---

## B. Supabase Edge Function Inventory (17 Detected)
Supabase hosts autonomous Deno edge functions for background processing, scheduled tasks, and webhook handling:
1. `analytics`
2. `content`
3. `followup`
4. `gumroad-webhook`
5. `hermes`
6. `notion-sync`
7. `notion-webhook`
8. `optimization-loop`
9. `optimization-loop-weekly`
10. `post-publisher`
11. `product-factory`
12. `product-intelligence`
13. `quiz-roadmap`
14. `quiz-submit`
15. `reputation`
16. `sellable`
17. `sync`

---

## C. Duplicate Implementations
1. **Gumroad Webhook Handler:** Implemented both as a Vercel serverless function (`api/gumroad-webhook.js`) and a Supabase Deno Edge Function (`supabase/functions/gumroad-webhook/`).
2. **Quiz Funnel Handling:** Implemented both in the Vercel unified dispatcher (`api/index.js` via `quiz.submit`) and as a Supabase Edge Function (`supabase/functions/quiz-submit/`).
3. **AI Business Partner / Hermes Agent:** Handled via `api/business-partner/index.js`, `api/index.js`, and `supabase/functions/hermes/`.

---

## D. Migration Opportunities
- Move cron automation endpoints (`api/cron-kb.js`, `api/cron-social.js`) into Supabase `pg_cron` / Deno edge functions.
- Consolidate all satellite `/api/*/index.js` subfolders into a single unified router or route them through `api/index.js` actions, reducing the directory count below the 12-function limit.

---

## E. Exact Reason Vercel Exceeds the 12-Function Hobby Limit
Vercel's serverless architecture counts **every distinct file or directory path under `/api/`** as an individual Serverless Function. With 13 entries in `/api/`, Vercel strictly rejects deployments on Hobby accounts with a limit of 12 functions.

---

## F. The Core Architectural Question:
> *Why is Vercel attempting to deploy these functions if Supabase Edge Functions are intended to be the primary backend?*

**Answer:**  
The repository historically evolved as a **hybrid architecture**:
1. **The React Dashboard SPA** (`digitallydefined-dashboard`) communicates with a central API endpoint (`https://dashboard.digitallydefined.agency/api` or `https://digitallydefined-os-backend.vercel.app/api`), expecting a traditional Node.js serverless REST router (`api/index.js`).
2. **Supabase Edge Functions** were introduced later as autonomous background workers (cron jobs, Notion syncs, webhook receivers) running in Deno. 

Because the React frontend was built around the Vercel Node backend contract (`api/index.js` action dispatching), Vercel remains required to host the frontend API gateway. However, because developers added satellite folders inside `/api/` over time (e.g., `/api/quiz/`, `/api/intelligence/`), Vercel began counting them individually, triggering the 13-function Hobby limit error.
