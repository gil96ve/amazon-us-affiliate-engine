#!/usr/bin/env python3
"""Place the exact Associate disclosure next to the product-page affiliate CTA.

A footer-only disclosure can be missed. FTC Endorsement Guides and Amazon
Creator University both expect the relationship to be clear next to the
recommendation. The original footer disclosure is preserved unchanged.
"""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PAGES = ROOT / "docs" / "p"
DISCLOSURE = "As an Amazon Associate I earn from qualifying purchases."
CSS_RULE = ".disclosure-inline { color:var(--muted); font-size:13px; margin:0 0 14px; }"
ANCHOR = '      <a id="affiliate-cta"'


def main() -> int:
    updated: list[str] = []
    skipped: list[str] = []
    blocked: list[str] = []

    for page in sorted(PAGES.glob("*.html")):
        raw = page.read_bytes()
        text = raw.decode("utf-8-sig")
        newline = "\r\n" if "\r\n" in text else "\n"
        if 'class="disclosure-inline"' in text:
            skipped.append(page.stem)
            continue
        if ANCHOR not in text:
            blocked.append(page.stem)
            continue

        if CSS_RULE not in text and "</style>" in text:
            text = text.replace(
                "</style>",
                f"{CSS_RULE}{newline}</style>",
                1,
            )

        inline = (
            f'      <p class="disclosure-inline">{DISCLOSURE}</p>{newline}'
        )
        text = text.replace(ANCHOR, inline + ANCHOR, 1)
        page.write_bytes(text.encode("utf-8"))
        updated.append(page.stem)

    print(json.dumps({
        "status": "OK" if not blocked else "BLOCKED",
        "updated": updated,
        "skipped": skipped,
        "blocked": blocked,
    }, ensure_ascii=False, indent=2))
    return 0 if not blocked else 1


if __name__ == "__main__":
    raise SystemExit(main())
