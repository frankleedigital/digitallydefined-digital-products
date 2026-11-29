#!/usr/bin/env python3
"""
DigitallyDefined Brand Migration Utility
=======================================
Scans a folder recursively for HTML files, applies DigitallyDefined
brand compliance (colors, typography, borders, shadows), creates
backups, and generates a migration report.

Usage:
    python migrate_digitallydefined.py <target_folder> [--dry-run] [--report report.csv]

Options:
    target_folder    Path to the directory containing HTML files
    --dry-run        Scan and report without modifying files
    --report PATH    Output path for migration_report.csv (default: migration_report.csv)
"""

import os
import re
import csv
import shutil
import sys
import hashlib
from datetime import datetime
from pathlib import Path

# ============================================================
# CONFIGURATION
# ============================================================

# Brand color mapping: off-brand hex -> on-brand hex
COLOR_MAP = {
    # Blues
    "#3B82F6": "#47B7D4",  # Tailwind blue-500 -> DD Aqua
    "#2563EB": "#47B7D4",  # Tailwind blue-600 -> DD Aqua
    "#60A5FA": "#47B7D4",  # Tailwind blue-400 -> DD Aqua
    "#1D4ED8": "#47B7D4",  # Tailwind blue-700 -> DD Aqua
    "#47B7D4": "#47B7D4",  # Already DD Aqua
    "#0EA5E9": "#47B7D4",  # Tailwind sky-500 -> DD Aqua
    "#1155CC": "#47B7D4",  # Old brand blue -> DD Aqua

    # Oranges
    "#F59E0B": "#F18B25",  # Tailwind amber-500 -> DD Orange
    "#D97706": "#F18B25",  # Tailwind amber-600 -> DD Orange
    "#F18B25": "#F18B25",  # Already DD Orange
    "#FF8C42": "#F18B25",  # Warm orange -> DD Orange

    # Reds
    "#DC2626": "#C20F0A",  # Tailwind red-600 -> DD Deep Red
    "#EF4444": "#C20F0A",  # Tailwind red-500 -> DD Deep Red
    "#C20F0A": "#C20F0A",  # Already DD Deep Red

    # Greens -> DD Aqua (no green in palette; use aqua for positive)
    "#188038": "#47B7D4",  # Old success green -> DD Aqua
    "#22C55E": "#47B7D4",  # Tailwind green-500 -> DD Aqua
    "#16A34A": "#47B7D4",  # Tailwind green-600 -> DD Aqua
    "#2A9D5C": "#47B7D4",  # Old green -> DD Aqua
    "#059669": "#47B7D4",  # Tailwind emerald-600 -> DD Aqua

    # Neutrals
    "#1F1F1F": "#111111",  # Near-black -> DD Ink
    "#333333": "#111111",  # Dark gray -> DD Ink
    "#4B5563": "#111111",  # Tailwind gray-600 -> DD Ink
    "#374151": "#111111",  # Tailwind gray-700 -> DD Ink
    "#111827": "#111111",  # Tailwind gray-900 -> DD Ink
    "#111111": "#111111",  # Already DD Ink

    # Backgrounds
    "#F9FAFB": "#FFF9FC",  # Tailwind gray-50 -> DD Canvas
    "#F3F4F6": "#FFF9FC",  # Tailwind gray-100 -> DD Canvas
    "#F5F5F5": "#FFF9FC",  # Light gray -> DD Canvas
    "#FFF9FC": "#FFF9FC",  # Already DD Canvas
    "#FFFCF9": "#FFF9FC",  # Old cream -> DD Canvas
    "#FFFFFF": "#FFFFFF",  # White (keep)
}

# Font replacements
FONT_MAP = {
    "Arial": "DM Sans",
    "Arial, sans-serif": "'DM Sans', sans-serif",
    "Roboto": "'DM Sans', sans-serif",
    "Helvetica": "'DM Sans', sans-serif",
    "Helvetica Neue": "'DM Sans', sans-serif",
    "Calibri": "'DM Sans', sans-serif",
    "Segoe UI": "'DM Sans', sans-serif",
    "system-ui": "'DM Sans', sans-serif",
    "Inter": "Inter",  # Keep Inter for headings
    "DM Sans": "'DM Sans', sans-serif",
}

