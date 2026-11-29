#!/usr/bin/env python3
"""Combine the four gitignored deep photo-research reports into one view.

The report is research only. It never promotes an image, creates a page or
writes to assets/. It just makes the fail-closed decisions easy to review.
"""
from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
STAGE = ROOT / "data" / "deep_photo_research"
CATALOG = ROOT / "data" / "catalog.json"
OUT_JSON = STAGE / "combined.json"
OUT_MD = ROOT / "docs" / "research" / "catalog-photo-rights-deep-dive.md"

VERDICT_ORDER = {
    "RIGHTS_CLEARED_CANDIDATE": 0,
    "REVIEW_REQUIRED": 1,
    "PRESS_KIT_NEEDS_HUMAN_REVIEW": 2,
    "MANUFACTURER_PERMISSION_NEEDED": 3,
    "BLOCKED": 4,
}


def utc_now() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace(
        "+00:00", "Z"
    )


def load_catalog_order() -> dict[str, str]:
    doc = json.loads(CATALOG.read_text(encoding="utf-8"))
    return {str(item["asin"]): str(item.get("title", "")) for item in doc.get("items", [])}


def main() -> int:
    reports = sorted(STAGE.glob("group-*.json"))
    catalog = load_catalog_order()
    items: list[dict[str, Any]] = []
    for path in reports:
        doc = json.loads(path.read_text(encoding="utf-8"))
        for item in doc.get("items", []):
            record = dict(item)
            record["source_report"] = str(path.relative_to(ROOT)).replace("\\", "/")
            items.append(record)

    items.sort(key=lambda item: list(catalog).index(str(item.get("asin")))
               if str(item.get("asin")) in catalog else 9999)

    counts: dict[str, int] = {}
    for item in items:
        verdict = str(item.get("verdict", "BLOCKED"))
        counts[verdict] = counts.get(verdict, 0) + 1

    combined = {
        "generated_at": utc_now(),
        "status": "RESEARCH_ONLY",
        "note": (
            "No image is promoted or published. Rights-cleared candidates still "
            "require licence verification, EXIF cleanup and operator approval."
        ),
        "reports": [str(p.relative_to(ROOT)).replace("\\", "/") for p in reports],
        "counts": counts,
        "items": items,
    }
    STAGE.mkdir(parents=True, exist_ok=True)
    OUT_JSON.write_text(
        json.dumps(combined, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )

    lines = [
        "# Catálogo: derechos de foto, investigación profunda",
        "",
        f"**Generado:** {combined['generated_at']}  ",
        "**Estado:** `RESEARCH_ONLY`. Nada se ha promovido ni publicado.",
        "",
        "Los candidatos con licencia verificable siguen en staging y requieren",
        "revisión humana, limpieza de metadata y aprobación explícita.",
        "",
        "| ASIN | Producto | Veredicto | Candidatas | Nota |",
        "| --- | --- | --- | ---: | --- |",
    ]
    for item in items:
        asin = str(item.get("asin", ""))
        title = catalog.get(asin, str(item.get("catalog_title", "")))
        title = title.replace("|", "\\|")
        candidates = len(item.get("candidates") or [])
        notes = str(item.get("notes", "")).replace("|", "\\|").replace("\n", " ")
        lines.append(
            f"| `{asin}` | {title} | `{item.get('verdict', 'BLOCKED')}` | "
            f"{candidates} | {notes[:220]} |"
        )

    lines.extend([
        "",
        "## Resumen por veredicto",
        "",
    ])
    for verdict in sorted(counts, key=lambda key: VERDICT_ORDER.get(key, 99)):
        lines.append(f"- `{verdict}`: {counts[verdict]}")
    lines.append("")

    OUT_MD.parent.mkdir(parents=True, exist_ok=True)
    OUT_MD.write_text("\n".join(lines), encoding="utf-8")

    print(json.dumps({
        "status": "OK",
        "reports": len(reports),
        "items": len(items),
        "counts": counts,
        "json": str(OUT_JSON).replace("\\", "/"),
        "markdown": str(OUT_MD).replace("\\", "/"),
    }, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
