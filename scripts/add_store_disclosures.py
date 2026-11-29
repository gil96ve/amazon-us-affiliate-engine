#!/usr/bin/env python3
"""Add Amazon Store sponsored/AI-generated disclosures to product pages.

The exact Associate disclosure string is never modified. A second line is
inserted before </footer> when missing.
"""
from __future__ import annotations

import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PAGES = ROOT / "docs" / "p"
MEDIA = ROOT / "docs" / "media"
SPONSORED_AI = "Sponsored content. AI-generated visuals."
SPONSORED_REAL = "Sponsored content. Visuals composed locally from an operator-supplied photo."
REAL_SLUGS = {"noco-boost-gb40"}


def main() -> int:
    updated: list[str] = []
    skipped: list[str] = []

    for page in sorted(PAGES.glob("*.html")):
        slug = page.stem
        text = page.read_text(encoding="utf-8-sig")
        if "Sponsored content." in text:
            skipped.append(slug)
            continue
        ai_generated = slug not in REAL_SLUGS
        line = SPONSORED_AI if ai_generated else SPONSORED_REAL
        marker = "  </footer>"
        if marker not in text:
            skipped.append(slug)
            continue
        replacement = f"    <br>\n    {line}\n{marker}"
        text = text.replace(marker, replacement, 1)
        page.write_text(text, encoding="utf-8", newline="\n")
        updated.append(slug)

    print(json.dumps({
        "status": "OK",
        "updated": updated,
        "skipped": skipped,
        "exact_associate_disclosure_preserved": True,
    }, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
