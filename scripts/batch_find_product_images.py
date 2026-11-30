#!/usr/bin/env python3
"""Run licensed-image discovery for every catalog ASIN.

The Amazon photo is used only as an in-memory dHash reference, read from a
third-party identity snapshot. No Amazon image is stored or published. Rules
in ``data/image_search_rules.json`` enforce exact-model matching so a licensed
photo of a different generation cannot be accepted by mistake.

Outputs are gitignored reports under ``data/image_candidates/<ASIN>/`` plus a
consolidated ``data/image_candidates/summary.json``. Nothing is promoted to
``assets/`` by this script.
"""
from __future__ import annotations

import json
import re
import subprocess
import sys
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

from find_licensed_product_images import (  # noqa: E402
    USER_AGENT,
    extract_amazon_image_url,
)

CATALOG = ROOT / "data" / "catalog.json"
RULES = ROOT / "data" / "image_search_rules.json"
SNAPSHOT_DIR = ROOT / "data" / "evidence_snapshots"
REPORT_DIR = ROOT / "data" / "image_candidates"
SUMMARY_PATH = REPORT_DIR / "summary.json"
IDENTITY_URL = "https://camelcamelcamel.com/product/{asin}"
TIMEOUT = 60


def now() -> str:
    from datetime import datetime, timezone
    return (
        datetime.now(timezone.utc)
        .replace(microsecond=0)
        .isoformat()
        .replace("+00:00", "Z")
    )


def capture_identity(asin: str, path: Path) -> tuple[bool, str]:
    """Fetch a third-party ASIN identity page. Only text is stored."""
    request = urllib.request.Request(
        IDENTITY_URL.format(asin=asin),
        headers={"User-Agent": USER_AGENT, "Accept-Language": "en-US,en;q=0.9"},
        method="GET",
    )
    try:
        with urllib.request.urlopen(request, timeout=TIMEOUT) as response:
            if response.status != 200:
                return False, f"HTTP_{response.status}"
            payload = response.read()
    except urllib.error.HTTPError as exc:
        return False, f"HTTP_ERROR:{exc.code}"
    except (urllib.error.URLError, OSError) as exc:
        return False, f"NETWORK_ERROR:{type(exc).__name__}"
    if not payload:
        return False, "EMPTY_RESPONSE"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(payload)
    return True, "captured"


def write_blocked_report(path: Path, asin: str, reason: str) -> dict[str, Any]:
    report = {
        "pipeline": "licensed_image_discovery",
        "status": "BLOCKED",
        "asin": asin,
        "searched_at": now(),
        "reason": reason,
        "amazon_reference_in_memory": False,
        "amazon_images_stored": False,
        "amazon_images_published": False,
        "model_used": False,
        "candidates": [],
        "accepted": [],
        "review": [],
    }
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    return report


