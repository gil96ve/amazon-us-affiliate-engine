#!/usr/bin/env python3
"""Build the Amazon Influencer Store content manifest from local artifacts.

The manifest is a preparation artifact only. It does not upload anything.
Every entry must reference a verified Amazon product ASIN. Content without an
ASIN is placed in the ``blocked`` section with an explicit reason.
"""
from __future__ import annotations

import json
import re
import shutil
import subprocess
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
PAGES = ROOT / "docs" / "p"
MEDIA = ROOT / "docs" / "media"
ASIN_RE = re.compile(r"/dp/([A-Z0-9]{10})")
DISCLOSURE = "As an Amazon Associate I earn from qualifying purchases."
SPONSORED_AI = "Sponsored content. AI-generated visuals."
SPONSORED_REAL = "Sponsored content. Visuals composed locally from an operator-supplied photo."
ALLOWED_EXTS = {".jpg", ".jpeg", ".png", ".bmp"}
REAL_SLUGS = {"noco-boost-gb40"}


def page_asin(slug: str) -> str | None:
    path = PAGES / f"{slug}.html"
    if not path.exists():
        return None
    match = ASIN_RE.search(path.read_text(encoding="utf-8-sig"))
    return match.group(1) if match else None


def rights_for(slug: str, briefs: dict) -> str:
    record = next((r for r in briefs.get("records", []) if r.get("slug") == slug), None)
    if record:
        return str(record.get("source_rights", "unverified_concept"))
    return "operator_owned" if slug in REAL_SLUGS else "unverified_concept"


def disclosures_for(ai_generated: bool) -> list[str]:
    return [DISCLOSURE, SPONSORED_AI if ai_generated else SPONSORED_REAL]


def probe_video(clip: Path) -> dict:
    """Read local video metadata without uploading or modifying the file."""
    metadata: dict = {
        "duration_seconds": None,
        "width": None,
        "height": None,
        "has_audio": False,
    }
    ffprobe = shutil.which("ffprobe")
    if not ffprobe:
        return metadata
    try:
        result = subprocess.run(
            [ffprobe, "-v", "error", "-show_streams", "-show_format", "-of", "json", str(clip)],
            capture_output=True,
            text=True,
            timeout=30,
            check=True,
        )
        payload = json.loads(result.stdout)
        for stream in payload.get("streams", []):
            if stream.get("codec_type") == "video":
                metadata["width"] = stream.get("width")
                metadata["height"] = stream.get("height")
            elif stream.get("codec_type") == "audio":
                metadata["has_audio"] = True
        duration = payload.get("format", {}).get("duration")
        if duration is not None:
            metadata["duration_seconds"] = round(float(duration), 2)
    except (OSError, ValueError, subprocess.SubprocessError):
        return metadata
    return metadata


