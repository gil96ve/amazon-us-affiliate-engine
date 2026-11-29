# Amazon PA API image intake

This repository can now fetch product images through the official Product Advertising API 5.0 and declare them as `pa_api` rights in `data/media_briefs.json`. No Amazon listing page is scraped.

## Prerequisites

- An approved Amazon Associates account with **Product Advertising API access enabled**.
- Access Key and Secret Key from the PA API dashboard.
- Partner tag: `vettedgearlab-20`.
- Marketplace: `www.amazon.com`, region `us-east-1`.

If the account does not yet have PA API access, the API will return an eligibility error. The connector reports `BLOCKED: PAAPI_ERROR <code>` and does not download anything.

## Store credentials outside the repository

Do **not** paste keys into chat, `docs/`, `data/` or any tracked file. Use a file in your user profile, which is outside this repo and now also ignored by `.gitignore` if copied nearby.

PowerShell:

```powershell
$access = Read-Host -AsSecureString "PA API Access Key"
$secret = Read-Host -AsSecureString "PA API Secret Key"
$path = Join-Path $env:USERPROFILE ".amazon_paapi_credentials.json"
[pscustomobject]@{
  access_key  = [System.Net.NetworkCredential]::new("", $access).Password
  secret_key  = [System.Net.NetworkCredential]::new("", $secret).Password
  partner_tag = "vettedgearlab-20"
} | ConvertTo-Json | Set-Content -Path $path -Encoding UTF8
icacls $path /inheritance:r /grant "$($env:USERNAME):F"
```

Environment variables are also accepted (`AMAZON_PAAPI_ACCESS_KEY`, `AMAZON_PAAPI_SECRET_KEY`, optional `AMAZON_PAAPI_PARTNER_TAG`), but the file above is preferred because it avoids shell history.

## Validate

```sh
python scripts/fetch_paapi_images.py --dry-run
```

Expected when credentials are correct:

```json
{"status": "OK", "mode": "dry_run", "credential_source": "local_only", "to_fetch": [...]}
```

Expected when they are missing:

```json
{"status": "BLOCKED", "warnings": ["BLOCKED: MISSING_PAAPI_CREDENTIALS"]}
```

## Fetch images

Pilot first, then the rest:

```sh
python scripts/fetch_paapi_images.py --limit 3
python scripts/fetch_paapi_images.py
```

The connector:

- calls `GetItems` in chunks of 10 ASINs;
- requests `ItemInfo.Title`, `Images.Primary.Large` and `Images.Variants.Large`;
- saves a cleaned JPEG to `assets/products/<ASIN>.jpg`;
- strips EXIF/XMP/ICC during conversion;
- writes `data/paapi_image_manifest.json` with URLs' host, hashes and sizes;
- updates `data/media_briefs.json` with `source_rights: "pa_api"` for each fetched ASIN.

It never prints or stores the access key or secret key.

## Next media step

After the pilot, run the local vision probe and renderer per ASIN:

```sh
python scripts/probe_photo_bbox.py --source assets/products/<ASIN>.jpg
python scripts/build_runway_media.py --asin <ASIN> --slug <slug> \
  --product-bbox <x1,y1,x2,y2> --combo-bbox <x1,y1,x2,y2>
```

For the NOCO GB40, the operator-owned photo remains authoritative and is skipped by the PA API connector.

## Fail-closed codes

- `BLOCKED: MISSING_PAAPI_CREDENTIALS`
- `BLOCKED: INVALID_PARTNER_TAG`
- `BLOCKED: PAAPI_ERROR <code>`
- `BLOCKED: PAAPI_NETWORK_ERROR <type>`
- `BLOCKED: MISSING_FIELD <asin>`
- `BLOCKED: MISSING_PHOTO_ASSET <asin>`

No image is downloaded and no rights record is changed when any of these occur.