# Patterns to strip
PATTERNS_TO_STRIP = [
    (r'box-shadow:\s*[^;]+;?', 'box-shadow:none'),     # Remove all shadows
    (r'border-radius:\s*[^\s;]+', 'border-radius:0px'),  # Force square corners
    (r'border-radius:\s*\d+', 'border-radius:0px'),
    (r'box-shadow\s*:\s*[^;{}]+', 'box-shadow:none'),
    (r'-webkit-box-shadow:\s*[^;]+;?', ''),             # Remove webkit shadows
    (r'text-shadow:\s*[^;]+;?', ''),                    # Remove text shadows
    (r'backdrop-filter:\s*[^;]+;?', ''),                # Remove glass effects
    (r'filter:\s*blur\([^)]+\)', ''),                   # Remove blur filters
    (r'gradient\([^)]+\)', 'var(--dd-orange)'),         # Flatten gradients to solid
    (r'linear-gradient\([^)]+\)', 'var(--dd-orange)'),  # Flatten linear gradients
    (r'radial-gradient\([^)]+\)', 'var(--dd-orange)'),  # Flatten radial gradients
]

# Markers to detect already-migrated files
MIGRATION_MARKER = "/* DD-MIGRATED:1.0.0 */"


# ============================================================
# CORE FUNCTIONS
# ============================================================

def compute_file_hash(filepath: str) -> str:
    """Compute SHA256 hash of a file."""
    h = hashlib.sha256()
    with open(filepath, "rb") as f:
        h.update(f.read())
    return h.hexdigest()[:12]


def create_backup(filepath: str, backup_dir: str) -> str:
    """Create a timestamped backup of a file."""
    os.makedirs(backup_dir, exist_ok=True)
    name = Path(filepath).stem
    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
    backup_path = os.path.join(backup_dir, f"{name}_{ts}.html.bak")
    shutil.copy2(filepath, backup_path)
    return backup_path


def replace_colors(content: str) -> tuple:
    """Replace off-brand colors with DD palette. Returns (new_content, replacements_made)."""
    count = 0
    for old_color, new_color in COLOR_MAP.items():
        if old_color == new_color:
            continue
        pattern = re.compile(re.escape(old_color), re.IGNORECASE)
        matches = pattern.findall(content)
        if matches:
            content = pattern.sub(new_color, content)
            count += len(matches)
    return content, count


def replace_fonts(content: str) -> tuple:
    """Replace non-DD fonts with DM Sans / Inter. Returns (new_content, replacements_made)."""
    count = 0
    for old_font, new_font in FONT_MAP.items():
        if old_font == new_font:
            continue
        # Only replace in font-family contexts
        pattern = re.compile(
            rf"font-family\s*:\s*[^;}}]*{re.escape(old_font)}[^;}}]*",
            re.IGNORECASE
        )
        matches = pattern.findall(content)
        if matches:
            content = pattern.sub(
                lambda m: m.group(0).replace(old_font, new_font),
                content
            )
            count += len(matches)
    return content, count


def strip_non_brand(content: str) -> tuple:
    """Remove shadows, border-radius, gradients, glass effects. Returns (new_content, patterns_stripped)."""
    count = 0
    for pattern, replacement in PATTERNS_TO_STRIP:
        compiled = re.compile(pattern, re.IGNORECASE)
        matches = compiled.findall(content)
        if matches:
            content = compiled.sub(replacement, content)
            count += len(matches)
    return content, count


def inject_component_library(content: str, css_path: str) -> bool:
    """Inject the DD component library link into <head> if not present."""
    if "DD_COMPONENT_LIBRARY.css" in content:
        return False
    injection = f'\n  <link rel="stylesheet" href="{css_path}">\n'
    content = re.sub(
        r"(<head[^>]*>)",
        lambda m: m.group(1) + injection,
        content,
        flags=re.IGNORECASE
    )
    return True


def mark_migrated(content: str) -> str:
    """Add migration marker inside <head>, not at file top."""
    marker_css = "/* DD-MIGRATED:1.0.0 */"
    marker_html = "<!-- DD-MIGRATED:1.0.0 -->"
    if "DD-MIGRATED" in content:
        # Remove any marker at the very top (pre-DOCTYPE)
        content = content.replace(marker_css + chr(10), "", 1)
        content = content.replace(marker_css + chr(13) + chr(10), "", 1)
        if content.startswith(marker_css):
            content = content[len(marker_css):].lstrip(chr(10))
        return content
    # Inject marker inside <head> instead of at file top
    if "<head" in content.lower():
        content = re.sub(r"(<head[^>]*>)", r"\1\n  " + marker_html, content, flags=re.IGNORECASE)
    else:
        content = marker_html + chr(10) + content
    return content

