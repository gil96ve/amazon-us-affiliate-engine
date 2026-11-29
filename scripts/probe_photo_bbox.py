#!/usr/bin/env python3
"""Local advisory bbox probe for a rights-cleared product photo.

Uses Ollama qwen3.5:4b on localhost. No upload, no API key.
The model cannot see images through the chat interface, so this script
gives the local vision model a converted PNG and returns normalized boxes.
"""
from __future__ import annotations

import argparse
import base64
import io
import json
import urllib.request
from pathlib import Path

from PIL import Image

PROMPT = """Describe this product photo precisely. Return ONLY valid JSON.
Coordinates are normalized 0-1000 from top-left.
{
  "product_bbox_norm": [x1,y1,x2,y2],
  "accessories_bbox_norm": [x1,y1,x2,y2],
  "visible_accessories": ["short names"],
  "product_centered_now": true,
  "suggested_hero_crop_norm": [x1,y1,x2,y2],
  "suggested_accessories_crop_norm": [x1,y1,x2,y2],
  "background_description": "short",
  "confidence_0_10": 0
}
No prices. No invented features. Describe only what is visible."""


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--source", default="assets/products/B015TKUPIC.jpg")
    ap.add_argument("--model", default="qwen3.5:4b")
    ap.add_argument("--endpoint", default="http://localhost:11434")
    ap.add_argument("--timeout", type=int, default=600)
    ap.add_argument("--output")
    args = ap.parse_args()

    source = Path(args.source)
    if not source.exists():
        print(json.dumps({"status": "BLOCKED", "warnings": [f"BLOCKED: MISSING_PHOTO_ASSET {source}"]}))
        return 2

    with Image.open(source) as raw:
        image = raw.convert("RGB")
    buffer = io.BytesIO()
    image.save(buffer, format="PNG")
    encoded = base64.b64encode(buffer.getvalue()).decode("ascii")

    payload = {
        "model": args.model,
        "stream": False,
        "format": "json",
        "think": False,
        "options": {"temperature": 0.1, "num_predict": 400},
        "messages": [
            {"role": "system", "content": "Strict JSON only. No prices. No invented facts."},
            {"role": "user", "content": PROMPT, "images": [encoded]},
        ],
    }
    request = urllib.request.Request(
        args.endpoint.rstrip("/") + "/api/chat",
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    with urllib.request.urlopen(request, timeout=args.timeout) as response:
        data = json.load(response)
    content = str(data.get("message", {}).get("content", "")).strip()
    if content.startswith("```"):
        content = content.strip("`").strip()
        if content.lower().startswith("json"):
            content = content[4:].strip()
    parsed = json.loads(content)
    result = {"status": "OK", "source": str(source), "image_size": list(image.size), "probe": parsed}
    text = json.dumps(result, ensure_ascii=False, indent=2)
    if args.output:
        out = Path(args.output)
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(text + "\n", encoding="utf-8")
    print(text)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
