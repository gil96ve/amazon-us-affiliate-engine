#!/usr/bin/env python3
"""Fetch rights-cleared product images via Amazon Product Advertising API 5.0.

Secrets are read only from local environment variables or a user-profile JSON
file. No key is printed, logged or written into the repository.

Credentials file (outside the repo):
  %USERPROFILE%\\.amazon_paapi_credentials.json
    {
      "access_key": "...",
      "secret_key": "...",
      "partner_tag": "vettedgearlab-20"
    }

Environment variables:
  AMAZON_PAAPI_ACCESS_KEY
  AMAZON_PAAPI_SECRET_KEY
  AMAZON_PAAPI_PARTNER_TAG   (optional; defaults to vettedgearlab-20)
"""
from __future__ import annotations

import argparse
import base64
import hashlib
import hmac
import io
import json
import sys
import time
import urllib.error
import urllib.request
from urllib.parse import urlparse
from datetime import datetime, timezone
from pathlib import Path

from PIL import Image

REGION = "us-east-1"
SERVICE = "ProductAdvertisingAPI"
HOST = "webservices.amazon.com"
PATH = "/paapi5/getitems"
TARGET = "com.amazon.paapi5.v1.ProductAdvertisingAPIv1.GetItems"
EXPECTED_TAG = "vettedgearlab-20"


def sha256_hex(value: bytes) -> str:
    return hashlib.sha256(value).hexdigest()


def hmac_key(key: bytes, msg: str) -> bytes:
    return hmac.new(key, msg.encode("utf-8"), hashlib.sha256).digest()


def load_credentials() -> dict:
    access = ""
    secret = ""
    tag = ""

    file_path = Path.home() / ".amazon_paapi_credentials.json"
    if file_path.exists():
        try:
            data = json.loads(file_path.read_text(encoding="utf-8"))
            access = str(data.get("access_key", "")).strip()
            secret = str(data.get("secret_key", "")).strip()
            tag = str(data.get("partner_tag", "")).strip()
        except (OSError, ValueError):
            pass

    access = __import__("os").environ.get("AMAZON_PAAPI_ACCESS_KEY", "").strip() or access
    secret = __import__("os").environ.get("AMAZON_PAAPI_SECRET_KEY", "").strip() or secret
    tag = __import__("os").environ.get("AMAZON_PAAPI_PARTNER_TAG", "").strip() or tag
    tag = tag or EXPECTED_TAG

    if not access or not secret:
        raise RuntimeError("BLOCKED: MISSING_PAAPI_CREDENTIALS")
    if tag != EXPECTED_TAG:
        raise RuntimeError("BLOCKED: INVALID_PARTNER_TAG")
    return {"access": access, "secret": secret, "tag": tag}


def signed_request(payload: dict, creds: dict) -> urllib.request.Request:
    body = json.dumps(payload, separators=(",", ":")).encode("utf-8")
    now = datetime.now(timezone.utc)
    amz_date = now.strftime("%Y%m%dT%H%M%SZ")
    date_stamp = now.strftime("%Y%m%d")

    canonical_headers = (
        "content-type:application/json\n"
        f"host:{HOST}\n"
        f"x-amz-date:{amz_date}\n"
        f"x-amz-target:{TARGET}\n"
    )
    signed_headers = "content-type;host;x-amz-date;x-amz-target"
    canonical_request = "\n".join([
        "POST", PATH, "", canonical_headers, signed_headers, sha256_hex(body),
    ])
    scope = f"{date_stamp}/{REGION}/{SERVICE}/aws4_request"
    string_to_sign = "\n".join([
        "AWS4-HMAC-SHA256", amz_date, scope, sha256_hex(canonical_request.encode("utf-8")),
    ])
    signing_key = hmac_key(hmac_key(hmac_key(hmac_key(
        ("AWS4" + creds["secret"]).encode("utf-8"), date_stamp
    ), REGION), SERVICE), "aws4_request")
    signature = hmac.new(signing_key, string_to_sign.encode("utf-8"), hashlib.sha256).hexdigest()
    authorization = (
        f"AWS4-HMAC-SHA256 Credential={creds['access']}/{scope}, "
        f"SignedHeaders={signed_headers}, Signature={signature}"
    )
    return urllib.request.Request(
        f"https://{HOST}{PATH}",
        data=body,
        headers={
            "Content-Type": "application/json",
            "X-Amz-Date": amz_date,
            "X-Amz-Target": TARGET,
            "Authorization": authorization,
        },
        method="POST",
    )


def get_items(asins: list[str], creds: dict) -> dict:
    payload = {
        "ItemIds": asins,
        "Resources": ["ItemInfo.Title", "Images.Primary.Large", "Images.Variants.Large"],
        "PartnerTag": creds["tag"],
        "Marketplace": "www.amazon.com",
    }
    request = signed_request(payload, creds)
    try:
        with urllib.request.urlopen(request, timeout=60) as response:
            return json.load(response)
    except urllib.error.HTTPError as exc:
        body = exc.read().decode("utf-8", "replace")
        try:
            parsed = json.loads(body)
            codes = [str(e.get("Code", "")) for e in parsed.get("Errors", [])]
            message = ",".join(c for c in codes if c) or "HTTP_ERROR"
        except ValueError:
            message = "HTTP_ERROR"
        raise RuntimeError(f"BLOCKED: PAAPI_ERROR {message}") from exc
    except urllib.error.URLError as exc:
        raise RuntimeError(f"BLOCKED: PAAPI_NETWORK_ERROR {type(exc.reason).__name__}") from exc


