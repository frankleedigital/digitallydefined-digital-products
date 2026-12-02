# DIGITALLYDEFINED BRAND SINGLE SOURCE OF TRUTH — FORENSIC AUDIT

**Role:** Senior Software Architect & Forensic Systems Analyst
**Scope:** digital-products/ · digitallydefined-dashboard/ · digitallydefined-os-backend/
**Objective:** Identify every brand/design-system artifact, flag duplicates, declare the authoritative file, and define the canonical design system. No new code — pure audit.

---

## EXECUTIVE FINDING

The inconsistency you are seeing in generated PDFs/tools comes from a **fragmented source of truth**. Brand styling is defined in **at least 6 independent locations** that have drifted apart on two critical values:

| Token | DD_DESIGN_TOKENS.json | brand/dd-brand.css | dashboard/src/config.js | dashboard/src/theme.js | Factory Studio UI |
|---|---|---|---|---|---|
| Canvas BG | `#FFF9FC` | `#FFFCF9` | `#FFFCF9` | `#FFFCF9` | `#FFF9FC` |
| Dark Red | `#C20F0A` | `#C20F0A` | `#8B1A0A` | `#8B1A0A` | `#C20F0A` |
| Orange | `#F18B25` ✅ | `#F18B25` ✅ | `#F18B25` ✅ | `#F18B25` ✅ | `#F18B25` ✅ |
| Aqua | `#47B7D4` ✅ | `#47B7D4` ✅ | `#47B7D4` ✅ | `#47B7D4` ✅ | `#47B7D4` ✅ |

Orange and Aqua are globally consistent. **Canvas background and Dark Red are NOT** — this is exactly why two "DigitallyDefined" assets can look subtly different.

---

## SECTION A — WHERE BRAND STYLING CURRENTLY EXISTS

### 1. digital-products/ (authoring + generation)
| File | Role | Status |
|---|---|---|
| `design-system/DD_DESIGN_TOKENS.json` | Master token spec (colors/type/spacing/border/elevation) | **Authoritative candidate** |
| `design-system/DD_COMPONENT_LIBRARY.css` | BEM component CSS (cards, buttons, widgets, calculators) | **Authoritative candidate** |
| `design-system/DD_CANONICAL_TEMPLATE.html` | Screen/tool/landing template | **Authoritative candidate** |
| `design-system/DD_PRINT_GUIDE_TEMPLATE.html` | Print/guide/workbook template | **Authoritative candidate** |
| `brand/dd-brand.css` | "Official Brand Standard v2.0" — a SECOND, competing token set with `!important` overrides + legacy alias vars | **CONFLICTING duplicate** |
| `scripts/apply_brand.py` | Inlines `brand/dd-brand.css` into every shelf HTML product | Driven by dd-brand.css |
| `scripts/brand_check.py` | Validator (APPROVED hex allowlist) | Enforces dd-brand.css palette |
| `scripts/normalize_headers.py` | Header normalization | |
| `shelf/TEMPLATE_CANONICAL.html` | Shelf copy of canonical template | **Duplicate of design-system template** |

### 2. brand-engine/ (root — used by PDF/Tool generators)
| File | Role |
|---|---|
| `tokenLoader.js` | Reads `digital-products/design-system/DD_DESIGN_TOKENS.json`; hard-locks `EXPECTED_VERSION = 1.0.0` |
| `htmlRenderer.js` | `brandHtml()` — inlines `DD_COMPONENT_LIBRARY.css` + tokens; sanitizes classes |
| `componentRegistry.js` | `APPROVED_CLASSES` whitelist (strips non-approved classes) |
| `templateSelector.js` | Maps target → `DD_CANONICAL_TEMPLATE.html` / `DD_PRINT_GUIDE_TEMPLATE.html` |
| `service.js` | `BrandEngineService` facade |

### 3. digitallydefined-dashboard/ (React SPA)
| File | Role |
|---|---|
| `src/config.js` | `aesthetic.tokens` + `aesthetic.rules` + a SEPARATE top-level `colors` block + `brand.logoText/nameLight/nameBold` | **Third independent token copy** |
| `src/configMerge.js` | Customer-override merge |
| `src/theme.js` | Builds `theme`/`brutalCard`/`brutalButton*` from config.js; **also hardcodes** `#FFFCF9`, `#8B1A0A` independently |
| `src/brand/dd-brand-tokens.js` | `ddBrand` object (imports theme.js) |
| `src/pages/BrandSupervisorTab.jsx` | Brand enforcement UI |

