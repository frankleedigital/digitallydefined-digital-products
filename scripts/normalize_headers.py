#!/usr/bin/env python
"""
Normalize the single DigitallyDefined header lockup across HTML products.

    python scripts/normalize_headers.py            # rewrite files
    python scripts/normalize_headers.py --dry-run  # report only

What it does, per file (idempotent):
  1. Strips the stray `DIGITALLY<em ...>DEFINED</em>` markup out of every
     context where it is NOT meant to render as a logo — <title>, attributes
     (href / value / placeholder / mailto), JS strings, comments. That markup
     is what made titles, input defaults and links show raw code.
  2. Removes competing logo units from secondary headers: the "DD" monograms,
     icon-cluster logos, duplicate wordmarks and wordmark badges, so the page
     carries exactly ONE branded header.
  3. Rewrites the canonical brandbar lockup to one exact form:
         <header class="dd-brandbar" role="banner">
           <a class="dd-brandmark" ...1px black frame...>DIGITALLY<em>DEFINED</em></a>
           <span class="dd-brandbar-label">PRODUCT NAME</span>
         </header>
     inserted as the first element of <body> when a file has none.
  4. Drops duplicate role="banner" landmarks from non-canonical headers.
"""

from __future__ import annotations

import argparse
import html
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BRAND = "DIGITALLYDEFINED"
GENERIC_LABEL = "DIGITAL PRODUCT SUITE"

# The stray markup written by an earlier blind find/replace.
EM_WORDMARK = re.compile(r"DIGITALLY\s*<em[^>]*>DEFINED\.?\s*</em>", re.I)

CANON_OPEN = (
    '<a href="https://dashboard.digitallydefined.agency" class="dd-brandmark" '
    'style="border: 1px solid #111111; padding: 6px 10px; background: #FFFFFF; '
    'display: inline-block; text-decoration: none;">'
)
CANON_INNER = 'DIGITALLY<em style="color:#F18B25;font-style:italic">DEFINED</em>'

BRANDBAR_RE = re.compile(r'<header class="dd-brandbar".*?</header>', re.S)
BRANDMARK_RE = re.compile(
    r"<(?:a|span)\b[^>]*class=\"[^\"]*dd-brandmark[^\"]*\"[^>]*>.*?</(?:a|span)>", re.S
)
LABEL_RE = re.compile(r'(<span class="dd-brandbar-label">)[^<]*(</span>)')

# ── Competing logo units: (pattern, human label) ────────────────────────────
# Each pattern must match an OPENING tag; the whole balanced element is dropped.
REMOVALS: list[tuple[str, str]] = [
    # duplicate brand banner (DD monogram + wordmark + tagline strip)
    (r'<header[^>]*class="[^"]*dd-unified-topbar[^"]*"[^>]*>', "duplicate unified topbar"),
    # DD monograms
    (r'<div class="dd-unified-brand-mark">', "DD monogram"),
    (r'<div class="brand-mark">', "DD monogram"),
    # wordmark containers
    (r'<div class="dd-logo">', "duplicate wordmark (dd-logo)"),
    (r'<div class="dd-logo-wrap">', "icon-cluster logo"),
    (r'<div class="dd-topbar-brand">', "duplicate wordmark (topbar)"),
    # AI Agent bundle: orange icon-square logo + wordmark status badge
    (r'<div class="w-12 h-12 bg-dd-orange[^"]*">', "icon-square logo"),
    (r'<span class="badge badge-(?:pass|low)[^"]*">\s*DIGITALLY', "wordmark badge"),
]

# Split-span wordmark in the sticky nav (ai_product_manufacturing_system).
SPLIT_WORDMARK = re.compile(
    r'<span class="text-black font-extrabold">DIGITALLY</span>\s*'
    r'<span class="text-dd-orange font-black italic">DEFINED\.</span>'
)

# Eyebrow that leads with the wordmark: "DIGITALLYDEFINED // OPERATIONAL STANDARD"
EYEBROW_PREFIX = re.compile(rf"{BRAND}\s*//\s*", re.I)


def product_name(text: str) -> str:
    """Product name from <title>, with any leading brand token removed."""
    m = re.search(r"<title>(.*?)</title>", text, re.S | re.I)
    if not m:
        return ""
    title = html.unescape(re.sub(r"\s+", " ", m.group(1)).strip())
    title = re.sub(rf"^{BRAND}\s*[|·—–\-]?\s*", "", title, flags=re.I)
    for sep in ("|", "—", "–", " - "):
        if sep in title:
            title = title.split(sep)[0].strip()
            break
    title = re.sub(r"^[^A-Za-z0-9(\[]+", "", title)
    title = re.sub(r"\s*[|·]\s*$", "", title)
    title = title[:64].strip()
    return title if title and title.upper() != BRAND else ""


