#!/usr/bin/env python3
"""Combine the four gitignored deep photo-research reports into one view.

The output is research only. It never promotes an image, creates a page or
writes to assets/. It makes the fail-closed rights decisions easy to review.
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

VERDICT_MEANING = {
    "RIGHTS_CLEARED_CANDIDATE": "Licence, author, source, exact model and visual match verified; still needs operator approval.",
    "REVIEW_REQUIRED": "A plausible candidate exists but identity, visual similarity or source terms need human review.",
    "PRESS_KIT_NEEDS_HUMAN_REVIEW": "Press/media material exists but commercial affiliate use is not proven.",
    "MANUFACTURER_PERMISSION_NEEDED": "Official material exists; its terms require express permission.",
    "BLOCKED": "No acceptable source could be verified under the $0/fail-closed policy.",
}


def utc_now() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace(
        "+00:00", "Z"
    )


def load_catalog_order() -> dict[str, str]:
    doc = json.loads(CATALOG.read_text(encoding="utf-8"))
    return {
        str(item["asin"]): str(item.get("title", ""))
        for item in doc.get("items", [])
    }


def md(value: Any) -> str:
    return str(value or "").replace("|", "\\|").replace("\n", " ").strip()


def as_list(value: Any) -> list[Any]:
    if value is None:
        return []
    return value if isinstance(value, list) else [value]


def reason_text(item: dict[str, Any], candidate: dict[str, Any] | None = None) -> str:
    """Render an English, structured reason; raw worker notes stay in JSON only."""
    verdict = str(item.get("verdict", "BLOCKED"))
    candidates = as_list(item.get("candidates"))
    if verdict == "RIGHTS_CLEARED_CANDIDATE":
        return "Complete rights chain verified; operator approval still required."
    if verdict == "REVIEW_REQUIRED":
        if candidate is None:
            dhash_candidates = [c for c in candidates if c.get("dhash_distance") is not None]
            candidate = dhash_candidates[0] if dhash_candidates else None
        if candidate is not None:
            licence = str(candidate.get("license") or "").lower()
            if "by-sa" in licence or "by-nc" in licence or "by-nd" in licence:
                return "Licence is outside the CC0/CC BY whitelist."
            if candidate.get("dhash_distance") is not None:
                return (
                    f"Formal licence fields present; dHash {candidate.get('dhash_distance')} "
                    "exceeds threshold 12; human visual approval required."
                )
            return (
                "Licence fields present but the file could not be downloaded and verified; "
                "no dHash or visual approval exists."
            )
        return (
            "Exact model or source terms could not be confirmed from accessible "
            "official sources; no acceptable candidate is approved."
        )
    if verdict == "PRESS_KIT_NEEDS_HUMAN_REVIEW":
        return "Press/media material found; commercial affiliate use is not verifiable."
    if verdict == "MANUFACTURER_PERMISSION_NEEDED":
        return "Official material found; its terms require express permission."
    if not candidates:
        return "No exact-model CC0/CC BY candidate found."
    return "No candidate passed the licence, exact-model and visual filters."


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

    order = list(catalog)
    items.sort(
        key=lambda item: order.index(str(item.get("asin")))
        if str(item.get("asin")) in catalog
        else 9999
    )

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
        "# Catalog photo-rights deep dive",
        "",
        f"**Generated:** {combined['generated_at']}  ",
        "**Status:** `RESEARCH_ONLY`. Nothing has been promoted or published.",
        "",
        "Only CC0 or CC BY photos with a verifiable HTTPS licence URL, named author,",
        "source page and exact-model identification can become candidates. Amazon",
        "images were used only as in-memory dHash references; none were stored,",
        "published or sent to a model. Manufacturer-owned media remains review-only.",
        "",
        "## Decision summary",
        "",
        "| Verdict | Count | Meaning |",
        "| --- | ---: | --- |",
    ]
    for verdict in sorted(counts, key=lambda key: VERDICT_ORDER.get(key, 99)):
        lines.append(
            f"| `{verdict}` | {counts[verdict]} | {md(VERDICT_MEANING.get(verdict, 'See notes.'))} |"
        )
    lines.extend(["", f"**ASIN covered:** {len(items)}", ""])

    def section(title: str, verdict: str, empty: str) -> None:
        lines.extend([f"## {title}", ""])
        selected = [i for i in items if i.get("verdict") == verdict]
        if not selected:
            lines.extend([empty, ""])
            return
        lines.extend([
            "| ASIN | Product | Candidate / source | Licence | dHash | Why it is not usable yet |",
            "| --- | --- | --- | --- | ---: | --- |",
        ])
        for item in selected:
            asin = str(item.get("asin", ""))
            product = catalog.get(asin, str(item.get("catalog_title", "")))
            candidates = as_list(item.get("candidates"))
            if candidates:
                for cand in candidates:
                    label = md(cand.get("title") or cand.get("source_page") or "Candidate")
                    licence = md(cand.get("license") or "not_found")
                    distance = cand.get("dhash_distance")
                    lines.append(
                        f"| `{asin}` | {md(product)} | {label} | {licence} | "
                        f"{distance if distance is not None else '—'} | {reason_text(item, cand)} |"
                    )
            else:
                lines.append(
                    f"| `{asin}` | {md(product)} | — | — | — | {reason_text(item)} |"
                )
        lines.append("")

    section(
        "Rights-cleared candidates",
        "RIGHTS_CLEARED_CANDIDATE",
        "None. No photo has a complete rights chain plus exact-model and visual match.",
    )
    section(
        "Human review required before any use",
        "REVIEW_REQUIRED",
        "None.",
    )
    section(
        "Press kit / media review required",
        "PRESS_KIT_NEEDS_HUMAN_REVIEW",
        "None.",
    )
    section(
        "Manufacturer permission required",
        "MANUFACTURER_PERMISSION_NEEDED",
        "None.",
    )
    section(
        "Blocked / no licensed match",
        "BLOCKED",
        "None.",
    )

    lines.extend(["## Per-ASIN evidence", ""])
    for item in items:
        asin = str(item.get("asin", ""))
        product = catalog.get(asin, str(item.get("catalog_title", "")))
        lines.extend([
            f"### `{asin}` — {md(product)}",
            "",
            f"- **Verdict:** `{item.get('verdict', 'BLOCKED')}`",
            f"- **Decision reason:** {reason_text(item)}",
            f"- **Source report:** `{md(item.get('source_report'))}`",
        ])
        sources = as_list(item.get("official_sources_checked"))
        lines.append(
            "- **Official sources checked:** "
            + (", ".join(f"<{md(u)}>" for u in sources[:12]) if sources else "none recorded")
        )
        terms = item.get("press_or_media_terms") or {}
        if isinstance(terms, dict):
            lines.append(
                "- **Press/media terms:** "
                f"`{md(terms.get('commercial_affiliate_use') or 'not_found')}`"
                + (f" — {md(terms.get('url'))}" if terms.get("url") else "")
            )
            if terms.get("quote"):
                lines.append(f"- **Term quote:** {md(terms.get('quote'))}")
        blocked = as_list(item.get("access_blocked"))
        if blocked:
            lines.append(
                f"- **Access failures:** {len(blocked)} recorded in the gitignored source report."
            )
        candidates = as_list(item.get("candidates"))
        if candidates:
            lines.append("- **Candidates:**")
            for cand in candidates:
                bits = [
                    f"title={md(cand.get('title')) or 'unknown'}",
                    f"licence={md(cand.get('license')) or 'unknown'}",
                    f"author={md(cand.get('author')) or 'unknown'}",
                ]
                if cand.get("license_url"):
                    bits.append(f"licence_url=<{md(cand.get('license_url'))}>")
                if cand.get("source_page"):
                    bits.append(f"source=<{md(cand.get('source_page'))}>")
                if cand.get("dhash_distance") is not None:
                    bits.append(f"dHash={cand.get('dhash_distance')}")
                bits.append(f"decision={reason_text(item, cand)}")
                lines.append(f"  - {'; '.join(bits)}")
        lines.append("")

    lines.extend([
        "## Required before promotion",
        "",
        "1. Human visual approval of each staged file, including the NOCO GB40 and",
        "   eero Pro 7 candidates whose dHash differs from the in-memory reference.",
        "2. A recorded `media_rights` entry with licence URL, author, source page and",
        "   exact-model evidence for each approved file.",
        "3. EXIF/XMP/ICC cleanup and a local hash check.",
        "4. The research gate and contract validator must stay at zero errors/warnings.",
        "",
        "No file from `data/deep_photo_research/` has been copied to `assets/`.",
    ])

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
