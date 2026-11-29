#!/usr/bin/env python3
"""Discover licensed product photos and compare them deterministically.

Rules enforced here:

* Only providers that publish a verifiable licence are queried: Openverse
  (which aggregates Commons, Flickr and others) and Wikimedia Commons direct.
  Licence URLs are checked and `by-sa`, `by-nc` and unknown licences are rejected.
* A candidate is never promoted automatically. It must pass licence and
  exact-model filters, then a deterministic dHash comparison against an
  official manufacturer image fetched into memory only.
* With `--reference-source amazon_memory`, an Amazon product photo is fetched
  into memory only to compute a deterministic dHash. It is never written to
  disk, published, or sent to an LLM, vision model or ML system of any kind.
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

Amazon as an in-memory reference only (the URL is read from a local identity
snapshot; the image is never stored or published):

    python scripts/find_licensed_product_images.py \
        --asin B0HJ9ZNRKT \
        --query "Apple Watch SE" \
        --query-alt "Apple Watch SE 3" \
        --provider both \
        --model-include "se\\s*3" --model-include "40\\s*mm" \
        --reference-source amazon_memory \
        --identity-snapshot data/evidence_snapshots/asin-B0HJ9ZNRKT-identity.html \
        --report data/image_candidates/B0HJ9ZNRKT/report.json
"""
from __future__ import annotations

import argparse
import hashlib
import html
import io
import json
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

AGENT_NAME = "vettedgearlab-affiliate-engine"
USER_AGENT = f"Agent/{AGENT_NAME}"
OPENVERSE_ENDPOINT = "https://api.openverse.org/v1/images/"
COMMONS_ENDPOINT = "https://commons.wikimedia.org/w/api.php"
ALLOWED_LICENSES = {"cc0", "by"}
MIN_DIMENSION = 400
MAX_BYTES = 20 * 1024 * 1024
TIMEOUT = 60
AMAZON_IMAGE_RE = re.compile(
    r"https://m\.media-amazon\.com/images/I/[A-Za-z0-9_+.-]+\.(?:jpg|jpeg|png)",
    re.IGNORECASE,
)


def extract_amazon_image_url(snapshot: Path) -> str | None:
    """Read an identity snapshot and return the first Amazon product image URL.

    Only the URL string is read. The image itself is never fetched here.
    """
    text = snapshot.read_text(encoding="utf-8-sig", errors="replace")
    match = AMAZON_IMAGE_RE.search(text)
    return match.group(0) if match else None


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


def fetch_json_with_retry(url: str, attempts: int = 3) -> dict[str, Any]:
    """Fetch JSON with bounded backoff for transient provider limits."""
    last_error: Exception | None = None
    for attempt in range(attempts):
        try:
            return fetch_json(url)
        except urllib.error.HTTPError as exc:
            last_error = exc
            retryable = exc.code in (403, 429, 500, 502, 503, 504)
        except (urllib.error.URLError, RuntimeError, ValueError, OSError) as exc:
            last_error = exc
            retryable = True
        if not retryable or attempt == attempts - 1:
            break
        time.sleep(2 * (attempt + 1))
    raise last_error or RuntimeError("FETCH_FAILED")


def clean_metadata(value: Any) -> str:
    """Strip HTML from Wikimedia extmetadata values."""
    text = "" if value is None else str(value)
    text = re.sub(r"<[^>]*>", " ", text)
    return " ".join(html.unescape(text).split())[:500]


def meta_value(meta: dict[str, Any], key: str) -> str:
    raw = meta.get(key)
    if isinstance(raw, dict):
        return clean_metadata(raw.get("value"))
    return clean_metadata(raw)


def commons_license(meta: dict[str, Any]) -> tuple[str | None, str, str]:
    """Map Wikimedia licence metadata to the strict whitelist."""
    short = meta_value(meta, "LicenseShortName").lower()
    url = meta_value(meta, "LicenseUrl")
    if not url.startswith("https://"):
        url = ""
    if "cc0" in short or "public domain" in short or re.fullmatch(r"pd[-\s]?\w*", short):
        return "cc0", "1.0", url or "https://creativecommons.org/publicdomain/zero/1.0/"
    if re.search(r"\bcc\s+by\b", short) and not re.search(r"\b(?:sa|nc|nd)\b", short):
        version_match = re.search(r"(\d+(?:\.\d+)?)", short)
        version = version_match.group(1) if version_match else "2.0"
        return "by", version, url or f"https://creativecommons.org/licenses/by/{version}/"
    return None, "", url


def fetch_openverse_candidates(
    query: str, page_size: int
) -> tuple[list[dict[str, Any]], str, int]:
    params = urllib.parse.urlencode({
        "q": query,
        "license": ",".join(sorted(ALLOWED_LICENSES)),
        "page_size": str(min(max(page_size, 1), 50)),
    })
    endpoint = f"{OPENVERSE_ENDPOINT}?{params}"
    response = fetch_json_with_retry(endpoint)
    items = response.get("results") or []
    if not isinstance(items, list):
        raise RuntimeError("INVALID_RESULTS")
    return items, endpoint, int(response.get("result_count") or 0)