def clean_image(data: bytes, out_path: Path) -> tuple[int, int]:
    with Image.open(io.BytesIO(data)) as raw:
        image = raw.convert("RGB")
    out_path.parent.mkdir(parents=True, exist_ok=True)
    image.save(out_path, format="JPEG", quality=92, optimize=True, progressive=True)
    return image.size


def image_urls(item: dict) -> list[str]:
    urls: list[str] = []
    images = item.get("Images", {}) if isinstance(item.get("Images"), dict) else {}
    primary = images.get("Primary", {}) if isinstance(images.get("Primary"), dict) else {}
    large = primary.get("Large", {}) if isinstance(primary.get("Large"), dict) else {}
    if large.get("URL"):
        urls.append(str(large["URL"]))
    for variant in images.get("Variants", []) or []:
        if not isinstance(variant, dict):
            continue
        variant_large = variant.get("Large", {}) if isinstance(variant.get("Large"), dict) else {}
        if variant_large.get("URL") and variant_large["URL"] not in urls:
            urls.append(str(variant_large["URL"]))
        if len(urls) >= 3:
            break
    return urls


def load_state() -> tuple[list[str], dict]:
    catalog = json.loads(Path("data/catalog.json").read_text(encoding="utf-8"))
    asins = [str(item["asin"]) for item in catalog.get("items", []) if item.get("asin")]
    briefs_path = Path("data/media_briefs.json")
    briefs = json.loads(briefs_path.read_text(encoding="utf-8")) if briefs_path.exists() else {"schema_version": "1.0", "records": []}
    return asins, briefs


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--limit", type=int, default=0, help="Max ASINs to process; 0 = all missing")
    ap.add_argument("--dry-run", action="store_true", help="Validate credentials and list ASINs only")
    ap.add_argument("--assets-dir", default="assets/products")
    ap.add_argument("--briefs", default="data/media_briefs.json")
    ap.add_argument("--output-manifest", default="data/paapi_image_manifest.json")
    args = ap.parse_args()

    try:
        creds = load_credentials()
    except RuntimeError as exc:
        print(json.dumps({"status": "BLOCKED", "warnings": [str(exc)]}, ensure_ascii=False))
        return 2

    asins, briefs = load_state()
    existing = {str(r.get("asin")) for r in briefs.get("records", []) if r.get("source_rights") == "operator_owned"}
    missing = [a for a in asins if a not in existing and not (Path(args.assets_dir) / f"{a}.jpg").exists()]
    if args.limit:
        missing = missing[:args.limit]

    if args.dry_run:
        print(json.dumps({"status": "OK", "mode": "dry_run", "credential_source": "local_only", "to_fetch": missing}, ensure_ascii=False, indent=2))
        return 0

    if not missing:
        print(json.dumps({"status": "OK", "mode": "no_op", "to_fetch": []}, ensure_ascii=False))
        return 0

    manifest = {
        "schema_version": "1.0",
        "source_rights": "pa_api",
        "marketplace": "www.amazon.com",
        "partner_tag": EXPECTED_TAG,
        "images": [],
        "warnings": [],
    }

    for start in range(0, len(missing), 10):
        chunk = missing[start:start + 10]
        response = get_items(chunk, creds)
        items = response.get("ItemsResult", {}).get("Items", []) or []
        by_asin = {str(item.get("ASIN")): item for item in items if isinstance(item, dict)}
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
                manifest["warnings"].append(f"BLOCKED: IMAGE_DOWNLOAD_FAILED {asin} {type(exc.reason).__name__}")
                continue
            out = Path(args.assets_dir) / f"{asin}.jpg"
            size = clean_image(raw, out)
            title = ""
            info = item.get("ItemInfo", {}) if isinstance(item.get("ItemInfo"), dict) else {}
            title_obj = info.get("Title", {}) if isinstance(info.get("Title"), dict) else {}
            title = str(title_obj.get("DisplayValue", ""))
            manifest["images"].append({
                "asin": asin,
                "title_from_api": title,
                "source": "pa_api",
                "source_url_host": urlparse(url).netloc,
                "path": str(out),
                "size": list(size),
                "sha256": hashlib.sha256(out.read_bytes()).hexdigest(),
                "metadata_stripped": True,
            })
            record = next((r for r in briefs.get("records", []) if r.get("asin") == asin), None)
            if record is None:
                record = {"schema_version": "1.0", "asin": asin, "source_rights": "pa_api"}
                briefs.setdefault("records", []).append(record)
            else:
                record["source_rights"] = "pa_api"
            record["source_photo"] = str(out)
            record["source_rights_note"] = "Downloaded via Product Advertising API 5.0; metadata stripped locally."
        time.sleep(1)

    briefs_path = Path(args.briefs)
    briefs_path.write_text(json.dumps(briefs, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    out_manifest = Path(args.output_manifest)
    out_manifest.parent.mkdir(parents=True, exist_ok=True)
    out_manifest.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({
        "status": "OK",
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
