# PRODUCT REQUIREMENTS DOCUMENT (PRD)
# DigitallyDefined Operating System (DD-OS) Dashboard Overhaul

**Version:** 3.0.0  
**Target Audience:** Gen X Women, Digital Real Estate Builders, Solopreneurs  
**Design System:** Flat Soft Brutalism (0px border-radius, 1px solid `#111111` borders, `#FFFCF9` canvas, `#FFFFFF` pure white cards, `#F18B25` Orange accents, `#47B7D4` Aqua accents, Inter uppercase headings, DM Sans body copy)  
**Core Architectural Mandate:** *Operating System FIRST.* The AI Business Partner enhances the OS; the dashboard must remain 100% fully functional without it. No chat-first walls. Direct access to tools, agents, assets, and workflows.

---

## 1. Executive Summary & Vision
The DigitallyDefined OS Dashboard is the premier command center for building and scaling **faceless digital real estate**. Unlike bloated SaaS platforms wrapped in skeuomorphic gradients and rounded cards, DD-OS is built on strict Flat Soft Brutalism—prioritizing data density, speed, zero friction, and absolute energy sovereignty for users.

This PRD outlines the complete architectural overhaul of `digitallydefined-dashboard` and its tight coupling with `digitallydefined-os-backend`, unifying all 5 Specialist AI Agents, 34 shelf HTML tools, Gumroad revenue intelligence, Notion OS syncs, and social automation pipelines into a single cohesive operating system.

---

## 2. Core Architectural Pillars
1. **OS First, Chat Second:** The COMMAND tab hosts the AI Business Partner orchestrator, but every tool, calculator, agent, asset, and workflow is directly browseable and executable via dedicated tabs without ever opening a chat prompt.
2. **Strict Flat Soft Brutalism:** 0px radius, 1px solid black borders, pure white cards (`#FFFFFF`), solid flat accent fills (`#F18B25` and `#47B7D4`), and standard wordmark branding (`DIGITALLY<em style="color:#F18B25;font-style:italic">DEFINED</em>`).
3. **Zero-Friction Client-Side Value:** Core calculators and wealth planners run instantly and 100% client-side in the browser. AI generation tools feature graceful **BYOK (Bring Your Own Key)** support for Gemini/OpenAI so users retain privacy and zero server costs.
4. **Real-Time Revenue Intelligence:** Direct Gumroad webhook integration logging sales instantly to Supabase, Notion, and Slack.

---

## 3. Navigation & Tab Structure (`App.jsx` / `DashboardPage.jsx`)

The DD-OS navigation is structured into 6 primary command groups corresponding to the product architecture:

| Tab Group | Tab Name | Description | Key Components / Pages |
|---|---|---|---|
| **01. Command** | Command Hub | AI Business Partner Orchestrator, system status, morning brief, active agent tasks. | `AssistantPage.jsx`, `AntigravityPage.jsx` |
| **02. Agent Hub** | Agent Hub | Browse and launch the 5 Specialist AI Agents (Discovery, Creation, Content, Real Estate, Financial Resilience). | `AgentHub.jsx`, `BrandSupervisorTab.jsx` |
| **03. Digital Real Estate** | Product Shelf & Store | Access all 34 browser tools, calculators, playbooks, and the Legacy OS Bundle storefront. | `StorePage.jsx`, `ProductsTab.jsx`, `LegacyOSPage.jsx` |
| **04. Financial Resilience** | Wealth Center | Unfiltered balance sheet, freedom number calculator, sinking funds, Gumroad revenue intelligence. | `WealthCenter.jsx`, `FinancialHubPage.jsx`, `AffiliateFlipperTab.jsx` |
| **05. Content & Growth** | Content Engine | Social publishing queue, AI prompt powerhouse, PLR rebranding tool, Make.com / Meta / Threads automation. | `GrowthTab.jsx`, `AutomationsPage.jsx`, `IntelligencePage.jsx` |
| **06. System & Settings** | OS Settings & Notion | Notion OS 2-way sync status, API integrations, Vercel deployments, BYOK model configuration. | `NotionTab.jsx`, `IntegrationsTab.jsx`, `OnboardingPage.jsx` |

---

## 4. Feature Specifications & Requirements

### F-01: The Agent Hub
- **Requirement:** Display all 5 Specialist AI Agents grouped by function.
- **Action:** Clicking any agent opens its live control panel, view logs, trigger autonomous tasks, or inspect Notion database syncs.

### F-02: Digital Product Shelf & Browser Tools
- **Requirement:** Serve all 34 migrated HTML tools directly inside the dashboard or via clean static routes (`/10x-roi-calculator.html`, `/freedom-number-calculator.html`, etc.).
- **Design:** Uniform 1px-framed brandbar header (`DIGITALLY<em style="color:#F18B25;font-style:italic">DEFINED</em>`), square cards, zero shadows.

### F-03: Gumroad Revenue Intelligence Hub
- **Requirement:** Real-time revenue tracking powered by `/api/gumroad-webhook` and Supabase `gumroad_sales`.
- **Metrics Tracked:** Revenue Today, This Week, This Month, This Year, AOV, Refund Rate, Repeat Customer Rate, and Product Performance Rankings.

### F-04: AI Model Gateway & BYOK
- **Requirement:** Support local OmniRoute, direct Gemini API keys, and user-supplied BYOK keys stored securely in browser local storage or session state.

### F-05: Notion OS 2-Way Sync
- **Requirement:** Real-time synchronization between dashboard state and the 6 core Notion databases (Ideas, Content, Automations, Command Center, Digital Assets, Money).

---

## 5. Technical Stack & Deployment Pipeline
- **Frontend:** React SPA (Vite) styled with Tailwind CSS + custom Flat Soft Brutalism CSS (`DD_COMPONENT_LIBRARY.css`).
- **Backend:** Node.js Serverless API (`digitallydefined-os-backend` via Vercel single-function router) + Supabase Deno Edge Functions & `pg_cron`.
- **Hosting & Domains:** Vercel (`dashboard.digitallydefined.agency`, `digitallydefined.store`, `legacyos.digitallydefined.store`).
- **Version Control:** Monorepo architecture across `digitallydefined-dashboard`, `digitallydefined-os-backend`, and `digital-products`.
