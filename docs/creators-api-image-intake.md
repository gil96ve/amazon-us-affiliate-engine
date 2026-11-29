# Amazon Creators API image intake

This repository fetches product images through the **Amazon Creators API**, the official successor to Product Advertising API 5.0 (PA-API 5). No Amazon listing page is scraped.

> PA-API 5 is deprecated. New integrations must use Creators API. The connector file still has the legacy name `scripts/fetch_paapi_images.py` so older references keep working, but the authentication and endpoint are Creators API.

## Where to get the API and credentials

Official references:

- Amazon Associates (US): <https://affiliate-program.amazon.com>
- Creators API documentation: <https://affiliate-program.amazon.com/creatorsapi/docs/en-us/>
- Sign up as an Associate: <https://affiliate-program.amazon.com/creatorsapi/docs/en-us/onboarding/sign-up-as-an-amazon-associate>
- Register for Creators API: <https://affiliate-program.amazon.com/creatorsapi/docs/en-us/onboarding/register-for-creators-api>
- Using cURL / request format: <https://affiliate-program.amazon.com/creatorsapi/docs/en-us/get-started/using-curl>
- Migration from PA-API: <https://affiliate-program.amazon.com/creatorsapi/docs/en-us/migrating-to-creatorsapi-from-paapi>

Steps inside Amazon:

1. Have an **Amazon Associates US** account that has been reviewed and fully accepted. Creators API signup is available only to accepted associates who have referred qualified sales. If acceptance is pending, use the Associates **Contact Us** form.
2. Sign in at <https://affiliate-program.amazon.com>.
3. Go to **Tools → Creators API**.
4. Choose **Create Application**, give it a name, then **Add New Credential**.
5. Copy the **Credential ID**, **Secret** and **Version**. The portal shows the version to use (for North America / US this is typically `3.1`).
6. Save those values outside this repository. Do not paste them into chat, `docs/`, `data/` or any tracked file.

Limits documented by Amazon: up to two applications per store and up to two credentials per application. Only the primary account owner can sign up.

## Store credentials outside the repository

PowerShell:

```powershell
$clientId = Read-Host -AsSecureString "Creators API Credential ID"
$clientSecret = Read-Host -AsSecureString "Creators API Secret"
$path = Join-Path $env:USERPROFILE ".amazon_creators_api_credentials.json"
[pscustomobject]@{
  client_id     = [System.Net.NetworkCredential]::new("", $clientId).Password
  client_secret = [System.Net.NetworkCredential]::new("", $clientSecret).Password
  version       = "3.1"
  partner_tag   = "vettedgearlab-20"
} | ConvertTo-Json | Set-Content -Path $path -Encoding UTF8
icacls $path /inheritance:r /grant "$($env:USERNAME):F"
```

Use the exact `version` shown in the Amazon portal if it is not `3.1`.

Environment variables are also accepted: `AMAZON_CREATORS_API_CLIENT_ID`, `AMAZON_CREATORS_API_CLIENT_SECRET`, `AMAZON_CREATORS_API_CREDENTIAL_VERSION` and `AMAZON_CREATORS_API_PARTNER_TAG`. The file above is preferred because it avoids shell history.

## Validate

```sh
python scripts/fetch_paapi_images.py --dry-run
```

Expected when credentials are configured:

```json
{
  "status": "OK",
  "mode": "dry_run",
  "api": "creators_api",
  "credential_source": "local_only",
  "credential_version": "3.1",
  "to_fetch": ["..."]
}
```

Expected when they are missing:

```json
{"status": "BLOCKED", "warnings": ["BLOCKED: MISSING_CREATORS_API_CREDENTIALS"]}
```

## Fetch images

Pilot first, then the rest:

```sh
python scripts/fetch_paapi_images.py --limit 3
python scripts/fetch_paapi_images.py
```

The connector:

- obtains an OAuth 2.0 token from Login with Amazon using `client_credentials` and scope `creatorsapi::default`;
- calls `POST https://creatorsapi.amazon/catalog/v1/getItems` with `x-marketplace: www.amazon.com`;
- requests `itemInfo.title`, `images.primary.small`, `images.primary.large` and `images.variants.large`;
- saves a cleaned JPEG to `assets/products/<ASIN>.jpg`;
- strips EXIF/XMP/ICC during conversion;
- writes `data/creators_api_image_manifest.json` with the source host, hashes and sizes;
- updates **existing** records in `data/media_briefs.json` with `source_rights: "creators_api"` and the local source path. It does not invent incomplete brief records.
- never prints or stores the client ID, secret or access token.

The NOCO GB40 operator-owned photo remains authoritative and is skipped because its JPEG already exists.

## Next media step

After the pilot, run the local vision probe and renderer per ASIN:

```sh
python scripts/probe_photo_bbox.py --source assets/products/<ASIN>.jpg
python scripts/build_runway_media.py --asin <ASIN> --slug <slug> \
  --product-bbox <x1,y1,x2,y2> --combo-bbox <x1,y1,x2,y2>
```

Skill 04 then creates the complete media brief from the real photo, and skill 05 renders hero, accessories and the 2.5D runway sequence.

## Fail-closed codes

- `BLOCKED: MISSING_CREATORS_API_CREDENTIALS`
- `BLOCKED: INVALID_CREDENTIAL_VERSION`
- `BLOCKED: INVALID_PARTNER_TAG`
- `BLOCKED: CREATORS_API_AUTH_ERROR <code>`
- `BLOCKED: CREATORS_API_ERROR <code>`
- `BLOCKED: CREATORS_API_NETWORK_ERROR <type>`
- `BLOCKED: MISSING_ACCESS_TOKEN`
- `BLOCKED: MISSING_FIELD <asin>`
- `BLOCKED: MISSING_PHOTO_ASSET <asin>`
- `BLOCKED: IMAGE_DOWNLOAD_FAILED <asin> <type>`

No image is downloaded and no rights record is changed when authentication or the API call fails.
