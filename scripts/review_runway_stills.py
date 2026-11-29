#!/usr/bin/env python3
"""Advisory local vision check for the two runway stills.

No upload. Uses Ollama qwen3.5:4b on localhost. Reports only observable facts.
"""
from __future__ import annotations

import argparse
import base64
import json
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

PROMPT = """Evaluate these two product stills as a pair. Return ONLY valid JSON.
Describe only what is visibly present. Do not invent specs, prices, ratings or features.
{
  "image_1": {
    "product_is_centered": true,
    "product_is_dominant": true,
    "product_detail_clear": true,
    "cta_visible": true,
    "disclosure_visible": true,
    "note": "short"
  },
  "image_2": {
    "product_visible": true,
    "accessories_visible": true,
    "accessory_examples": ["short names"],
    "cta_visible": true,
    "disclosure_visible": true,
    "note": "short"
  },
  "static_price_present": false,
  "invented_claim_present": false,
  "confidence_0_10": 0
}
Exact expected CTA text: Check Latest Price on Amazon
Exact expected disclosure text: As an Amazon Associate I earn from qualifying purchases.
"""


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--folder", default="docs/media/noco-boost-gb40")
    ap.add_argument("--model", default="qwen3.5:4b")
    ap.add_argument("--endpoint", default="http://localhost:11434")
    ap.add_argument("--timeout", type=int, default=600)
    ap.add_argument("--output", default="data/runway_still_review.json")
    args = ap.parse_args()

    folder = Path(args.folder)
    images = [folder / "image-1.png", folder / "image-2.png"]
    missing = [str(path) for path in images if not path.exists()]
    if missing:
        print(json.dumps({"status": "BLOCKED", "warnings": [f"BLOCKED: MISSING_FIELD {path}" for path in missing]}))
        return 2

    encoded = [base64.b64encode(path.read_bytes()).decode("ascii") for path in images]
    payload = {
        "model": args.model,
        "stream": False,
        "format": "json",
        "think": False,
        "options": {"temperature": 0.1, "num_predict": 500},
        "messages": [
            {"role": "system", "content": "Strict JSON only. No invented facts. No prices."},
            {"role": "user", "content": PROMPT, "images": encoded},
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
    review = json.loads(content)
    document = {
        "schema_version": "1.0",
        "generated_at": datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z"),
        "advisory_only": True,
        "model": args.model,
        "privacy": "localhost only; no upload",
        "files": [str(path) for path in images],
        "review": review,
    }
    out = Path(args.output)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(document, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(document, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
