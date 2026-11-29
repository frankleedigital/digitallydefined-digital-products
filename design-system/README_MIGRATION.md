# DigitallyDefined Design System — Migration Guide

## Structure

```
design-system/
├── DD_DESIGN_TOKENS.json      # Master color, type, spacing, and component tokens
├── DD_COMPONENT_LIBRARY.css    # Production-ready CSS (all components)
├── DD_CANONICAL_TEMPLATE.html  # Reference HTML template (header → hero → tool → dashboard → workbook → CTA → footer)
├── migrate_digitallydefined.py # Migration utility (scan, backup, fix, report)
└── README_MIGRATION.md        # This file
```

## Installation

No installation required. The design system is a set of static files:

1. **Design Tokens** — `DD_DESIGN_TOKENS.json` is referenced by build tools (Vite, Tailwind, PostCSS) to enforce brand colors and spacing.
2. **Component Library** — `DD_COMPONENT_LIBRARY.css` is linked in every HTML file's `<head>`. All component classes derive from CSS custom properties in `:root`.
3. **Canonical Template** — `DD_CANONICAL_TEMPLATE.html` is the reference for building any new page. Copy it, replace the placeholder content, and you are on-brand.

## Workflow

### For New Pages
1. Copy `DD_CANONICAL_TEMPLATE.html` into your project.
2. Link the component CSS: `<link rel="stylesheet" href="../DD_COMPONENT_LIBRARY.css">`
3. Link Google Fonts (Inter + DM Sans).
4. Replace placeholder headings, labels, and metric values.
5. Use only the CSS classes defined in the component library (`.card`, `.btn--primary`, `.widget`, `.metric-block`, etc.).
6. **Never** add inline `border-radius`, `box-shadow`, `backdrop-filter`, or gradients.
7. **Never** use colors outside the 6-token palette.

### For Existing Pages (Migration)
See the migration process below.

### For React / Vite Components
Import the CSS tokens file and reference CSS custom properties:
```css
/* Import once at the app root */
@import '../design-system/DD_COMPONENT_LIBRARY.css';
```
Use `var(--dd-orange)`, `var(--dd-aqua)`, `var(--dd-card-bg)`, etc. instead of raw hex values.

## Migration Process

### Step 1: Dry Run (Safe)
```bash
python design-system/migrate_digitallydefined.py ./shelf/html-tools/ --dry-run
```
This scans every HTML file, reports what would change, and writes a CSV report. No files are modified.

### Step 2: Live Migration
```bash
python design-system/migrate_digitallydefined.py ./shelf/html-tools/
```
This:
1. Creates a timestamped `.html.bak` backup for every file in `backups/`.
2. Replaces off-brand colors with DD palette tokens.
3. Replaces non-DD fonts with Inter/DM Sans.
4. Strips `box-shadow`, `border-radius`, `backdrop-filter`, gradients, and text shadows.
5. Injects the migration marker comment `/* DD-MIGRATED:1.0.0 */` so re-runs skip the file.
6. Writes `migration_report.csv` with before/after hashes and change counts.

### Step 3: Verify
Open each migrated file in a browser. Confirm:
- [ ] All corners are square (0px radius)
- [ ] No visible shadows or glows
- [ ] Colors match the 6-token palette
- [ ] Headings are Inter Bold UPPERCASE
- [ ] Body text is DM Sans
- [ ] The DD wordmark (DIGITALLY + DEFINED italic orange) renders correctly

### Step 4: Commit
```bash
git add shelf/
git commit -m "feat(brand): migrate all HTML tools to DigitallyDefined design system v1.0.0"
git push
```

## Rollback

Every migrated file has a `.html.bak` backup in the `backups/` directory:

```bash
# Restore a single file
cp backups/freedom_number_calculator_20261129_143022.html.bak shelf/html-tools/01_calculators/freedom_number_calculator.html

# Restore all (requires matching timestamps)
for f in backups/*.html.bak; do
  basename "$f" .html.bak | sed 's/_[0-9]*$//' > /dev/null  # (manual mapping)
done
```

Or simply:
```bash
git checkout HEAD~1 -- shelf/
```
to revert the entire migration commit.

## Customization

### Adding a New Color Token
1. Add the color to `DD_DESIGN_TOKENS.json` → `colors` object.
2. Add the corresponding CSS variable to `:root` in `DD_COMPONENT_LIBRARY.css`.
3. Add a color role to `colorRoles` if it maps to a specific use case.

### Changing the Spacing Scale
1. Update the `spacing` object in `DD_DESIGN_TOKENS.json`.
2. Update the corresponding `--dd-space-*` CSS variables in `:root`.

### Adding a New Component
1. Define the component CSS in `DD_COMPONENT_LIBRARY.css` using BEM naming (`component--modifier`).
2. Add a token entry to `DD_DESIGN_TOKENS.json` if the component has configurable properties.
3. Add a usage example to `DD_CANONICAL_TEMPLATE.html`.

## Maintenance

- **Versioning**: The migration marker is `/* DD-MIGRATED:1.0.0 */`. Bump the version when the design system changes materially. Re-run the migration with the new version to update all files.
- **Token Drift**: Run a periodic audit to ensure no HTML file introduces off-palette colors or non-DD fonts. The migration script will catch these on re-run (after removing the marker).
- **Browser Support**: The component library uses standard CSS custom properties and grid layout. No build step required. Works in all modern browsers (Chrome 80+, Firefox 75+, Safari 14+, Edge 80+).

## Brand Quick Reference

| Token | Hex | Role |
|-------|-----|------|
| DD Aqua | `#47B7D4` | Info, trust, navigation, links, secondary CTA |
| DD Orange | `#F18B25` | Primary CTA, action buttons, revenue, metrics |
| DD Deep Red | `#C20F0A` | Critical warnings, financial loss, errors ONLY |
| Canvas | `#FFF9FC` | Page background |
| Card | `#FFFFFF` | Card/widget backgrounds |
| Ink | `#111111` | All text, borders |

**Rules:**
- Square corners only. No exceptions.
- No shadows. No glow. No glass. No gradients.
- Flat 2D icons only. No skeuomorphism.
- Headings: Inter Bold UPPERCASE.
- Body: DM Sans 400/500.
- Numbers: Inter SemiBold 600.
- Deep Red is reserved for critical warnings. Never decorative.

---
*DigitallyDefined Design System v1.0.0 — Generated 2026-11-29*
