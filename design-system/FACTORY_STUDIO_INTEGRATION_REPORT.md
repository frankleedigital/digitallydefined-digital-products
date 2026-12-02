# FACTORY STUDIO INTEGRATION REPORT
**Objective:** Expose the existing AI Tool Factory & Product Factory inside `dashboard.digitallydefined.agency` so users can type natural language prompts and manufacture digital assets directly from the UI.

---

## 1. Required Routes (`digitallydefined-dashboard`)
Add a new view/route to the dashboard router (`App.jsx` or router configuration):
- **Route:** `/factory` or `/factory-studio`
- **Component:** `FactoryStudioPage.jsx`

---

## 2. Required React Pages (`digitallydefined-dashboard/src/pages/`)
Create `FactoryStudioPage.jsx` that wraps the core logic from `tools/tool-factory/ui/index.html`:
- **File Path:** `src/pages/FactoryStudioPage.jsx`
- **UI Elements:**
  - Flat Soft Brutalism card container (`background: #FFFFFF`, `border: 1px solid #111111`)
  - Text input for prompt (`"Create a retirement calculator"`)
  - Mode selector dropdown (`Single Tool` vs. `Full Product Bundle`)
  - Category selector dropdown (`Calculators`, `Wealth`, `Content`, `Playbooks`)
  - "Manufacture Digital Asset" submit button (`background: #F18B25`, uppercase Inter font)
  - Live terminal console output box (`background: #111111`, monospace font)

---

## 3. Required API Endpoints (`digitallydefined-os-backend/api/index.js`)
Add two action handlers to the unified Vercel backend dispatcher:
- **Action 1:** `factory.buildTool`
  - **Payload:** `{ prompt, category }`
  - **Execution:** Invokes `ToolFactory` / `AIToolFactory`
- **Action 2:** `factory.manufactureBundle`
  - **Payload:** `{ prompt }`
  - **Execution:** Invokes `ProductFactory`

---

## 4. Required Navigation Items (`digitallydefined-dashboard` Sidebar / Header)
Add a navigation link to the main dashboard navigation / tab list:
- **Label:** `Factory Studio`
- **Icon / Badge:** `AI` (DD Orange badge)
- **Target:** `/factory`

---

## 5. Required Backend Actions (`digitallydefined-os-backend/src/routes/` or `api/index.js`)
Register the actions in `ALLOWED_ACTIONS` inside `api/index.js`:
- `'factory.buildTool'`
- `'factory.manufactureBundle'`

---

## The Shortest Implementation Path

1. **Backend Route Wiring (`digitallydefined-os-backend/api/index.js`):**
   Add action handlers for `factory.buildTool` and `factory.manufactureBundle` that import and execute `aiToolFactory.js` and `productFactory.js`.
2. **Dashboard Page (`digitallydefined-dashboard/src/pages/FactoryStudioPage.jsx`):**
   Copy the HTML/JS from `tools/tool-factory/ui/index.html` into a React component that calls `rest('factory.buildTool', { method: 'POST', body: { prompt, category } })`.
3. **Navigation Link (`digitallydefined-dashboard`):**
   Add `<NavItem to="/factory" label="Factory Studio" />` to the sidebar/tabs.

This leverages 100% of the existing code built today with zero extra refactoring required.