def fetch_commons_candidates(
    query: str, page_size: int
) -> tuple[list[dict[str, Any]], str, int]:
    params = urllib.parse.urlencode({
        "action": "query",
        "format": "json",
        "generator": "search",
        "gsrsearch": f"{query} filetype:bitmap",
        "gsrnamespace": "6",
        "gsrlimit": str(min(max(page_size, 1), 50)),
        "prop": "imageinfo",
        "iiprop": "url|size|extmetadata",
        "iiurlwidth": "1200",
    })
    endpoint = f"{COMMONS_ENDPOINT}?{params}"
    response = fetch_json_with_retry(endpoint)
    pages = (response.get("query") or {}).get("pages") or {}
    if not isinstance(pages, dict):
        raise RuntimeError("INVALID_PAGES")

    candidates: list[dict[str, Any]] = []
    for page in pages.values():
        if not isinstance(page, dict):
            continue
        infos = page.get("imageinfo") or []
        info = infos[0] if infos and isinstance(infos[0], dict) else {}
        meta = info.get("extmetadata") or {}
        if not isinstance(meta, dict):
            meta = {}
        license_id, license_version, license_url = commons_license(meta)
        title = str(page.get("title") or "")
        creator = meta_value(meta, "Artist") or meta_value(meta, "Credit")
        description = meta_value(meta, "ImageDescription")
        landing = str(info.get("descriptionurl") or "")
        if not landing.startswith("https://"):
            safe_title = urllib.parse.quote(title.replace(" ", "_"), safe="")
            landing = f"https://commons.wikimedia.org/wiki/{safe_title}"
        image_url = str(info.get("thumburl") or info.get("url") or "")
        attribution = meta_value(meta, "Attribution")
        if not attribution:
            attribution = (
                f'"{title}" by {creator or "unknown"} is licensed under '
                f'{license_id or "unknown"}. To view a copy, visit '
                f'{license_url or landing}.'
            )
        candidates.append({
            "id": str(page.get("pageid") or title),
            "title": title,
            "license": license_id,
            "license_version": license_version,
            "license_url": license_url,
            "creator": creator,
            "creator_url": "",
            "foreign_landing_url": landing,
            "url": image_url,
            "attribution": attribution,
            "provider": "commons",
            "width": info.get("thumbwidth") or info.get("width") or 0,
            "height": info.get("thumbheight") or info.get("height") or 0,
            "tags": [{"name": description}] if description else [],
        })
    return candidates, endpoint, len(candidates)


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
    parser.add_argument("--query-alt", action="append", default=[])
    parser.add_argument("--provider", choices=("openverse", "commons", "both"),
                        default="openverse")
    parser.add_argument("--model-include", action="append", default=[])
    parser.add_argument("--model-exclude", action="append", default=[])
    parser.add_argument("--reference-url", default=None)
    parser.add_argument("--reference-source", choices=("official", "amazon_memory"),
                        default="official")
    parser.add_argument("--identity-snapshot", default=None)
    parser.add_argument("--report", required=True)
    parser.add_argument("--stage-dir", default=None)
    parser.add_argument("--page-size", type=int, default=20)
    parser.add_argument("--max-distance", type=int, default=12)
    parser.add_argument("--no-download", action="store_true")
    args = parser.parse_args()

    if not re.fullmatch(r"[A-Z0-9]{10}", args.asin):
        print(json.dumps({"status": "BLOCKED", "reason": "INVALID_ASIN"}))
        return 2
    if not args.model_include:
        print(json.dumps({"status": "BLOCKED", "reason": "MODEL_RULE_REQUIRED"}))
        return 2

    root = Path(__file__).resolve().parent.parent
    reference_url = args.reference_url
    if args.reference_source == "amazon_memory":
        if not args.identity_snapshot:
            print(json.dumps({
                "status": "BLOCKED", "reason": "IDENTITY_SNAPSHOT_REQUIRED"
            }))
            return 2
        snapshot = Path(args.identity_snapshot)
        if not snapshot.is_file():
            print(json.dumps({
                "status": "BLOCKED", "reason": "IDENTITY_SNAPSHOT_MISSING"
            }))
            return 2
        reference_url = extract_amazon_image_url(snapshot)
        if not reference_url:
            print(json.dumps({
                "status": "BLOCKED", "reason": "AMAZON_REFERENCE_NOT_FOUND"
            }))
            return 2
    elif not str(reference_url or "").startswith("https://"):
        print(json.dumps({"status": "BLOCKED", "reason": "REFERENCE_NOT_HTTPS"}))
        return 2

    stage = Path(args.stage_dir) if args.stage_dir else (
        root / "data" / "image_candidates" / args.asin
    )
    report_path = Path(args.report)
    report_path.parent.mkdir(parents=True, exist_ok=True)

    includes = [re.compile(value, re.IGNORECASE) for value in args.model_include]
    excludes = [re.compile(value, re.IGNORECASE) for value in args.model_exclude]

    queries = [args.query] + list(args.query_alt)
    providers = (
        ("openverse", "commons") if args.provider == "both" else (args.provider,)
    )
    endpoints: list[str] = []
    for query in queries:
        if "openverse" in providers:
            params = urllib.parse.urlencode({
                "q": query,
                "license": ",".join(sorted(ALLOWED_LICENSES)),
                "page_size": str(min(max(args.page_size, 1), 50)),
            })
            endpoints.append(f"{OPENVERSE_ENDPOINT}?{params}")
        if "commons" in providers:
            params = urllib.parse.urlencode({
                "action": "query",
                "format": "json",
                "generator": "search",
                "gsrsearch": f"{query} filetype:bitmap",
                "gsrnamespace": "6",
                "gsrlimit": str(min(max(args.page_size, 1), 50)),
                "prop": "imageinfo",
                "iiprop": "url|size|extmetadata",
                "iiurlwidth": "1200",
            })
            endpoints.append(f"{COMMONS_ENDPOINT}?{params}")

    report: dict[str, Any] = {
        "pipeline": "licensed_image_discovery",
        "status": "BLOCKED",
        "asin": args.asin,
        "searched_at": utc_now(),
        "provider": args.provider,
        "providers": list(providers),
        "queries": queries,
        "endpoints": endpoints,
        "endpoint": endpoints[0] if endpoints else None,
        "query": args.query,
        "model_include": args.model_include,
        "model_exclude": args.model_exclude,
        "reference": (
            {
                "source": "amazon_memory",
                "identity_snapshot": str(Path(args.identity_snapshot)).replace("\\", "/"),
                "url": None,
                "url_omitted_from_report": True,
                "stored": False,
                "published": False,
                "sent_to_model": False,
            }
            if args.reference_source == "amazon_memory"
            else {
                "source": "manufacturer",
                "url": args.reference_url,
                "stored": False,
                "published": False,
                "sent_to_model": False,
            }
        ),
        "amazon_reference_in_memory": args.reference_source == "amazon_memory",
        "amazon_images_stored": False,
        "amazon_images_published": False,
        "model_used": False,
        "candidates": [],
        "accepted": [],
        "review": [],
    }

    candidates: list[dict[str, Any]] = []
    seen: set[str] = set()
    result_count = 0
    search_errors: list[str] = []
    successful_searches = 0
    for query in queries:
        for provider_name in providers:
            try:
                if provider_name == "openverse":
                    items, _endpoint, count = fetch_openverse_candidates(
                        query, args.page_size
                    )
                else:
                    items, _endpoint, count = fetch_commons_candidates(
                        query, args.page_size
                    )
                successful_searches += 1
                result_count += count
                for item in items:
                    if not isinstance(item, dict):
                        continue
                    key = str(item.get("id") or item.get("url") or "")
                    if not key or key in seen:
                        continue
                    seen.add(key)
                    normalized = dict(item)
                    normalized["provider"] = provider_name
                    candidates.append(normalized)
            except (urllib.error.URLError, urllib.error.HTTPError, RuntimeError,
                    ValueError, OSError) as exc:
                search_errors.append(f"{provider_name}:{type(exc).__name__}")
            finally:
                if provider_name == "commons":
                    time.sleep(0.5)

    report["result_count"] = result_count
    if search_errors:
        report["search_errors"] = search_errors
    if not candidates:
        if not successful_searches and search_errors:
            report["reason"] = "SEARCH_FAILED:" + ",".join(
                sorted(set(search_errors))
            )
            exit_code = 2
        else:
            report["reason"] = "NO_RESULTS"
            exit_code = 1
        report_path.write_text(
            json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8"
        )
        print(json.dumps(report, ensure_ascii=False, indent=2))
        return exit_code

    reference_bits: int | None = None
    if not args.no_download:
        try:
            reference_bits, _ = difference_hash(fetch_bytes(reference_url))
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
                })
                if distance > args.max_distance:
                    entry["decision"] = "REVIEW"
                    entry["reasons"].append(
                        f"VISUAL_DISTANCE_TOO_HIGH:{distance}>{args.max_distance}"
                    )
                    report["review"].append(entry)
                else:
                    entry["decision"] = "ACCEPTED"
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
    elif report["review"]:
        report["status"] = "REVIEW_REQUIRED"
        report["reason"] = "HUMAN_REVIEW_REQUIRED"
        report["note"] = (
            "Candidates passed licence, exact-model and dimension filters, but the "
            "dHash differs from the in-memory reference. They stay in gitignored "
            "staging for human review. Nothing was added to assets/."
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
