#!/usr/bin/env python3
"""Fetch rights-cleared product images via Amazon Creators API.

PA-API 5.0 is deprecated; its successor is the Amazon Creators API. The legacy
filename is kept so existing references keep working.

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
import io
import json
import os
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

from PIL import Image

MARKETPLACE = "www.amazon.com"
API_URL = "https://creatorsapi.amazon/catalog/v1/getItems"
EXPECTED_TAG = "vettedgearlab-20"
TOKEN_ENDPOINTS = {
    "3.1": "https://api.amazon.com/auth/o2/token",
    "3.2": "https://api.amazon.co.uk/auth/o2/token",
    "3.3": "https://api.amazon.co.jp/auth/o2/token",
}
RESOURCES = [
    "itemInfo.title",
    "images.primary.small",
    "images.primary.large",
    "images.variants.large",
]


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
            data = json.loads(file_path.read_text(encoding="utf-8"))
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
        headers={"Content-Type": "application/json"},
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
        headers={
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json",
            "x-marketplace": MARKETPLACE,
        },
        method="POST",
    )
    try:
        with urllib.request.urlopen(request, timeout=60) as response:
            return json.load(response)
    except urllib.error.HTTPError as exc:
        raise RuntimeError(f"BLOCKED: CREATORS_API_ERROR {_error_code(exc)}") from exc
    except urllib.error.URLError as exc:
        raise RuntimeError(f"BLOCKED: CREATORS_API_NETWORK_ERROR {type(exc.reason).__name__}") from exc


def image_urls(item: dict) -> list[str]:
    urls: list[str] = []
    images = ci_get(item, "Images", {}) or {}

    def add_from(container: object) -> None:
        for size in ("Large", "Medium", "Small"):
            candidate = ci_get(container, size, {}) or {}
            url = ci_get(candidate, "URL")
            if url and str(url) not in urls:
                urls.append(str(url))

    add_from(ci_get(images, "Primary", {}) or {})
    for variant in ci_get(images, "Variants", []) or []:
        if isinstance(variant, dict):
            add_from(variant)
        if len(urls) >= 3:
            break
    return urls[:3]


def title_from(item: dict) -> str:
    info = ci_get(item, "ItemInfo", {}) or {}
    title = ci_get(info, "Title", {}) or {}
    return str(ci_get(title, "DisplayValue", "") or "")


def clean_image(data: bytes, out_path: Path) -> tuple[int, int]:
    with Image.open(io.BytesIO(data)) as raw:
        image = raw.convert("RGB")
    out_path.parent.mkdir(parents=True, exist_ok=True)
    image.save(out_path, format="JPEG", quality=92, optimize=True, progressive=True)
    return image.size


def load_state() -> tuple[list[str], dict]:
    catalog = json.loads(Path("data/catalog.json").read_text(encoding="utf-8"))
    asins = [str(item["asin"]) for item in catalog.get("items", []) if item.get("asin")]
    briefs_path = Path("data/media_briefs.json")
    briefs = json.loads(briefs_path.read_text(encoding="utf-8")) if briefs_path.exists() else {
        "schema_version": "1.0", "records": []
    }
    return asins, briefs


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--limit", type=int, default=0, help="Max ASINs to process; 0 = all missing")
    ap.add_argument("--dry-run", action="store_true", help="Validate credentials and list ASINs only")
    ap.add_argument("--assets-dir", default="assets/products")
    ap.add_argument("--briefs", default="data/media_briefs.json")
    ap.add_argument("--output-manifest", default="data/creators_api_image_manifest.json")
    args = ap.parse_args()

    try:
        creds = load_credentials()
    except RuntimeError as exc:
        print(json.dumps({"status": "BLOCKED", "warnings": [str(exc)]}, ensure_ascii=False))
        return 2

    asins, briefs = load_state()
    missing = [a for a in asins if not (Path(args.assets_dir) / f"{a}.jpg").exists()]
    if args.limit:
        missing = missing[:args.limit]

    if args.dry_run:
        print(json.dumps({
            "status": "OK",
            "mode": "dry_run",
            "api": "creators_api",
            "credential_source": "local_only",
            "credential_version": creds["version"],
            "to_fetch": missing,
        }, ensure_ascii=False, indent=2))
        return 0

    if not missing:
        print(json.dumps({"status": "OK", "mode": "no_op", "to_fetch": []}, ensure_ascii=False))
        return 0

    token = fetch_access_token(creds)
    manifest = {
        "schema_version": "1.0",
        "api": "Amazon Creators API (successor to PA-API 5)",
        "source_rights": "creators_api",
        "marketplace": MARKETPLACE,
        "partner_tag": EXPECTED_TAG,
        "credential_version": creds["version"],
        "images": [],
        "warnings": [],
    }
    briefs_changed = False

    for start in range(0, len(missing), 10):
        chunk = missing[start:start + 10]
        response = get_items(chunk, creds, token)
        items = ci_get(ci_get(response, "ItemsResult", {}), "Items", []) or []
        by_asin = {
            str(ci_get(item, "ASIN", "")): item
            for item in items if isinstance(item, dict)
        }
        for asin in chunk:
            item = by_asin.get(asin)
            if not item:
                manifest["warnings"].append(f"BLOCKED: MISSING_FIELD {asin}")
                continue
            urls = image_urls(item)
            if not urls:
                manifest["warnings"].append(f"BLOCKED: MISSING_PHOTO_ASSET {asin}")
                continue
            url = urls[0]
            try:
                with urllib.request.urlopen(url, timeout=60) as image_response:
                    raw = image_response.read()
            except urllib.error.URLError as exc:
                manifest["warnings"].append(
                    f"BLOCKED: IMAGE_DOWNLOAD_FAILED {asin} {type(exc.reason).__name__}"
                )
                continue
            out = Path(args.assets_dir) / f"{asin}.jpg"
            size = clean_image(raw, out)
            manifest["images"].append({
                "asin": asin,
                "title_from_api": title_from(item),
                "source": "creators_api",
                "source_url_host": urllib.parse.urlparse(url).netloc,
                "path": str(out),
                "size": list(size),
                "sha256": sha256_hex(out.read_bytes()),
                "metadata_stripped": True,
            })
            record = next((r for r in briefs.get("records", []) if r.get("asin") == asin), None)
            if record is not None:
                record["source_rights"] = "creators_api"
                record["source_photo"] = str(out)
                record["source_rights_note"] = (
                    "Downloaded via Amazon Creators API; metadata stripped locally."
                )
                briefs_changed = True
        time.sleep(1)

    if briefs_changed:
        Path(args.briefs).write_text(
            json.dumps(briefs, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
        )
    out_manifest = Path(args.output_manifest)
    out_manifest.parent.mkdir(parents=True, exist_ok=True)
    out_manifest.write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    print(json.dumps({
        "status": "OK",
        "api": "creators_api",
        "fetched": len(manifest["images"]),
        "warnings": manifest["warnings"],
        "manifest": str(out_manifest),
    }, ensure_ascii=False, indent=2))
    return 0 if not manifest["warnings"] else 1


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except RuntimeError as exc:
        print(json.dumps({"status": "BLOCKED", "warnings": [str(exc)]}, ensure_ascii=False))
        sys.exit(2)