def main() -> int:
    state = json.loads((ROOT / "data" / "state_memory.json").read_text(encoding="utf-8"))
    briefs_path = ROOT / "data" / "media_briefs.json"
    briefs = json.loads(briefs_path.read_text(encoding="utf-8")) if briefs_path.exists() else {}

    entries: list[dict] = []
    blocked: list[dict] = []

    for folder in sorted(p for p in MEDIA.iterdir() if p.is_dir()):
        slug = folder.name
        asin = page_asin(slug)
        if not asin:
            blocked.append({
                "slug": slug,
                "reason": "NO_AMAZON_PRODUCT_ASIN",
                "detail": "Product page has no Amazon product detail URL; only search URLs are not eligible.",
            })
            continue

        ai_generated = slug not in REAL_SLUGS
        rights = rights_for(slug, briefs)
        disclosures = disclosures_for(ai_generated)

        for image in sorted(folder.glob("image-*.png")) + sorted(folder.glob("image-*.jpg")):
            ext = image.suffix.lower()
            if ext not in ALLOWED_EXTS:
                blocked.append({
                    "slug": slug,
                    "path": str(image.relative_to(ROOT)).replace("\\", "/"),
                    "reason": "UNSUPPORTED_IMAGE_FORMAT",
                    "detail": ext,
                })
                continue
            with Image.open(image) as raw:
                width, height = raw.size
            if width < 105:
                blocked.append({
                    "slug": slug,
                    "path": str(image.relative_to(ROOT)).replace("\\", "/"),
                    "reason": "IMAGE_TOO_NARROW",
                    "detail": f"width={width}; minimum=105",
                })
                continue
            entries.append({
                "slug": slug,
                "content_type": "shoppable_photo",
                "asin": asin,
                "product_asins": [asin],
                "path": str(image.relative_to(ROOT)).replace("\\", "/"),
                "ext": ext,
                "width": width,
                "height": height,
                "ai_generated": ai_generated,
                "rights_status": rights,
                "disclosures": disclosures,
                "status": "draft",
                "blockers": [],
            })

        for clip in sorted(folder.glob("clip-*.mp4")):
            probe = probe_video(clip)
            blockers = ["INFLUENCER_STORE_NOT_CONFIRMED", "US_ONLY"]
            if (
                not probe["duration_seconds"]
                or probe["duration_seconds"] < 30
                or not probe["has_audio"]
            ):
                blockers.append("VIDEO_STANDARD_NOT_MET")
            entries.append({
                "slug": slug,
                "content_type": "video",
                "asin": asin,
                "product_asins": [asin],
                "path": str(clip.relative_to(ROOT)).replace("\\", "/"),
                "duration_seconds": probe["duration_seconds"],
                "width": probe["width"],
                "height": probe["height"],
                "has_audio": probe["has_audio"],
                "voice_over": False,
                "music": False,
                "tagged_products": [asin],
                "ai_generated": ai_generated,
                "rights_status": rights,
                "disclosures": disclosures,
                "status": "blocked",
                "blockers": blockers,
            })

    for page in sorted(PAGES.glob("*.html")):
        slug = page.stem
        if not (MEDIA / slug).is_dir():
            asin = page_asin(slug)
            if not asin:
                blocked.append({
                    "slug": slug,
                    "reason": "NO_AMAZON_PRODUCT_ASIN",
                    "detail": "Product page has no Amazon product detail URL.",
                })
            else:
                entries.append({
                    "slug": slug,
                    "content_type": "shoppable_photo",
                    "asin": asin,
                    "product_asins": [asin],
                    "path": None,
                    "ext": None,
                    "width": 0,
                    "height": 0,
                    "ai_generated": False,
                    "rights_status": "missing_photo_asset",
                    "disclosures": disclosures_for(False),
                    "status": "blocked",
                    "blockers": ["MISSING_PHOTO_ASSET"],
                })

    manifest = {
        "schema_version": "1.0",
        "generated_from": state.get("last_updated", "unknown"),
        "policy_source": "https://www.amazon.com/-/es/b?node=53641474011",
        "marketplace": "US",
        "store_status": "not_confirmed",
        "allowed_content_types": [
            "shoppable_photo", "video", "list", "collage", "media_list"
        ],
        "notes": [
            "Preparation artifact only; nothing has been uploaded to Amazon.",
            "Concept media are drafts and must not be presented as final product photography.",
            "Video upload requires an active US Amazon Influencer Store.",
            "Store videos need at least 30 seconds, voice-over and no music; tag at most ten products that actually appear.",
            "Creator Ads need vertical 1080x1920 video of 10-30 seconds with clear voice, or 9:16/1:1 photos at 1080 px.",
            "No Amazon data may be sent to an AI model; AI assists with local pixels only.",
        ],
        "entries": entries,
        "lists": [
            {
                "id": "daily-carry-power",
                "content_type": "list",
                "product_asins": ["B0DCBB2YTR", "B015TKUPIC", "B0GHR5DXFC"],
                "ai_generated": False,
                "disclosures": [DISCLOSURE, "Sponsored content."],
                "status": "planned",
                "blockers": [],
            },
            {
                "id": "roadside-readiness",
                "content_type": "list",
                "product_asins": ["B0DWRYJWKG", "B07H39S9JQ", "B085DV34VC"],
                "ai_generated": False,
                "disclosures": [DISCLOSURE, "Sponsored content."],
                "status": "planned",
                "blockers": [],
            },
        ],
        "blocked": blocked,
    }

    out = ROOT / "data" / "influencer_store_manifest.json"
    out.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({
        "status": "OK",
        "entries": len(entries),
        "photos": sum(e["content_type"] == "shoppable_photo" for e in entries),
        "videos": sum(e["content_type"] == "video" for e in entries),
        "blocked": len(blocked),
        "manifest": str(out.relative_to(ROOT)).replace("\\", "/"),
    }, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
