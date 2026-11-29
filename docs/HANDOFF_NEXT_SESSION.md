# Handoff — Next session

**Status timestamp:** 2026-11-29T02:30:00Z
**Branch:** `main`, synced with `origin/main`
**Language:** chat `es-ES`; published artifacts `en-US`.

## Done in this session

- PR #17 merged: skill 05, runway renderer, rights assessment, local reviews.
- PR #18 merged: refreshed review contact sheet.
- Operator correction applied: `image-2.png` now uses `fit_contain` on the union crop `53,189,957,945` with 3% padding, so no accessory edge is discarded. Caption is `Unit, clamps, cable and pouch`.
- New still review: `data/runway_still_review.json`, confidence 10/10, lists clamps, cable, pouch and user guide, describes "all included accessories".
- `python scripts/validate_contracts.py` → `ok: true`, 0 errors, 0 warnings.
- `python tests/run_cold_tests.py` → 10/10.
- Engine version bumped to `1.2.1`.

## Pending operator decisions

1. **Approve or reject** the corrected `image-2.png` and the runway clip. The local video review is advisory `PASS` (index 6.17, no hard flags, one soft `lighting_unnatural` note) and the operator remains the final decision maker.
2. If approved, continue with **batch 4**: `B0HJ9ZNRKT`, `B0HJB69GJL`, `B0DZ75TN5F`, using skills 04 and 05 in that order.
3. A true 3D product model still requires operator-supplied turntable photos or written manufacturer permission. Do not invent geometry from the Amazon description.
4. Decide whether to delete duplicate `assets/products/cono.jpg` now that `assets/products/B015TKUPIC.jpg` exists. It has not been removed.
5. `scripts/build_concept_media.py` remains untracked and was not touched. Do not delete or commit it without asking.
6. `social-publish` has not been used. Ask before any upload, scheduling or posting.
7. **Operator chose the official Amazon API** for the remaining product images. PA-API 5 is deprecated, so `scripts/fetch_paapi_images.py` now uses **Creators API** with OAuth credentials (`client_id`, `client_secret`, `version`) and `POST /catalog/v1/getItems`. Credentials are not configured yet. Guide: `docs/creators-api-image-intake.md`. Run `--dry-run` first, then `--limit 3` as a pilot, then the full fetch. Historical rights value `pa_api` is still accepted; new records use `creators_api`.

## Do not repeat

- Do not use Amazon listing images, NOCO official-site images, or generic stock photos without a recorded license.
- Do not run more sentiment regenerations on `clip-3.mp4`: the two-attempt budget was already used. Re-run the review only if the operator explicitly asks for a new creative.
- Do not claim pixel-level inspection of the 30-example research sources.

## Resume commands

```sh
python scripts/validate_contracts.py
python tests/run_cold_tests.py
python scripts/review_runway_stills.py
python scripts/review_creative_sentiment.py --slug noco-boost-gb40 --clip clip-3.mp4 --output data/runway_sentiment_review.json
```

To regenerate the creatives with the current contract:

```sh
python scripts/probe_photo_bbox.py --source assets/products/B015TKUPIC.jpg
python scripts/build_runway_media.py \
  --asin B015TKUPIC --slug noco-boost-gb40 \
  --product-bbox 53,189,442,350 \
  --combo-bbox 53,189,957,945 \
  --accessory-caption "Unit, clamps, cable and pouch"
```

## Key paths

- `docs/media/noco-boost-gb40/image-1.png` — centered hero.
- `docs/media/noco-boost-gb40/image-2.png` — product with all accessories, contain fit.
- `docs/media/noco-boost-gb40/clip-3.mp4` — 2.5D runway clip.
- `docs/media/noco-boost-gb40/contact-sheet-review.jpg` — review sheet.
- `data/runway_media_briefs.json` — bboxes, hashes, rights and compliance record.
- `data/runway_still_review.json` — still-image advisory verdict.
- `data/runway_sentiment_review.json` — video advisory verdict.
- `docs/research/runway-rights-decision.md` — rights decision and correction log.
- `skills/05_SKILL_RUNWAY_PRODUCT_DIRECTOR.md` — reusable contract.