def main() -> int:
    catalog = json.loads(CATALOG.read_text(encoding="utf-8-sig"))
    rules_doc = json.loads(RULES.read_text(encoding="utf-8-sig"))
    rules = rules_doc.get("items", {})
    items = catalog.get("items", [])
    if not isinstance(items, list) or not isinstance(rules, dict):
        print(json.dumps({"status": "BLOCKED", "reason": "INVALID_CONFIG"}))
        return 2

    summary: dict[str, Any] = {
        "generated_at": now(),
        "catalog_items": len(items),
        "reference_policy": "amazon_in_memory_only",
        "amazon_images_stored": False,
        "amazon_images_published": False,
        "model_used": False,
        "items": [],
    }
    fatal = 0

    for item in items:
        asin = str(item.get("asin") or "")
        title = str(item.get("title") or "")
        if not re.fullmatch(r"[A-Z0-9]{10}", asin):
            fatal += 1
            summary["items"].append({
                "asin": asin or None, "title": title, "status": "BLOCKED",
                "reason": "INVALID_ASIN",
            })
            continue

        report_path = REPORT_DIR / asin / "report.json"
        rule = rules.get(asin)
        if not isinstance(rule, dict) or not rule.get("include"):
            fatal += 1
            report = write_blocked_report(report_path, asin, "RULES_MISSING")
            summary["items"].append({
                "asin": asin, "title": title, "status": report["status"],
                "reason": report["reason"],
            })
            continue

        snapshot = SNAPSHOT_DIR / f"asin-{asin}-identity.html"
        if not snapshot.is_file():
            ok, detail = capture_identity(asin, snapshot)
            if not ok:
                fatal += 1
                report = write_blocked_report(report_path, asin, f"CAPTURE_FAILED:{detail}")
                summary["items"].append({
                    "asin": asin, "title": title, "status": report["status"],
                    "reason": report["reason"],
                })
                continue

        identity_text = snapshot.read_text(encoding="utf-8-sig", errors="replace")
        if asin not in identity_text or f'"c3_asin": "{asin}"' not in identity_text:
            fatal += 1
            report = write_blocked_report(report_path, asin, "IDENTITY_MISMATCH")
            summary["items"].append({
                "asin": asin, "title": title, "status": report["status"],
                "reason": report["reason"],
            })
            continue

        if not extract_amazon_image_url(snapshot):
            fatal += 1
            report = write_blocked_report(report_path, asin, "AMAZON_REFERENCE_NOT_FOUND")
            summary["items"].append({
                "asin": asin, "title": title, "status": report["status"],
                "reason": report["reason"],
            })
            continue

        command = [
            sys.executable,
            str(ROOT / "scripts" / "find_licensed_product_images.py"),
            "--asin", asin,
            "--query", str(rule.get("query") or title),
            "--provider", "both",
            "--reference-source", "amazon_memory",
            "--identity-snapshot", str(snapshot.relative_to(ROOT)).replace("\\", "/"),
            "--report", str(report_path.relative_to(ROOT)).replace("\\", "/"),
        ]
        for alt_query in rule.get("query_alt", []):
            command.extend(["--query-alt", str(alt_query)])
        for pattern in rule.get("include", []):
            command.extend(["--model-include", str(pattern)])
        for pattern in rule.get("exclude", []):
            command.extend(["--model-exclude", str(pattern)])

        completed = subprocess.run(
            command, cwd=ROOT, capture_output=True, text=True, encoding="utf-8",
            errors="replace", check=False,
        )
        try:
            report = json.loads(report_path.read_text(encoding="utf-8-sig"))
        except (OSError, ValueError):
            fatal += 1
            report = write_blocked_report(
                report_path, asin, f"PIPELINE_FAILED:{completed.returncode}"
            )

        summary["items"].append({
            "asin": asin,
            "title": title,
            "status": report.get("status"),
            "reason": report.get("reason"),
            "result_count": report.get("result_count", 0),
            "accepted": len(report.get("accepted", [])),
            "review": len(report.get("review", [])),
            "rejected": len(report.get("candidates", []))
                        - len(report.get("accepted", []))
                        - len(report.get("review", [])),
            "accepted_titles": [c.get("title") for c in report.get("accepted", [])],
            "review_titles": [c.get("title") for c in report.get("review", [])],
        })

    REPORT_DIR.mkdir(parents=True, exist_ok=True)
    SUMMARY_PATH.write_text(
        json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    for entry in summary["items"]:
        print(
            f"{entry['asin']} | {entry.get('status')} | "
            f"{entry.get('reason') or '-'} | "
            f"accepted={entry.get('accepted', 0)} review={entry.get('review', 0)}"
        )
    print(json.dumps({
        "summary_path": str(SUMMARY_PATH.relative_to(ROOT)).replace("\\", "/"),
        "items": len(summary["items"]),
        "fatal": fatal,
        "accepted_total": sum(e.get("accepted", 0) for e in summary["items"]),
        "review_total": sum(e.get("review", 0) for e in summary["items"]),
    }, ensure_ascii=False))
    return 1 if fatal else 0


if __name__ == "__main__":
    raise SystemExit(main())
