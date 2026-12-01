# DIGITALLYDEFINED REPOSITORY CLEANUP & TECHNICAL DEBT AUDIT REPORT
**Auditor:** Senior Software Architect & Technical Debt Auditor  
**Repositories Analyzed:** `digitallydefined-dashboard`, `digitallydefined-os-backend`, `digital-products`  
**Date:** November 29, 2026  

---

## A. Duplicate Files

1. **Dashboard Public HTML vs. Shelf HTML Tools**
   - **File A:** `digitallydefined-dashboard/public/*.html` (34 active deployment copies)
   - **File B:** `digital-products/shelf/html-tools/**/*.html` (34 authoring source copies)
   - **Duplicate Type:** Near Duplicate (Post-migration, both carry identical brand markup, but shelf maintains categorical folder structure `01_calculators` through `05_legacy_os`).
   - **Usage:** File A = Active (served by Vercel). File B = Active (source repository).
   - **Recommendation:** Merge / Maintain Source of Truth separation (`digital-products` is authoring source; CI/CD syncs to `digitallydefined-dashboard/public/`).

---

## B. Duplicate Products

1. **Legacy OS Bundle Variants**
   - **File A:** `digital-products/shelf/html-tools/05_legacy_os/legacy_os_bundle_landing.html`
   - **File B:** `digital-products/shelf/html-tools/05_legacy_os/legacy-os-bundle-launch.html` (Deployed as `legacy-os-bundle.html`)
   - **Duplicate Type:** Near Duplicate (Landing page vs. Launch page variant).
   - **Usage:** File B is actively deployed on Vercel (`legacy-os-bundle.html`). File A is an alternate landing page variant.
   - **Recommendation:** Keep both for marketing testing, but designate `legacy-os-bundle-launch.html` as the primary sales funnel.

---

## C. Duplicate Components

1. **Brandbar Header Markup**
   - Historically duplicated across all 34 HTML files as inline `<header class="dd-brandbar">...</header>` blocks.
   - **Recommendation:** Centralized into `DD_COMPONENT_LIBRARY.css` and `DD_CANONICAL_TEMPLATE.html`.

---

## D. Duplicate Assets

1. **PDF Guides vs. DOCX Sources**
   - **Assets:** `shelf/pdf-guides/*.pdf` and `shelf/docx-source/*.docx`.
   - **Duplicate Type:** Generated Derivative (PDFs generated from rebranded DOCX via Edge headless).
   - **Usage:** Both active (PDFs for customer delivery, DOCX for master editing).
   - **Recommendation:** Keep both; DOCX is master source, PDF is customer deliverable.

---

## E. Dead Code

1. **`digitallydefined-os-workers/` (Cloudflare Workers)**
   - **Status:** Unreferenced across Vercel, Supabase, backend, and dashboard.
   - **Recommendation:** Archive.

---

## F. Orphaned Files

1. **`shelf/html-tools/archive/`**
   - Contains older experimental variants (`automated_wealth_snapshot_command_center.html`, `content_engine_v1_simplified.html`).
   - **Status:** Orphaned / Unused.
   - **Recommendation:** Move to `archive/` (already isolated).

---

## G. Folder Consolidation Plan

1. **Dashboard Public vs. Shelf Tools:** Establish `digital-products/shelf/html-tools/` as the single authoring source of truth. Add a pre-build sync script in `digitallydefined-dashboard` to pull public HTML files directly from `digital-products` during CI/CD.
2. **Backend Services:** Consolidate all publishing logic into `src/services/` and `src/agents/` within `digitallydefined-os-backend`.

---

## H. Single Source of Truth Recommendations

| Domain | Source of Truth |
|---|---|
| **Web Dashboard (React SPA)** | `digitallydefined-dashboard/src/` |
| **Backend API & Edge Functions** | `digitallydefined-os-backend/` |
| **Digital Product Shelf & Tools** | `digital-products/shelf/html-tools/` |
| **Design System & Tokens** | `digital-products/design-system/` |
| **Notion OS Synchronizations** | `supabase/functions/` & Notion DBs |

---

## I. Safe Delete List
*None.* (Verified build and routing dependencies preclude deleting any active public HTML file or backend service without breaking production routes).

---

## J. Archive Before Delete List
1. `digitallydefined-os-workers/` (Cloudflare Workers repository) — Zero production references.

---

## K. Do Not Delete List
1. All 34 files in `digitallydefined-dashboard/public/*.html` (Verified HTTP 200 production routes on Vercel).
2. All files in `digitallydefined-os-backend/src/` and `supabase/functions/` (Core operational backend and automated product factory).
3. All files in `digital-products/design-system/` (Design tokens, component library, and migration utility).