def process_file(filepath: str, backup_dir: str, dry_run: bool = False) -> dict:
    """Process a single HTML file through the migration pipeline."""
    result = {
        "file": filepath,
        "status": "skipped",
        "reason": "",
        "backup": "",
        "color_replacements": 0,
        "font_replacements": 0,
        "patterns_stripped": 0,
        "hash_before": "",
        "hash_after": "",
    }

    with open(filepath, "r", encoding="utf-8") as f:
        original = f.read()

    result["hash_before"] = hashlib.sha256(original.encode()).hexdigest()[:12]

    # Skip already-migrated files
    if MIGRATION_MARKER in original:
        result["status"] = "skipped"
        result["reason"] = "already migrated"
        return result

    content = original

    # Step 1: Replace colors
    content, color_count = replace_colors(content)
    result["color_replacements"] = color_count

    # Step 2: Replace fonts
    content, font_count = replace_fonts(content)
    result["font_replacements"] = font_count

    # Step 3: Strip non-brand patterns (shadows, border-radius, gradients, glass)
    content, strip_count = strip_non_brand(content)
    result["patterns_stripped"] = strip_count

    # Step 4: Mark as migrated
    content = mark_migrated(content)

    total_changes = color_count + font_count + strip_count

    if total_changes == 0:
        result["status"] = "skipped"
        result["reason"] = "no changes needed"
        return result

    if dry_run:
        result["status"] = "dry_run"
        result["reason"] = f"{total_changes} changes would be made"
        return result

    # Create backup
    backup_path = create_backup(filepath, backup_dir)
    result["backup"] = backup_path

    # Write migrated content
    with open(filepath, "w", encoding="utf-8") as f:
        f.write(content)

    result["status"] = "migrated"
    result["reason"] = f"{total_changes} changes applied"
    result["hash_after"] = hashlib.sha256(content.encode()).hexdigest()[:12]

    return result


def scan_folder(target: str) -> list:
    """Find all HTML files in a directory recursively."""
    html_files = []
    for root, dirs, files in os.walk(target):
        # Skip backup directories
        dirs[:] = [d for d in dirs if d != "backups"]
        for f in files:
            if f.lower().endswith(".html"):
                html_files.append(os.path.join(root, f))
    return sorted(html_files)


def write_report(results: list, report_path: str):
    """Write CSV migration report."""
    with open(report_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow([
            "File", "Status", "Reason",
            "Color Replacements", "Font Replacements", "Patterns Stripped",
            "Hash Before", "Hash After", "Backup"
        ])
        for r in results:
            writer.writerow([
                r["file"], r["status"], r["reason"],
                r["color_replacements"], r["font_replacements"], r["patterns_stripped"],
                r["hash_before"], r["hash_after"], r["backup"]
            ])
    print(f"\nReport written to: {report_path}")


# ============================================================
# MAIN
# ============================================================

def main():
    if len(sys.argv) < 2:
        print("Usage: python migrate_digitallydefined.py <target_folder> [--dry-run] [--report path]")
        sys.exit(1)

    target = sys.argv[1]
    dry_run = "--dry-run" in sys.argv
    report_path = "migration_report.csv"
    if "--report" in sys.argv:
        idx = sys.argv.index("--report")
        if idx + 1 < len(sys.argv):
            report_path = sys.argv[idx + 1]

    if not os.path.isdir(target):
        print(f"Error: '{target}' is not a valid directory.")
        sys.exit(1)

    backup_dir = os.path.join(target, "backups")

    print(f"{'='*60}")
    print(f"  DIGITALLYDEFINED BRAND MIGRATION")
    print(f"  Target: {target}")
    print(f"  Mode:   {'DRY RUN' if dry_run else 'LIVE'}")
    print(f"  Date:   {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"{'='*60}\n")

    html_files = scan_folder(target)
    print(f"Found {len(html_files)} HTML files.\n")

    results = []
    for i, filepath in enumerate(html_files, 1):
        rel = os.path.relpath(filepath, target)
        print(f"[{i:2d}/{len(html_files)}] {rel}", end="")
        result = process_file(filepath, backup_dir, dry_run=dry_run)
        results.append(result)
        print(f" -> {result['status']} ({result['reason']})")

    # Summary
    migrated = sum(1 for r in results if r["status"] == "migrated")
    skipped = sum(1 for r in results if r["status"] == "skipped")
    dry = sum(1 for r in results if r["status"] == "dry_run")

    print(f"\n{'='*60}")
    print(f"  SUMMARY")
    print(f"  Migrated:  {migrated}")
    print(f"  Skipped:   {skipped}")
    if dry_run:
        print(f"  Dry run:   {dry}")
    print(f"{'='*60}")

    write_report(results, report_path)

    if not dry_run and migrated > 0:
        print(f"\nBackups stored in: {backup_dir}")
        print("To rollback: restore any .html.bak file over the migrated file.")


if __name__ == "__main__":
    main()
