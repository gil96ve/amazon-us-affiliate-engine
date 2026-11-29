#!/usr/bin/env python3
"""Local-only advisory sentiment review of generated product creatives.

No API keys. No cloud upload. Ollama must be running on localhost.
The model is advisory: a human operator keeps final approval authority.
"""
from __future__ import annotations

import argparse
import base64
import json
import subprocess
import sys
import tempfile
import time
import urllib.error
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

FRAME_TIMES = (1.0, 5.0)
FRAME_SIZE = (384, 216)
HARD_FLAGS = {
    "text_outside_safe_zone",
    "product_not_dominant",
    "fabricated_visual",
    "static_price",
    "missing_product",
}
KNOWN_FLAGS = HARD_FLAGS | {
    "lighting_unnatural",
    "repetitive_motion",
    "other_observer_note",
}
DEFAULT_THRESHOLDS = {
    "min_product_prominence": 7,
    "min_trust": 7,
    "max_cheap_looking": 3,
    "max_cluttered": 3,
    "min_confidence": 6,
    "hard_flags": sorted(HARD_FLAGS),
}

PROMPT = """Evaluate this contact sheet of four frames from ONE short product-video creative. Return ONLY valid JSON, no markdown and no commentary. Do not invent product specs, price, brand claims, features, ratings or any fact not visibly present. Describe only visible elements. Judge the immediate sentiment a shopper would feel when first seeing this creative.

Allowed risk_flags values ONLY:
["text_outside_safe_zone","product_not_dominant","fabricated_visual","static_price","missing_product","lighting_unnatural","repetitive_motion"]
Use "lighting_unnatural" only as a soft note, not a hard failure.
Use "repetitive_motion" only when the frames look nearly identical with no useful progression.

Strict JSON schema:
{
  "visible_product": "short neutral description",
  "product_prominence_0_10": 0,
  "sentiment_0_10": {
    "premium": 0,
    "trust": 0,
    "excitement": 0,
    "cheap_looking": 0,
    "cluttered": 0
  },
  "composition": {
    "focus_clear": true,
    "text_in_safe_zone": true,
    "background_clean": true,
    "lighting_natural": true
  },
  "emotion_words": ["word1", "word2", "word3"],
  "first_impression": "one sentence",
  "risk_flags": [],
  "confidence_0_10": 0
}
"""


def utc_now() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def clamp_score(value, default: int = 0) -> int:
    try:
        number = int(round(float(value)))
    except (TypeError, ValueError):
        return default
    return max(0, min(10, number))


def normalize_flags(values) -> list[str]:
    if not isinstance(values, list):
        return []
    out: list[str] = []
    for item in values:
        text = str(item).strip().lower().replace(" ", "_").replace("-", "_")
        matched = next((flag for flag in KNOWN_FLAGS if flag in text), None)
        if matched is None and text:
            matched = "other_observer_note"
        if matched and matched not in out:
            out.append(matched)
    if isinstance(values, list) and values and not any(str(v).strip() for v in values):
        out.append("other_observer_note")
    return out


def normalize_review(raw: dict) -> dict:
    sentiment_raw = raw.get("sentiment_0_10") if isinstance(raw.get("sentiment_0_10"), dict) else {}
    composition_raw = raw.get("composition") if isinstance(raw.get("composition"), dict) else {}
    words = raw.get("emotion_words") if isinstance(raw.get("emotion_words"), list) else []
    return {
        "visible_product": str(raw.get("visible_product", ""))[:300],
        "product_prominence_0_10": clamp_score(raw.get("product_prominence_0_10")),
        "sentiment_0_10": {
            key: clamp_score(sentiment_raw.get(key)) for key in ("premium", "trust", "excitement", "cheap_looking", "cluttered")
        },
        "composition": {
            key: bool(composition_raw.get(key, False)) for key in ("focus_clear", "text_in_safe_zone", "background_clean", "lighting_natural")
        },
        "emotion_words": [str(word)[:40] for word in words[:5] if str(word).strip()],
        "first_impression": str(raw.get("first_impression", ""))[:500],
        "risk_flags": normalize_flags(raw.get("risk_flags")),
        "confidence_0_10": clamp_score(raw.get("confidence_0_10")),
    }