def drop_element(text: str, start: int, tag: str) -> str:
    """Remove the element whose opening tag starts at `start` (balanced)."""
    depth = 0
    for m in re.finditer(rf"<(/?)({tag})(?=[\s>])[^>]*>", text[start:], re.I):
        whole = m.group(0)
        if m.group(1) == "/":
            depth -= 1
            if depth == 0:
                return text[: start + m.start()] + text[start + m.end():]
        elif whole.rstrip().endswith("/>"):
            if depth == 0:
                return text[: start + m.start()] + text[start + m.end():]
        else:
            depth += 1
    return text  # unbalanced: leave alone


def remove_units(text: str, stats: dict) -> str:
    for pattern, label in REMOVALS:
        while True:
            m = re.search(pattern, text)
            if not m:
                break
            tag = re.match(r"<([A-Za-z][\w-]*)", m.group(0)).group(1)
            new = drop_element(text, m.start(), tag)
            if new == text:          # could not balance: fall back to regex
                new = text[: m.start()] + text[m.end():]
            text = new
            stats[label] = stats.get(label, 0) + 1
    text, n = SPLIT_WORDMARK.subn("", text)
    if n:
        stats["split wordmark"] = stats.get("split wordmark", 0) + n
    text, n = EYEBROW_PREFIX.subn("", text)
    if n:
        stats["wordmark eyebrow"] = stats.get("wordmark eyebrow", 0) + n
    return text


def canonical_bar(label: str) -> str:
    return (
        '<header class="dd-brandbar" role="banner">'
        f"{CANON_OPEN}{CANON_INNER}</a>"
        f'<span class="dd-brandbar-label">{html.escape(label, quote=False)}</span>'
        "</header>"
    )


def normalize(text: str) -> tuple[str, dict]:
    stats: dict[str, int] = {}

    # 1. markup out of every non-logo context
    text, n = EM_WORDMARK.subn(BRAND, text)
    if n:
        stats["markup stripped"] = n

    # 2. competing logo units out of secondary headers
    text = remove_units(text, stats)

    # 3. exactly one canonical brandbar
    label = product_name(text) or GENERIC_LABEL
    bars = list(BRANDBAR_RE.finditer(text))
    if not bars:
        m = re.search(r"<body[^>]*>", text, re.I)
        bar = "\n" + canonical_bar(label) + "\n"
        text = text[: m.end()] + bar + text[m.end():] if m else canonical_bar(label) + "\n" + text
        stats["brandbar inserted"] = 1
    else:
        # keep the first bar, drop any extras
        for extra in reversed(bars[1:]):
            text = text[: extra.start()] + text[extra.end():]
            stats["duplicate brandbar removed"] = stats.get("duplicate brandbar removed", 0) + 1
        first = bars[0]
        bar = (
            '<header class="dd-brandbar" role="banner">'
            f"{CANON_OPEN}{CANON_INNER}</a>"
            f'<span class="dd-brandbar-label">{html.escape(label, quote=False)}</span>'
            "</header>"
        )
        if first.group(0) != bar:
            text = text[: first.start()] + bar + text[first.end():]
            stats["brandbar canonicalized"] = stats.get("brandbar canonicalized", 0) + 1

    # 4. one banner landmark only
    def _drop_role(m: re.Match) -> str:
        tag = m.group(0)
        if "dd-brandbar" in tag:
            return tag
        stats["duplicate role=banner removed"] = stats.get("duplicate role=banner removed", 0) + 1
        return re.sub(r'\s+role="banner"', "", tag)

    text = re.sub(r"<header[^>]*>", _drop_role, text)

    # 5. any surviving wordmark markup outside the brandbar -> plain text
    #    (the brandbar was rewritten above, so what is left is stray)
    def _plain(m: re.Match) -> str:
        stats["stray markup flattened"] = stats.get("stray markup flattened", 0) + 1
        return BRAND

    text = EM_WORDMARK.sub(_plain, text)

    return text, stats


def html_files() -> list[Path]:
    skip = {".git", "node_modules", "dist", "brand"}
    return [
        p for p in sorted((ROOT / "shelf" / "html-tools").rglob("*.html"))
        if not any(part in skip for part in p.parts)
    ]


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("files", nargs="*")
    args = ap.parse_args()

    targets = [Path(f) for f in args.files] if args.files else html_files()
    if not targets:
        print("No HTML files found.", file=sys.stderr)
        return 1

    dirty = 0
    for p in targets:
        original = p.read_text(encoding="utf-8", errors="surrogateescape")
        text, stats = normalize(original)
        changed = text != original
        dirty += changed
        rel = p.relative_to(ROOT) if p.is_relative_to(ROOT) else p
        flag = "would change" if changed and args.dry_run else ("rewritten" if changed else "clean")
        detail = " ".join(f"{k}={v}" for k, v in sorted(stats.items()))
        print(f"{str(rel):64s} {flag:13s} {detail}")
        if changed and not args.dry_run:
            p.write_text(text, encoding="utf-8", errors="surrogateescape")

    print(f"\n{len(targets) - dirty}/{len(targets)} already normalized")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