### 4. digitallydefined-os-backend/
| File | Role |
|---|---|
| `src/agents/brandSupervisor.js` | AI brand-enforcement agent; **hardcodes a "BRAND CONSTITUTION" prompt that lists both `#8B1A0A` AND `#C20F0A`** — internal contradiction |
| `agents/hermesBrandBuilder.js` | Legacy agent (root `agents/` is the archived folder) |

### 5. tools/ (generator + Factory Studio)
| File | Role |
|---|---|
| `tool-factory/ui/index.html` | **Factory Studio UI** — per your direction, the most accurate visual expression. Defines its OWN Tailwind palette (`dd-blue`, `dd-orange`, `dd-cream:#FFF9FC`, `dd-ink`) inline — a 5th token copy |
| `tool-factory/generators/*` | Emit inline brand HTML (1px frame wordmark) but do NOT import the brand-engine / DD_COMPONENT_LIBRARY.css consistently |
| `pdf-generator/src/*` | Uses `brand-engine/htmlRenderer.js` (the good path) |

---

## SECTION B — WHERE DUPLICATE BRAND DEFINITIONS EXIST

**Duplicate token definitions (4 competing color sources):**
1. `digital-products/design-system/DD_DESIGN_TOKENS.json`  (`#FFF9FC`, `#C20F0A`)
2. `digital-products/brand/dd-brand.css`                   (`#FFFCF9`, `#C20F0A`)
3. `digitallydefined-dashboard/src/config.js` + `theme.js`  (`#FFFCF9`, `#8B1A0A`)
4. `tools/tool-factory/ui/index.html` inline Tailwind theme (`#FFF9FC`, `#C20F0A`)

**Duplicate template definitions:**
5. `design-system/DD_CANONICAL_TEMPLATE.html`  vs  `shelf/TEMPLATE_CANONICAL.html`

**Duplicate wordmark/brandbar definitions (across every shelf tool):**
6. Inline `<header class="dd-brandbar">` + `dd-brandmark` repeated in ~34 shelf HTML files AND the `brand/dd-brand.css` `.dd-brandbar` rule AND `apply_brand.py` BRANDBAR constant.

**Duplicate enforcement logic:**
7. `scripts/apply_brand.py` (deterministic, inlines dd-brand.css)  vs  `brand-engine/htmlRenderer.js` (inlines DD_COMPONENT_LIBRARY.css)  vs  `backend/src/agents/brandSupervisor.js` (AI prompt). Three different enforcement engines that are NOT reading the same tokens.

---

## SECTION C — AUTHORITATIVE vs DEPRECATED

### ✅ DECLARE AUTHORITATIVE (the single source of truth)
1. **`digital-products/design-system/DD_DESIGN_TOKENS.json`** — the one machine-readable token spec. Everything else should be generated from it.
2. **`digital-products/design-system/DD_COMPONENT_LIBRARY.css`** — the one component stylesheet.
3. **`digital-products/design-system/DD_CANONICAL_TEMPLATE.html`** + **`DD_PRINT_GUIDE_TEMPLATE.html`** — the two templates (screen / print).
4. **`brand-engine/`** — the one rendering pipeline that all generators must route through.

### ⚠️ RECONCILE INTO THE ABOVE
- **`tools/tool-factory/ui/index.html`** — adopt its exact visual language (it is your north star), but *source its colors from the token spec* rather than inline Tailwind defaults. Fix the `#FFF9FC` vs `#FFFCF9` decision here.
- **`digitallydefined-dashboard/src/config.js` + `theme.js`** — replace the hand-written token literals with values generated from `DD_DESIGN_TOKENS.json`.

### ❌ DEPRECATE (remove or make generated)
- **`digital-products/brand/dd-brand.css`** — the "v2.0" competing token set with `!important` + legacy aliases. This is the primary source of drift. It should be **retired and regenerated from the token spec** (or its legacy-alias section kept only if shelf tools truly need it).
- **`digitallydefined-dashboard/src/config.js`** `aesthetic.tokens` + top-level `colors` block — duplicate literals; make them derive from the canonical JSON.
- **`digital-products/shelf/TEMPLATE_CANONICAL.html`** — duplicate of the design-system template; delete and point tooling at the canonical one.

---