def decide(review: dict, thresholds: dict) -> dict:
    sent = review["sentiment_0_10"]
    flags = review["risk_flags"]
    hard = sorted(set(flags) & set(thresholds["hard_flags"]))
    checks = {
        "prominence_ok": review["product_prominence_0_10"] >= thresholds["min_product_prominence"],
        "trust_ok": sent["trust"] >= thresholds["min_trust"],
        "cheap_ok": sent["cheap_looking"] <= thresholds["max_cheap_looking"],
        "clutter_ok": sent["cluttered"] <= thresholds["max_cluttered"],
        "confidence_ok": review["confidence_0_10"] >= thresholds["min_confidence"],
        "no_hard_flags": not hard,
    }
    failed = [name for name, passed in checks.items() if not passed]
    index = round(
        (
            review["product_prominence_0_10"]
            + sent["premium"]
            + sent["trust"]
            + sent["excitement"]
            + (10 - sent["cheap_looking"])
            + (10 - sent["cluttered"])
        ) / 6,
        2,
    )
    return {
        "status": "PASS" if not failed else "REGENERATE",
        "sentiment_index_0_10": index,
        "checks": checks,
        "failed_checks": failed,
        "hard_flags": hard,
        "soft_flags": sorted(set(flags) - set(hard)),
        "operator_decision_required": True,
    }


