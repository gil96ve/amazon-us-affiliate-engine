#!/usr/bin/env python3
"""Verify product data through Amazon Creators API. DATA ONLY — no image downloads.

The legacy filename is kept so existing references keep working, but the
behavior changed after the 2026-04-14 Associates Program Policies review:

- Product Advertising Content images must not be stored or cached locally.
  Only a link to such an image may be stored, and only for up to 24 hours.
- This connector therefore requests ``itemInfo.title`` only and never fetches,
  writes or rehosts an Amazon image.
- The data is evidence for a human reviewer. It must never be passed to an LLM
  or used to train or improve a model.
- As an autonomous Agent, every request identifies itself with
  ``User-Agent: Agent/vettedgearlab-affiliate-engine``.

Secrets are read only from local environment variables or a user-profile JSON
file. No key is printed, logged or written into the repository.

Credentials file (outside the repo):
  %USERPROFILE%\\.amazon_creators_api_credentials.json
    {
      "client_id": "...",
      "client_secret": "...",
      "version": "3.1",
      "partner_tag": "vettedgearlab-20"
    }

Environment variables:
  AMAZON_CREATORS_API_CLIENT_ID
  AMAZON_CREATORS_API_CLIENT_SECRET
  AMAZON_CREATORS_API_CREDENTIAL_VERSION  (default: 3.1)
  AMAZON_CREATORS_API_PARTNER_TAG
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import sys
import time
import urllib.error
import urllib.request
from datetime import datetime, timedelta, timezone
from pathlib import Path

MARKETPLACE = "www.amazon.com"
API_URL = "https://creatorsapi.amazon/catalog/v1/getItems"
EXPECTED_TAG = "vettedgearlab-20"
AGENT_NAME = "vettedgearlab-affiliate-engine"
TOKEN_ENDPOINTS = {
    "3.1": "https://api.amazon.com/auth/o2/token",
    "3.2": "https://api.amazon.co.uk/auth/o2/token",
    "3.3": "https://api.amazon.co.jp/auth/o2/token",
}
RESOURCES = ["itemInfo.title"]


def utc_now() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def agent_headers(extra: dict | None = None) -> dict:
    headers = {"User-Agent": f"Agent/{AGENT_NAME}"}
    if extra:
        headers.update(extra)
    return headers


def sha256_hex(value: bytes) -> str:
    return hashlib.sha256(value).hexdigest()


def ci_get(obj: object, key: str, default=None):
    """Case-insensitive dictionary lookup for API responses."""
    if not isinstance(obj, dict):
        return default
    if key in obj:
        return obj[key]
    wanted = key.lower()
    for candidate, value in obj.items():
        if str(candidate).lower() == wanted:
            return value
    return default


def load_credentials() -> dict:
    client_id = ""
    client_secret = ""
    version = ""
    tag = ""

    file_path = Path.home() / ".amazon_creators_api_credentials.json"
    if file_path.exists():
        try:
            data = json.loads(file_path.read_text(encoding="utf-8-sig"))
            client_id = str(data.get("client_id", "")).strip()
            client_secret = str(data.get("client_secret", "")).strip()
            version = str(data.get("version", "")).strip()
            tag = str(data.get("partner_tag", "")).strip()
        except (OSError, ValueError):
            pass

    client_id = os.environ.get("AMAZON_CREATORS_API_CLIENT_ID", "").strip() or client_id
    client_secret = os.environ.get("AMAZON_CREATORS_API_CLIENT_SECRET", "").strip() or client_secret
    version = os.environ.get("AMAZON_CREATORS_API_CREDENTIAL_VERSION", "").strip() or version
    tag = os.environ.get("AMAZON_CREATORS_API_PARTNER_TAG", "").strip() or tag
    version = version or "3.1"
    tag = tag or EXPECTED_TAG

    if not client_id or not client_secret:
        raise RuntimeError("BLOCKED: MISSING_CREATORS_API_CREDENTIALS")
    if version not in TOKEN_ENDPOINTS:
        raise RuntimeError("BLOCKED: INVALID_CREDENTIAL_VERSION")
    if tag != EXPECTED_TAG:
        raise RuntimeError("BLOCKED: INVALID_PARTNER_TAG")
    return {
        "client_id": client_id,
        "client_secret": client_secret,
        "version": version,
        "tag": tag,
    }


def _error_code(exc: urllib.error.HTTPError) -> str:
    body = exc.read().decode("utf-8", "replace")
    try:
        parsed = json.loads(body)
    except ValueError:
        return f"HTTP_{exc.code}"
    for key in ("code", "error", "message", "error_description"):
        value = ci_get(parsed, key)
        if value:
            return str(value)[:80]
    return f"HTTP_{exc.code}"


def fetch_access_token(creds: dict) -> str:
    endpoint = TOKEN_ENDPOINTS[creds["version"]]
    body = json.dumps({
        "grant_type": "client_credentials",
        "client_id": creds["client_id"],
        "client_secret": creds["client_secret"],
        "scope": "creatorsapi::default",
    }, separators=(",", ":")).encode("utf-8")
    request = urllib.request.Request(
        endpoint,
        data=body,
        headers=agent_headers({"Content-Type": "application/json"}),
        method="POST",
    )
    try:
        with urllib.request.urlopen(request, timeout=60) as response:
            parsed = json.load(response)
    except urllib.error.HTTPError as exc:
        raise RuntimeError(f"BLOCKED: CREATORS_API_AUTH_ERROR {_error_code(exc)}") from exc
    except urllib.error.URLError as exc:
        raise RuntimeError(f"BLOCKED: CREATORS_API_NETWORK_ERROR {type(exc.reason).__name__}") from exc
    token = ci_get(parsed, "access_token")
    if not token:
        raise RuntimeError("BLOCKED: MISSING_ACCESS_TOKEN")
    return str(token)


def get_items(asins: list[str], creds: dict, token: str) -> dict:
    payload = {
        "itemIds": asins,
        "itemIdType": "ASIN",
        "marketplace": MARKETPLACE,
        "partnerTag": creds["tag"],
        "resources": RESOURCES,
    }
    body = json.dumps(payload, separators=(",", ":")).encode("utf-8")
    request = urllib.request.Request(
        API_URL,
        data=body,
        headers=agent_headers({
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json",
            "x-marketplace": MARKETPLACE,
        }),
        method="POST",
    )
    try:
        with urllib.request.urlopen(request, timeout=60) as response:
            return json.load(response)
    except urllib.error.HTTPError as exc:
        raise RuntimeError(f"BLOCKED: CREATORS_API_ERROR {_error_code(exc)}") from exc
    except urllib.error.URLError as exc:
        raise RuntimeError(f"BLOCKED: CREATORS_API_NETWORK_ERROR {type(exc.reason).__name__}") from exc


def title_from(item: dict) -> str:
    info = ci_get(item, "ItemInfo", {}) or {}
    title = ci_get(info, "Title", {}) or {}
    return str(ci_get(title, "DisplayValue", "") or "")


def load_catalog_asins() -> list[str]:
    catalog = json.loads(Path("data/catalog.json").read_text(encoding="utf-8"))
    return [str(item["asin"]) for item in catalog.get("items", []) if item.get("asin")]


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--limit", type=int, default=0, help="Max ASINs to verify; 0 = all")
    ap.add_argument("--dry-run", action="store_true", help="Validate credentials and list ASINs only")
    ap.add_argument("--output", default="data/creators_api_product_data.json")
    args = ap.parse_args()

    try:
        creds = load_credentials()
    except RuntimeError as exc:
        print(json.dumps({"status": "BLOCKED", "warnings": [str(exc)]}, ensure_ascii=False))
        return 2

    asins = load_catalog_asins()
    target = asins[:args.limit] if args.limit else asins

    if args.dry_run:
        print(json.dumps({
            "status": "OK",
            "mode": "dry_run_data_only",
            "api": "creators_api",
            "credential_source": "local_only",
            "credential_version": creds["version"],
            "user_agent": f"Agent/{AGENT_NAME}",
            "image_downloads": 0,
            "to_verify": target,
        }, ensure_ascii=False, indent=2))
        return 0

    if not target:
        print(json.dumps({"status": "OK", "mode": "no_op", "to_verify": []}, ensure_ascii=False))
        return 0

    token = fetch_access_token(creds)
    retrieved_at = utc_now()
    expires_at = (datetime.now(timezone.utc) + timedelta(hours=24)).replace(
        microsecond=0
    ).isoformat().replace("+00:00", "Z")
    records: list[dict] = []
    warnings: list[str] = []

    for start in range(0, len(target), 10):
        chunk = target[start:start + 10]
        response = get_items(chunk, creds, token)
        items = ci_get(ci_get(response, "ItemsResult", {}), "Items", []) or []
        by_asin = {
            str(ci_get(item, "ASIN", "")): item
            for item in items if isinstance(item, dict)
        }
        for asin in chunk:
            item = by_asin.get(asin)
            if not item:
                warnings.append(f"BLOCKED: MISSING_FIELD {asin}")
                continue
            title = title_from(item)
            if not title:
                warnings.append(f"BLOCKED: MISSING_TITLE {asin}")
                continue
            payload = json.dumps({"asin": asin, "title": title}, ensure_ascii=False, sort_keys=True)
            records.append({
                "asin": asin,
                "title_from_api": title,
                "source": "creators_api",
                "source_rights": "creators_api_text_evidence",
                "retrieved_at": retrieved_at,
                "expires_at": expires_at,
                "evidence_sha256": sha256_hex(payload.encode("utf-8")),
                "ai_use": "PROHIBITED",
                "image_stored": False,
            })
        time.sleep(1)

    document = {
        "schema_version": "1.0",
        "api": "Amazon Creators API",
        "purpose": "human-reviewed product evidence only",
        "marketplace": MARKETPLACE,
        "partner_tag": EXPECTED_TAG,
        "credential_version": creds["version"],
        "user_agent": f"Agent/{AGENT_NAME}",
        "retrieved_at": retrieved_at,
        "expires_at": expires_at,
        "cache_rule": "Non-image Product Advertising Content is evidence for at most 24 hours.",
        "items": records,
        "warnings": warnings,
    }
    output = Path(args.output)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(document, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({
        "status": "OK",
        "mode": "data_only",
        "api": "creators_api",
        "verified": len(records),
        "image_downloads": 0,
        "warnings": warnings,
        "output": str(output),
    }, ensure_ascii=False, indent=2))
    return 0 if not warnings else 1


if __name__ == "__main__":
    raise SystemExit(main())
