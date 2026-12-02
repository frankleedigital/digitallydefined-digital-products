# AI BUSINESS PARTNER FAILURE AUDIT REPORT

## Working Endpoints
- `POST https://digitallydefined-os-backend.vercel.app/api` with `{"action": "business.partner", "message": "..."}` returns HTTP 200 OK.
- `GET https://digitallydefined-os-backend.vercel.app/api/health` returns `{"status": "ok"}`.

---

## Failing Endpoints
- `/api/models` (GET / POST) -> HTTP 404 Not Found
- `/api/active-model` (GET / POST) -> HTTP 404 Not Found
- `/api/set-model` (POST) -> HTTP 404 Not Found

---

## Error Responses
- `404 Not Found` (Vercel serverless function route missing).
- Resulting in dashboard error: `"Could not switch to auto/coding:free: Cannot reach backend"` because the dashboard expects direct REST endpoints or dispatcher actions for model listing and switching (`models`, `active-model`, `set-model`).

---

## Required Fix
In `digitallydefined-os-backend/api/index.js`, add support for actions `models`, `active-model`, and `set-model` inside `ALLOWED_ACTIONS` and the action handler switch block:

1. **`models` action:**
   Returns available model groups for the dropdown.
2. **`active-model` action:**
   Returns the currently active model.
3. **`set-model` action:**
   Persists and returns the newly selected model.
