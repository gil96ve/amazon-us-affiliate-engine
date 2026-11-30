#!/usr/bin/env python3
"""Collect official manufacturer media into gitignored local research staging.

This is research only. Manufacturer-owned photos and videos are NOT licensed
by this repository and must never be published, promoted into assets/, or fed
to any model. The script records exact URLs and SHA-256 digests, keeps the raw
bytes locally for inspection, and writes an EXIF-stripped PNG preview so a
human can judge whether an image is clean enough to consider.

Usage:
    python scripts/collect_manufacturer_media.py \
        --asin B0DWRYJWKG \
        --product-json data/evidence_snapshots/wolfbox-megavolt24air-product.json \
        --source-url https://wolfbox.com/products/jump-starter-with-air-compressor-4-in-1-wolfbox-megavolt-24air \
        --out data/manufacturer_media/B0DWRYJWKG
"""
from __future__ import annotations

import argparse
import hashlib
import io
import json
import mimetypes
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from PIL import Image, ImageOps

USER_AGENT = "Agent/vettedgearlab-affiliate-engine"


def utc_now() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace(
        "+00:00", "Z"
    )


def fetch(url: str) -> tuple[bytes, str]:
    req = urllib.request.Request(
        url,
        headers={
            "User-Agent": USER_AGENT,
            "Accept": "image/avif,image/webp,image/apng,image/*,video/mp4,*/*;q=0.8",
            "Accept-Language": "en-US,en;q=0.9",
        },
        method="GET",
    )
    with urllib.request.urlopen(req, timeout=90) as response:
        return response.read(), str(response.headers.get("Content-Type") or "")


def safe_name(url: str) -> str:
    name = Path(urllib.parse.urlparse(url).path).name
    return "".join(ch if ch.isalnum() or ch in "._-" else "_" for ch in name)


def extension(url: str, content_type: str) -> str:
    suffix = Path(urllib.parse.urlparse(url).path).suffix.lower()
    if suffix in (".jpg", ".jpeg", ".png", ".webp", ".mp4"):
        return suffix
    guessed = mimetypes.guess_extension(content_type.split(";")[0].strip())
    return guessed or ".bin"


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--asin", required=True)
    parser.add_argument("--product-json", required=True)
    parser.add_argument("--source-url", required=True)
    parser.add_argument("--out", required=True)
    args = parser.parse_args()

    product_path = Path(args.product_json)
    product: dict[str, Any] = json.loads(product_path.read_text(encoding="utf-8"))
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)

    inventory: dict[str, Any] = {
        "pipeline": "manufacturer_media_research",
        "status": "REVIEW_ONLY",
        "asin": args.asin,
        "source_url": args.source_url,
        "product_json_snapshot": str(product_path).replace("\\", "/"),
        "product_json_sha256": hashlib.sha256(product_path.read_bytes()).hexdigest(),
        "collected_at": utc_now(),
        "user_agent": USER_AGENT,
        "rights": (
            "MANUFACTURER_COPYRIGHT_NOT_LICENSED. Research staging only. "
            "Do not publish, promote into assets/, or send to any model."
        ),
        "amazon_images_stored": False,
        "amazon_images_published": False,
        "model_used": False,
        "items": [],
    }

    for media in product.get("media", []):
        kind = media.get("media_type")
        position = int(media.get("position") or len(inventory["items"]) + 1)
        if kind == "image":
            url = media.get("src") or (media.get("preview_image") or {}).get("src")
            if not url:
                continue
            try:
                raw, content_type = fetch(url)
            except Exception as exc:  # fail closed, but keep the inventory useful
                inventory["items"].append({
                    "position": position,
                    "kind": "image",
                    "source_url": url,
                    "status": "FETCH_FAILED",
                    "reason": type(exc).__name__,
                    "alt": media.get("alt"),
                })
                continue
            ext = extension(url, content_type)
            raw_path = out / f"{position:02d}-{safe_name(url)}{ext}"
            raw_path.write_bytes(raw)
            item: dict[str, Any] = {
                "position": position,
                "kind": "image",
                "source_url": url,
                "alt": media.get("alt"),
                "status": "REVIEW_ONLY",
                "raw_path": str(raw_path).replace("\\", "/"),
                "raw_sha256": hashlib.sha256(raw).hexdigest(),
                "raw_bytes": len(raw),
                "content_type": content_type,
            }
            try:
                image = Image.open(io.BytesIO(raw))
                item["format"] = image.format
                item["width"] = image.width
                item["height"] = image.height
                item["has_exif"] = bool(image.getexif())
                clean = ImageOps.exif_transpose(image).convert("RGB")
                clean_path = raw_path.with_name(raw_path.stem + "-clean.png")
                clean.save(clean_path, format="PNG", optimize=True)
                item["clean_path"] = str(clean_path).replace("\\", "/")
                item["clean_sha256"] = hashlib.sha256(clean_path.read_bytes()).hexdigest()
                item["clean_action"] = "EXIF_STRIPPED_AND_FLATTENED_TO_PNG"
            except Exception as exc:
                item["clean_action"] = "CLEAN_FAILED"
                item["reason"] = type(exc).__name__
            inventory["items"].append(item)
        elif kind == "video":
            sources = media.get("sources") or []
            mp4 = [
                source for source in sources
                if source.get("format") == "mp4" and source.get("url")
            ]
            chosen = min(mp4, key=lambda source: int(source.get("height") or 9999)) if mp4 else None
            item = {
                "position": position,
                "kind": "video",
                "duration_seconds": media.get("duration"),
                "aspect_ratio": media.get("aspect_ratio"),
                "preview_url": (media.get("preview_image") or {}).get("src"),
                "sources": sources,
                "status": "REVIEW_ONLY",
                "rights": "MANUFACTURER_COPYRIGHT_NOT_LICENSED. Do not publish.",
            }
            if chosen:
                try:
                    raw, content_type = fetch(chosen["url"])
                    raw_path = out / f"{position:02d}-video-{chosen.get('height')}p.mp4"
                    raw_path.write_bytes(raw)
                    item.update({
                        "downloaded_url": chosen["url"],
                        "raw_path": str(raw_path).replace("\\", "/"),
                        "raw_sha256": hashlib.sha256(raw).hexdigest(),
                        "raw_bytes": len(raw),
                        "content_type": content_type,
                    })
                except Exception as exc:
                    item["status"] = "FETCH_FAILED"
                    item["reason"] = type(exc).__name__
            inventory["items"].append(item)

    inventory_path = out / "inventory.json"
    inventory_path.write_text(
        json.dumps(inventory, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    print(json.dumps({
        "status": inventory["status"],
        "asin": args.asin,
        "items": len(inventory["items"]),
        "inventory": str(inventory_path).replace("\\", "/"),
        "rights": inventory["rights"],
    }, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
