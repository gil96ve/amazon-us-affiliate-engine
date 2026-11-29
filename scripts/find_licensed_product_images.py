#!/usr/bin/env python3
"""Discover licensed product photos and compare them deterministically.

Rules enforced here:

* Only providers that publish a verifiable licence are queried (Openverse,
  which aggregates Wikimedia Commons, Flickr and others).
* A candidate is never promoted automatically. It must pass licence and
  exact-model filters, then a deterministic dHash comparison against an
  official manufacturer image fetched into memory only.
* No Amazon image is fetched, stored, hashed or sent to any model. No image
  is sent to an LLM, vision model or ML system of any kind.
* Downloaded candidates live in a local staging directory that is gitignored.
  Moving one into assets/ requires explicit human approval.

Usage:
    python scripts/find_licensed_product_images.py \
        --asin B0HJ9ZNRKT \
        --query "Apple Watch SE 3 40mm" \
        --model-include "se\\s*3" \
        --model-include "40\\s*mm" \
        --model-exclude "se\\s*2|series\\s*\\d|ultra" \
        --reference-url "https://www.apple.com/v/apple-watch-se-3/d/images/overview/welcome/hero__fnvi3x49ydei_large.jpg" \
        --report data/image_candidates/B0HJ9ZNRKT/report.json
"""
from __future__ import annotations

import argparse
import hashlib
import io
import json
import re
import sys
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

AGENT_NAME = "vettedgearlab-affiliate-engine"
USER_AGENT = f"Agent/{AGENT_NAME}"
OPENVERSE_ENDPOINT = "https://api.openverse.org/v1/images/"
ALLOWED_LICENSES = {"cc0", "by"}
MIN_DIMENSION = 400
MAX_BYTES = 20 * 1024 * 1024
TIMEOUT = 60


def utc_now() -> str:
    return (
        datetime.now(timezone.utc)
        .replace(microsecond=0)
        .isoformat()
        .replace("+00:00", "Z")
    )


def fetch_bytes(url: str) -> bytes:
    request = urllib.request.Request(
        url,
        headers={
            "User-Agent": USER_AGENT,
            "Accept-Language": "en-US,en;q=0.9",
        },
        method="GET",
    )
    with urllib.request.urlopen(request, timeout=TIMEOUT) as response:
        if response.status != 200:
            raise RuntimeError(f"HTTP_{response.status}")
        payload = response.read(MAX_BYTES + 1)
    if not payload:
        raise RuntimeError("EMPTY_RESPONSE")
    if len(payload) > MAX_BYTES:
        raise RuntimeError("TOO_LARGE")
    return payload


def fetch_json(url: str) -> dict[str, Any]:
    payload = fetch_bytes(url)
    parsed = json.loads(payload.decode("utf-8-sig"))
    if not isinstance(parsed, dict):
        raise RuntimeError("INVALID_JSON_ROOT")
    return parsed


def difference_hash(payload: bytes) -> tuple[int, dict[str, Any]]:
    """Return a 64-bit dHash plus safe image metadata.

    Pillow decodes the bytes locally. Nothing leaves the process.
    """
    from PIL import Image, UnidentifiedImageError  # noqa: WPS433 - optional dep

    try:
        with Image.open(io.BytesIO(payload)) as source:
            size = source.size
            exif = source.getexif()
            camera_make = str(exif.get(271, "") or "")[:80]
            camera_model = str(exif.get(272, "") or "")[:80]
            orientation = int(exif.get(274, 0) or 0)
            small = source.convert("L").resize((9, 8), Image.Resampling.LANCZOS)
    except (UnidentifiedImageError, OSError, ValueError) as exc:
        raise RuntimeError(f"UNREADABLE_IMAGE: {type(exc).__name__}") from exc

    try:
        pixels = list(small.get_flattened_data())
    except AttributeError:  # Pillow < 13
        pixels = list(small.getdata())
    bits = 0
    index = 0
    for row in range(8):
        for column in range(8):
            left = pixels[index]
            right = pixels[index + 1]
            bits = (bits << 1) | (1 if left > right else 0)
            index += 1
    meta = {
        "width": size[0],
        "height": size[1],
        "has_exif": bool(exif),
        "orientation": orientation,
        "camera_make": camera_make,
        "camera_model": camera_model,
    }
    return bits, meta


