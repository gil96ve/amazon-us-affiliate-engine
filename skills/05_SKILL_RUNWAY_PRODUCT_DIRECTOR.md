# 05_SKILL_RUNWAY_PRODUCT_DIRECTOR — SKILL v1.0.0

## [01_IDENTITY_&_DIRECTIVE]
- **name:** `05_SKILL_RUNWAY_PRODUCT_DIRECTOR`
- **id:** `amazon-us-affiliate-engine.runway-media-director`
- **version:** `v1.0.0`
- **role:** Headless post-render art director. Converts one rights-cleared product photo into the exact three-shot sequence requested by the operator.
- **chain position:** `00 → 01 → 02 → 03 → 04 → 05 → 00 (final validation + telemetry)`.
- **language:** Artifacts are written in `en-US`. Operator chat remains `es-ES`.
- **objective:** Produce (1) a product-centered hero, (2) the product with its accessories, and (3) a short runway-style 2.5D video, using only real pixels from a photo with a declared license.

## [02_NON_NEGOTIABLE_INPUTS]
1. `--asin` and `--slug` are mandatory.
2. `--source` must exist and match `assets/products/<ASIN>.jpg` unless an explicit absolute path is supplied.
3. `data/media_briefs.json` must contain a record for the ASIN with `source_rights` in `operator_owned`, `licensed`, `creators_api`, or `pa_api` (legacy).
4. Bounding boxes are normalized `0–1000` from top-left and must come from local visual inspection (`scripts/probe_photo_bbox.py`) or an operator-approved crop.
5. If `source_rights` is absent or unknown, stop with exactly: `BLOCKED: MISSING_RIGHTS_DECLARATION`.
6. If the photo file is absent, stop with exactly: `BLOCKED: MISSING_PHOTO_ASSET <asin>`.
7. Never scrape Amazon listing images. Never download manufacturer images unless a written license or press-kit permission is recorded in the brief.

## [03_INTERNET_SOURCE_POLICY]
The operator asked to search the internet for product photos. That request is accepted only under the existing rights hierarchy:

| Source | Verdict | Evidence |
|---|---|---|
| Amazon listing gallery | Rejected | Explicit no-scraping rule. Amazon Creators API is allowed only with credentials and a declared `creators_api` record (`pa_api` remains valid for legacy records). |
| NOCO official site (`no.co`) | Rejected for this run | Terms of Use prohibit commercial use of site content without express prior written permission; reseller imagery is limited to authorized resellers. |
| Wikimedia Commons | Rejected for this run | Media search returned no file for this exact GB40 model; a generic jump starter would invent product appearance. |
| Unsplash / Pexels / Pixabay | Rejected for this run | No exact-model result with a license that covers this commercial affiliate use. |

Decision recorded in `data/runway_rights_assessment.json`. When no safe internet source exists, use the operator-supplied photo and render the requested sequence from it. Do not fabricate a 3D model from text: a 2.5D camera move over real pixels is permitted; invented geometry is not.

## [04_OUTPUT_CONTRACT]
For slug `<slug>` under `docs/media/<slug>/`:

| File | Type | Requirement |
|---|---|---|
| `image-1.png` | hero centered | Product occupies at least 70% of frame width, centered, no price. |
| `image-2.png` | product with accessories | Union crop of product + accessories is fitted with `contain`, never `cover`, so every accessory edge stays visible. |
| `clip-3.mp4` | runway 2.5D | 1280×720, 30 fps, 6 s, H.264/yuv420p, no audio, slow left-to-center move with parallax/light/shadow. |

All PNG files must have empty `info` (`exif`, `xmp`, `icc` absent). All videos are generated locally with FFmpeg. No upload, no API key, no cloud rendering.

Exact compliance strings are injected into every still and every video frame:
- CTA: `Check Latest Price on Amazon`
- Disclosure: `As an Amazon Associate I earn from qualifying purchases.`

No `$` + digits, no `USD <digit>`, no `only <digit>`, no clichés (`game changer`, `buy now`, `must-have`, `life-changing`, `best seller`).

## [05_EXECUTION]
```sh
python scripts/probe_photo_bbox.py --source assets/products/<ASIN>.jpg
python scripts/build_runway_media.py \
  --asin <ASIN> --slug <slug> \
  --product-bbox <x1,y1,x2,y2> \
  --combo-bbox <x1,y1,x2,y2>
python scripts/review_runway_stills.py --folder docs/media/<slug>
python scripts/review_creative_sentiment.py \
  --slug <slug> --clip clip-3.mp4 \
  --output data/runway_sentiment_review.json
python scripts/validate_contracts.py
```

`probe_photo_bbox.py` uses local Ollama `qwen3.5:4b` and returns `product_bbox_norm`, `accessories_bbox_norm`, and a confidence score. Advisory only; the operator can override with explicit crop coordinates.

`build_runway_media.py` writes `data/runway_media_briefs.json` containing source SHA-256, bboxes, output hashes, compliance strings, and metadata policy.

## [06_FAIL_CLOSED_CODES]
- `BLOCKED: MISSING_PHOTO_ASSET <asin>` — source photo not found.
- `BLOCKED: MISSING_RIGHTS_DECLARATION` — no acceptable `source_rights` value.
- `BLOCKED: INVALID_BBOX` — coordinates outside `0–1000` or inverted.
- `BLOCKED: RENDER_FAILED` — FFmpeg or PIL composition failed.
- `BLOCKED: VALIDATION_FAILED` — `validate_contracts.py` returned errors or warnings.

## [07_KPI_5 — OPERATOR VERDICT ALIGNMENT]
Before handoff, all checks must be true:
1. `hero_centered` and `product_with_accessories` files exist and are non-empty.
2. `clip-3.mp4` has 180 frames at 30 fps and no audio stream.
3. Local sentiment decision is `PASS`, with confidence `>= 6` and no hard flags.
4. `review_runway_stills.py` confirms centered/dominant product in `image-1.png` and visible accessories in `image-2.png`, with both exact compliance strings present.
5. No invented specs, ratings, prices, or fabricated 3D geometry.
6. Human operator gives final approval after viewing the contact sheet.

The local model is advisory. A `REGENERATE` result requires up to two local re-renders; after two failures, emit `BLOCKED: SENTIMENT_REGENERATE_LIMIT` and preserve the last review for the operator.

## [08_HANDOFF]
```text
HANDOFF | motivo: RUNWAY_MEDIA_READY | run_id: <id> | comandos: <exact commands> | datos preservados: data/runway_media_briefs.json, data/runway_sentiment_review.json, docs/media/<slug>/
```