def extract_frames(video: Path, folder: Path) -> list[Path]:
    paths: list[Path] = []
    width, height = FRAME_SIZE
    filt = f"scale={width}:{height}:force_original_aspect_ratio=decrease,pad={width}:{height}:(ow-iw)/2:(oh-ih)/2"
    for index, stamp in enumerate(FRAME_TIMES):
        out = folder / f"{video.stem}-f{index}.jpg"
        cmd = [
            "ffmpeg", "-loglevel", "error", "-ss", str(stamp), "-i", str(video),
            "-frames:v", "1", "-vf", filt, "-q:v", "5", "-y", str(out),
        ]
        subprocess.run(cmd, check=True, timeout=90, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        if out.exists():
            paths.append(out)
    return paths


def build_sheet(frames: list[Path], folder: Path) -> Path:
    from PIL import Image

    width, height = FRAME_SIZE
    cols = 2
    rows = (len(frames) + cols - 1) // cols
    sheet = Image.new("RGB", (width * cols, height * rows), (255, 255, 255))
    for index, frame in enumerate(frames):
        with Image.open(frame) as image:
            tile = image.convert("RGB").resize((width, height))
        sheet.paste(tile, ((index % cols) * width, (index // cols) * height))
    out = folder / "contact-sheet.jpg"
    sheet.save(out, quality=85)
    return out


def call_model(sheet: Path, model: str, endpoint: str, timeout: int) -> dict:
    from PIL import Image

    with Image.open(sheet) as image:
        image.load()
    b64 = base64.b64encode(sheet.read_bytes()).decode("ascii")
    payload = {
        "model": model,
        "stream": False,
        "format": "json",
        "think": False,
        "options": {"temperature": 0.1, "num_predict": 500},
        "messages": [
            {"role": "system", "content": "Strict JSON only. No invented facts. No prices. Advisory review only."},
            {"role": "user", "content": PROMPT, "images": [b64]},
        ],
    }
    request = urllib.request.Request(
        endpoint.rstrip("/") + "/api/chat",
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    with urllib.request.urlopen(request, timeout=timeout) as response:
        data = json.load(response)
    content = str(data.get("message", {}).get("content", "")).strip()
    if content.startswith("```"):
        content = content.strip("`").strip()
        if content.lower().startswith("json"):
            content = content[4:].strip()
    parsed = json.loads(content)
    if not isinstance(parsed, dict):
        raise ValueError("model response was not a JSON object")
    return parsed


def discover(root: Path, slug: str | None, limit: int | None, clip: str | None = None) -> list[dict]:
    media_root = root / "docs" / "media"
    records: list[dict] = []
    for folder in sorted(p for p in media_root.iterdir() if p.is_dir()):
        if slug and folder.name != slug:
            continue
        videos = sorted(folder.glob("clip-*.mp4"))
        if clip:
            videos = [video for video in videos if video.name == clip]
        if not videos:
            continue
        records.append({"slug": folder.name, "clips": [v.name for v in videos]})
        if limit and len(records) >= limit:
            break
    return records


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", default=str(Path(__file__).resolve().parent.parent))
    parser.add_argument("--model", default="qwen3.5:4b")
    parser.add_argument("--endpoint", default="http://localhost:11434")
    parser.add_argument("--slug")
    parser.add_argument("--clip", help="Review only this clip filename, e.g. clip-3.mp4")
    parser.add_argument("--limit", type=int)
    parser.add_argument("--timeout", type=int, default=420)
    parser.add_argument("--output", default="data/creative_sentiment_reviews.json")
    args = parser.parse_args()

    root = Path(args.root).resolve()
    output_path = root / args.output
    targets = discover(root, args.slug, args.limit, args.clip)
    if not targets:
        print(json.dumps({"ok": False, "error": "NO_CREATIVES_FOUND"}, ensure_ascii=False))
        return 2

    started = time.time()
    records: list[dict] = []
    for target in targets:
        folder = root / "docs" / "media" / target["slug"]
        with tempfile.TemporaryDirectory(prefix="sentiment-") as temp_name:
            temp = Path(temp_name)
            frames: list[Path] = []
            for clip_name in target["clips"]:
                try:
                    frames.extend(extract_frames(folder / clip_name, temp))
                except (subprocess.CalledProcessError, subprocess.TimeoutExpired, OSError) as exc:
                    records.append({
                        "slug": target["slug"],
                        "status": "REVIEW_FAILED",
                        "error": f"FRAME_EXTRACTION_FAILED {type(exc).__name__}",
                        "review": None,
                        "decision": None,
                    })
                    frames = []
                    break
            if not frames:
                continue
            sheet = build_sheet(frames, temp)
            item_started = time.time()
            try:
                raw = call_model(sheet, args.model, args.endpoint, args.timeout)
                review = normalize_review(raw)
                decision = decide(review, DEFAULT_THRESHOLDS)
                records.append({
                    "slug": target["slug"],
                    "clips": target["clips"],
                    "frames_analyzed": len(frames),
                    "contact_sheet_sha256": __import__("hashlib").sha256(sheet.read_bytes()).hexdigest(),
                    "status": "REVIEWED",
                    "review": review,
                    "decision": decision,
                    "seconds": round(time.time() - item_started, 1),
                })
                print(f"[{target['slug']}] {decision['status']} index={decision['sentiment_index_0_10']} flags={review['risk_flags']}", flush=True)
            except (urllib.error.URLError, TimeoutError, ValueError, json.JSONDecodeError, OSError) as exc:
                records.append({
                    "slug": target["slug"],
                    "clips": target["clips"],
                    "frames_analyzed": len(frames),
                    "status": "REVIEW_FAILED",
                    "error": f"MODEL_REVIEW_FAILED {type(exc).__name__}",
                    "review": None,
                    "decision": None,
                })
                print(f"[{target['slug']}] REVIEW_FAILED {type(exc).__name__}", flush=True)

    reviewed = [r for r in records if r["status"] == "REVIEWED" and r["decision"]]
    reviewed.sort(key=lambda r: r["decision"]["sentiment_index_0_10"], reverse=True)
    document = {
        "schema_version": "1.0",
        "generated_at": utc_now(),
        "advisory_only": True,
        "operator_is_final_decision_maker": True,
        "model": args.model,
        "endpoint": "localhost only",
        "privacy": "no upload; frames processed on this machine",
        "thresholds": DEFAULT_THRESHOLDS,
        "method": "ffmpeg frame sampling + one contact sheet per creative + local Ollama vision review",
        "summary": {
            "discovered": len(targets),
            "reviewed": len(reviewed),
            "failed": len(records) - len(reviewed),
            "passed": sum(1 for r in reviewed if r["decision"]["status"] == "PASS"),
            "regenerate": sum(1 for r in reviewed if r["decision"]["status"] == "REGENERATE"),
            "ranking": [r["slug"] for r in reviewed],
            "top_sentiment": reviewed[0]["slug"] if reviewed else None,
            "weakest_sentiment": reviewed[-1]["slug"] if reviewed else None,
            "total_seconds": round(time.time() - started, 1),
        },
        "records": records,
    }
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(json.dumps(document, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"ok": True, "output": str(output_path), "summary": document["summary"]}, ensure_ascii=False, indent=2))
    return 0 if document["summary"]["failed"] == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