def hamming(left: int, right: int) -> int:
    return (left ^ right).bit_count()


def candidate_text(candidate: dict[str, Any]) -> str:
    parts = [str(candidate.get("title") or "")]
    for tag in candidate.get("tags") or []:
        if isinstance(tag, dict) and tag.get("name"):
            parts.append(str(tag["name"]))
    return " ".join(parts).lower()


def evaluate(candidate: dict[str, Any], includes: list[re.Pattern[str]],
             excludes: list[re.Pattern[str]]) -> tuple[bool, list[str]]:
    reasons: list[str] = []
    license_id = str(candidate.get("license") or "").lower()
    license_url = str(candidate.get("license_url") or "")
    if license_id not in ALLOWED_LICENSES:
        reasons.append(f"LICENSE_NOT_ALLOWED:{license_id or 'missing'}")
    if not license_url.startswith("https://"):
        reasons.append("LICENSE_URL_INVALID")
    if not candidate.get("creator"):
        reasons.append("CREATOR_MISSING")
    landing = str(candidate.get("foreign_landing_url") or "")
    if not landing.startswith("https://"):
        reasons.append("SOURCE_LANDING_INVALID")

    text = candidate_text(candidate)
    for pattern in includes:
        if not pattern.search(text):
            reasons.append(f"MODEL_MISMATCH:{pattern.pattern}")
    for pattern in excludes:
        if pattern.search(text):
            reasons.append(f"MODEL_EXCLUDED:{pattern.pattern}")

    width = int(candidate.get("width") or 0)
    height = int(candidate.get("height") or 0)
    if width < MIN_DIMENSION or height < MIN_DIMENSION:
        reasons.append("TOO_SMALL")
    return (not reasons), reasons


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--asin", required=True)
    parser.add_argument("--query", required=True)
    parser.add_argument("--model-include", action="append", default=[])
    parser.add_argument("--model-exclude", action="append", default=[])
    parser.add_argument("--reference-url", required=True)
    parser.add_argument("--report", required=True)
    parser.add_argument("--stage-dir", default=None)
    parser.add_argument("--page-size", type=int, default=20)
    parser.add_argument("--max-distance", type=int, default=12)
    parser.add_argument("--no-download", action="store_true")
    args = parser.parse_args()

    if not re.fullmatch(r"[A-Z0-9]{10}", args.asin):
        print(json.dumps({"status": "BLOCKED", "reason": "INVALID_ASIN"}))
        return 2
    if not args.reference_url.startswith("https://"):
        print(json.dumps({"status": "BLOCKED", "reason": "REFERENCE_NOT_HTTPS"}))
        return 2
    if not args.model_include:
        print(json.dumps({"status": "BLOCKED", "reason": "MODEL_RULE_REQUIRED"}))
        return 2

    root = Path(__file__).resolve().parent.parent
    stage = Path(args.stage_dir) if args.stage_dir else (
        root / "data" / "image_candidates" / args.asin
    )
    report_path = Path(args.report)
    report_path.parent.mkdir(parents=True, exist_ok=True)

    includes = [re.compile(value, re.IGNORECASE) for value in args.model_include]
    excludes = [re.compile(value, re.IGNORECASE) for value in args.model_exclude]

    params = urllib.parse.urlencode({
        "q": args.query,
        "license": ",".join(sorted(ALLOWED_LICENSES)),
        "page_size": str(min(max(args.page_size, 1), 50)),
    })
    endpoint = f"{OPENVERSE_ENDPOINT}?{params}"

    report: dict[str, Any] = {
        "pipeline": "licensed_image_discovery",
        "status": "BLOCKED",
        "asin": args.asin,
        "searched_at": utc_now(),
        "provider": "openverse",
        "endpoint": endpoint,
        "query": args.query,
        "model_include": args.model_include,
        "model_exclude": args.model_exclude,
        "reference": {
            "url": args.reference_url,
            "stored": False,
            "sent_to_model": False,
        },
        "amazon_images_used": False,
        "model_used": False,
        "candidates": [],
        "accepted": [],
    }

    try:
        response = fetch_json(endpoint)
        candidates = response.get("results") or []
        if not isinstance(candidates, list):
            raise RuntimeError("INVALID_RESULTS")
    except (urllib.error.URLError, urllib.error.HTTPError, RuntimeError,
            ValueError, OSError) as exc:
        report["reason"] = f"SEARCH_FAILED:{type(exc).__name__}"
        report_path.write_text(
            json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8"
        )
        print(json.dumps(report, ensure_ascii=False, indent=2))
        return 2

    report["result_count"] = int(response.get("result_count") or 0)
    if not candidates:
        report["reason"] = "NO_RESULTS"
        report_path.write_text(
            json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8"
        )
        print(json.dumps(report, ensure_ascii=False, indent=2))
        return 1

    reference_bits: int | None = None
    if not args.no_download:
        try:
            reference_bits, _ = difference_hash(fetch_bytes(args.reference_url))
        except (urllib.error.URLError, urllib.error.HTTPError, RuntimeError,
                ValueError, OSError) as exc:
            report["reason"] = f"REFERENCE_FAILED:{type(exc).__name__}"
            report_path.write_text(
                json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8"
            )
            print(json.dumps(report, ensure_ascii=False, indent=2))
            return 2

    for item in candidates:
        if not isinstance(item, dict):
            continue
        usable, reasons = evaluate(item, includes, excludes)
        entry: dict[str, Any] = {
            "id": item.get("id"),
            "title": item.get("title"),
            "license": item.get("license"),
            "license_version": item.get("license_version"),
            "license_url": item.get("license_url"),
            "creator": item.get("creator"),
            "creator_url": item.get("creator_url"),
            "source_url": item.get("foreign_landing_url"),
            "image_url": item.get("url"),
            "attribution": item.get("attribution"),
            "provider": item.get("provider"),
            "declared_dimensions": {
                "width": item.get("width"),
                "height": item.get("height"),
            },
            "decision": "ELIGIBLE" if usable else "REJECTED",
            "reasons": reasons,
        }

        if usable and not args.no_download:
            try:
                payload = fetch_bytes(str(item.get("url") or ""))
                bits, meta = difference_hash(payload)
                image_id = str(item.get("id") or "candidate")
                safe_id = re.sub(r"[^A-Za-z0-9_-]", "_", image_id)[:64]
                stage.mkdir(parents=True, exist_ok=True)
                extension = Path(str(item.get("url") or "")).suffix.lower()
                if extension not in (".jpg", ".jpeg", ".png", ".webp"):
                    extension = ".jpg"
                staged = stage / f"{safe_id}{extension}"
                staged.write_bytes(payload)
                distance = hamming(bits, reference_bits or 0)
                entry.update({
                    "staged_path": str(staged.relative_to(root)).replace("\\", "/"),
                    "sha256": hashlib.sha256(payload).hexdigest(),
                    "image_metadata": meta,
                    "dhash_distance": distance,
                    "visual_match": distance <= args.max_distance,
                    "decision": "ACCEPTED" if distance <= args.max_distance else "REJECTED",
                })
                if distance > args.max_distance:
                    entry["reasons"].append(
                        f"VISUAL_DISTANCE_TOO_HIGH:{distance}>{args.max_distance}"
                    )
                else:
                    report["accepted"].append(entry)
            except (urllib.error.URLError, urllib.error.HTTPError, RuntimeError,
                    ValueError, OSError) as exc:
                entry["decision"] = "REJECTED"
                entry["reasons"].append(f"DOWNLOAD_FAILED:{type(exc).__name__}")

        report["candidates"].append(entry)

    if report["accepted"]:
        report["status"] = "CANDIDATES_FOUND"
        report["note"] = (
            "Deterministic dHash is a weak signal, not proof of product identity. "
            "Human approval is still required before any file is promoted to assets/."
        )
    else:
        report["reason"] = "NO_LICENSED_MATCH"
        report["note"] = (
            "No candidate satisfied licence, exact-model, dimension and visual "
            "filters. Nothing was added to assets/."
        )

    report_path.write_text(
        json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 0 if report["accepted"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
