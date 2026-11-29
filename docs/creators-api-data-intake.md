# Amazon Creators API data intake

This repository uses the **Amazon Creators API**, the official successor to Product Advertising API 5.0, to **verify product text**. It does not scrape Amazon pages.

> Policy change after the April 14, 2026 Program Policies review: Product Advertising Content images may not be stored or cached locally. This connector is now **data-only**. The legacy filename `scripts/fetch_paapi_images.py` is kept so older references keep working.

## What the API is used for

- Verify a product title for a given ASIN.
- Record `retrieved_at`, `expires_at` and a hash as human-reviewed evidence.
- Identify the connector as an Agent: `User-Agent: Agent/vettedgearlab-affiliate-engine`.

## What the API is not used for

- No image download, no local image file and no rehosting of Amazon images.
- No passage of Amazon data to Ollama, an LLM or any training pipeline.
- No static price, rating, review text or availability claim in published pages.
- No use outside `www.amazon.com` traffic.

Final photos must come from the operator or a documented license. Concept sets remain drafts.

## Official references

- Amazon Associates US: <https://affiliate-program.amazon.com>
- Creators API documentation: <https://affiliate-program.amazon.com/creatorsapi/docs/en-us/>
- Sign up as an Associate: <https://affiliate-program.amazon.com/creatorsapi/docs/en-us/onboarding/sign-up-as-an-amazon-associate>
- Register for Creators API: <https://affiliate-program.amazon.com/creatorsapi/docs/en-us/onboarding/register-for-creators-api>
- Request format: <https://affiliate-program.amazon.com/creatorsapi/docs/en-us/get-started/using-curl>
- Migration from PA-API: <https://affiliate-program.amazon.com/creatorsapi/docs/en-us/migrating-to-creatorsapi-from-paapi>
- Associates Program Policies: <https://affiliate-program.amazon.com/help/operating/policies>

Amazon documents up to two applications per store and two credentials per application. Only the primary account owner can sign up.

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

Use the exact `version` shown in the Amazon portal if it is not `3.1`. Never paste credentials into chat, `docs/`, `data/` or a commit.

Environment variables are also accepted: `AMAZON_CREATORS_API_CLIENT_ID`, `AMAZON_CREATORS_API_CLIENT_SECRET`, `AMAZON_CREATORS_API_CREDENTIAL_VERSION` and `AMAZON_CREATORS_API_PARTNER_TAG`.

## Validate and verify

Dry run:

```sh
python scripts/fetch_paapi_images.py --dry-run
```

Pilot, then full verification:

```sh
python scripts/fetch_paapi_images.py --limit 3
python scripts/fetch_paapi_images.py
```

Expected dry-run shape when credentials are configured:

```json
{
  "status": "OK",
  "mode": "dry_run_data_only",
  "api": "creators_api",
  "credential_source": "local_only",
  "user_agent": "Agent/vettedgearlab-affiliate-engine",
  "image_downloads": 0,
  "to_verify": ["..."]
}
```

Expected when credentials are missing:

```json
{"status": "BLOCKED", "warnings": ["BLOCKED: MISSING_CREATORS_API_CREDENTIALS"]}
```

The connector:

- obtains an OAuth token with `client_credentials` and scope `creatorsapi::default`;
- calls `POST https://creatorsapi.amazon/catalog/v1/getItems` with `x-marketplace: www.amazon.com`;
- requests `itemInfo.title` only;
- writes `data/creators_api_product_data.json` with a 24-hour expiry;
- never prints or stores the client ID, secret or access token;
- never downloads an image.

## Using the result

The output is evidence for a human reviewer. Before any artifact is created, copy the verified values into an evidence pack as described in `docs/research-first-strategy.md`, then run:

```sh
python scripts/validate_research_evidence.py --asin <ASIN>
```

A media renderer may only run after an operator-owned photo and rights record exist for that ASIN. The NOCO GB40 photo remains the only complete real-photo set.

## Fail-closed codes

- `BLOCKED: MISSING_CREATORS_API_CREDENTIALS`
- `BLOCKED: INVALID_CREDENTIAL_VERSION`
- `BLOCKED: INVALID_PARTNER_TAG`
- `BLOCKED: CREATORS_API_AUTH_ERROR <code>`
- `BLOCKED: CREATORS_API_ERROR <code>`
- `BLOCKED: CREATORS_API_NETWORK_ERROR <type>`
- `BLOCKED: MISSING_ACCESS_TOKEN`
- `BLOCKED: MISSING_FIELD <asin>`
- `BLOCKED: MISSING_TITLE <asin>`