## SECTION D — WHAT SHOULD BECOME THE CANONICAL DESIGN SYSTEM

**One file, machine-readable, owned by `digital-products/design-system/`:**

```
DD_DESIGN_TOKENS.json   ← THE single source of truth (colors, type, spacing, borders, elevations, wordmark spec, button/card specs)
        │
        ├──► DD_COMPONENT_LIBRARY.css   (generated / kept in sync from tokens)
        ├──► DD_CANONICAL_TEMPLATE.html (screen / tool / landing)
        ├──► DD_PRINT_GUIDE_TEMPLATE.html (guide / workbook / pdf)
        │
        ▼
brand-engine/  (tokenLoader reads the JSON; htmlRenderer inlines the CSS+template)
        │
        ├──► tools/pdf-generator   ✅ (already routes through brand-engine)
        ├──► tools/tool-factory    ⚠️ (generators emit inline HTML — must be re-pointed to brand-engine)
        │
        ▼
dashboard/src/config.js  ⚠️ (must be regenerated from the JSON, not hand-maintained)
dashboard/src/theme.js   ⚠️ (must be regenerated from the JSON)
```

**Decision required from you (blocks the unification):**
1. **Canvas background:** `#FFF9FC` (token spec + Factory Studio) **OR** `#FFFCF9` (dd-brand.css + dashboard)? → Pick one; I recommend `#FFF9FC` to match the Factory Studio you love.
2. **Critical/dark red:** `#C20F0A` (token spec) **OR** `#8B1A0A` (dashboard)? → I recommend `#C20F0A` per your brand bible.

---

## SECTION E — WHY GENERATED OUTPUT DOESN'T MATCH (ROOT CAUSE)

- **PDF path:** `pdf-generator → brand-engine/htmlRenderer.js → DD_COMPONENT_LIBRARY.css + DD_DESIGN_TOKENS.json` = consistent.
- **Tool path:** `tool-factory/generators → inline hand-written HTML (1px frame wordmark, Tailwind defaults, `#FFF9FC` inline)` = **bypasses the component library and token loader.** This is the drift.
- **Shelf HTML path:** `apply_brand.py → inlines brand/dd-brand.css` = uses the *other* token set (`#FFFCF9`).
- **Dashboard:** `config.js` hand-tokens (`#FFFCF9`, `#8B1A0A`).

**Conclusion:** Three generation engines (PDF, Tool, Shelf) plus the dashboard each pull from a *different* token file. The Tool Factory and dashboard are the two that disagree with the canonical JSON.

---

## SECTION F — RECOMMENDED UNIFICATION SEQUENCE (for your approval, not executed)

1. Resolve the 2 color decisions above.
2. Regenerate `DD_COMPONENT_LIBRARY.css` from `DD_DESIGN_TOKENS.json` (single source).
3. Retire `brand/dd-brand.css`; point `apply_brand.py` at the regenerated component CSS.
4. Rewrite `tool-factory/generators` to render through `brand-engine` (so tools inherit the component library + template).
5. Generate `dashboard/src/config.js` `aesthetic.tokens` + `theme.js` from the JSON.
6. Delete `shelf/TEMPLATE_CANONICAL.html`; keep only the design-system template.
7. Fix `backend/src/agents/brandSupervisor.js` prompt so it cites one red value only.

---

## SECTION G — QUICK REFERENCE: EVERY FILE CONTAINING BRAND DEFINITIONS

- **Tokens:** `DD_DESIGN_TOKENS.json`, `brand/dd-brand.css`, `dashboard/src/config.js`, `dashboard/src/theme.js`, `tool-factory/ui/index.html` (inline Tailwind)
- **Templates:** `DD_CANONICAL_TEMPLATE.html`, `DD_PRINT_GUIDE_TEMPLATE.html`, `shelf/TEMPLATE_CANONICAL.html`
- **Components:** `DD_COMPONENT_LIBRARY.css`, `brand-engine/componentRegistry.js`
- **Renderers:** `brand-engine/htmlRenderer.js`, `brand-engine/tokenLoader.js`, `brand-engine/templateSelector.js`
- **Enforcement:** `scripts/apply_brand.py`, `scripts/brand_check.py`, `backend/src/agents/brandSupervisor.js`
- **Generators:** `tools/pdf-generator/*`, `tools/tool-factory/generators/*`

*No new code written. Awaiting your two color decisions to proceed with the unification.*
