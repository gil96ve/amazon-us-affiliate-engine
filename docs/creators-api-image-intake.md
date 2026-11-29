# Deprecated: Creators API image intake

This guide is superseded by [Creators API data intake](creators-api-data-intake.md).

After the April 14, 2026 Associates Program Policies review, Product Advertising Content images may not be stored or cached locally. The connector no longer downloads images. It verifies product text only and marks it for human review with a 24-hour expiry.

Use:

```sh
python scripts/fetch_paapi_images.py --dry-run
python scripts/validate_research_evidence.py --asin <ASIN>
```

Final photos must be operator-owned or covered by a documented license. See `docs/research-first-strategy.md` for the required evidence gate.
