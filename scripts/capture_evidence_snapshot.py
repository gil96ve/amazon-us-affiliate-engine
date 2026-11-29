#!/usr/bin/env python3
"""Capture a verifiable local snapshot of an official source.

Usage:
    python scripts/capture_evidence_snapshot.py <url> <output_path>

The raw response bytes are written unchanged to ``output_path``. The command
prints JSON with the retrieval time and SHA-256 of those exact bytes, so an
evidence pack can reference both the snapshot path and the digest.

This script only stores public policy pages and manufacturer documentation.
It never stores Amazon Program Content, product images or page screenshots.
"""
from __future__ import annotations

import hashlib
import json
import sys
import urllib.error
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

AGENT_NAME = "vettedgearlab-affiliate-engine"


def main() -> int:
    if len(sys.argv) != 3:
        print(json.dumps({
            "status": "BLOCKED",
            "reason": "USAGE: capture_evidence_snapshot.py <url> <output_path>",
        }, ensure_ascii=False))
        return 2

    url, raw_path = sys.argv[1], sys.argv[2]
    if not url.startswith("https://"):
        print(json.dumps({"status": "BLOCKED", "reason": "HTTPS_REQUIRED"}, ensure_ascii=False))
        return 2

    request = urllib.request.Request(
        url,
        headers={
            "User-Agent": f"Agent/{AGENT_NAME}",
            "Accept-Language": "en-US,en;q=0.9",
        },
        method="GET",
    )
    try:
        with urllib.request.urlopen(request, timeout=60) as response:
            payload = response.read()
            final_url = response.geturl()
            status = response.status
    except urllib.error.HTTPError as exc:
        print(json.dumps({
            "status": "BLOCKED", "reason": "HTTP_ERROR", "code": exc.code,
            "url": url,
        }, ensure_ascii=False))
        return 1
    except urllib.error.URLError as exc:
        print(json.dumps({
            "status": "BLOCKED", "reason": "NETWORK_ERROR",
            "detail": type(exc.reason).__name__, "url": url,
        }, ensure_ascii=False))
        return 1

    if status != 200 or not payload:
        print(json.dumps({
            "status": "BLOCKED", "reason": "EMPTY_RESPONSE",
            "code": status, "url": url,
        }, ensure_ascii=False))
        return 1

    output = Path(raw_path)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_bytes(payload)
    retrieved_at = datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")
    print(json.dumps({
        "status": "OK",
        "url": url,
        "final_url": final_url,
        "retrieved_at": retrieved_at,
        "sha256": hashlib.sha256(payload).hexdigest(),
        "bytes": len(payload),
        "snapshot_path": str(output).replace("\\", "/"),
    }, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
