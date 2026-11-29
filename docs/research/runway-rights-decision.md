# Runway sequence: internet-photo rights decision

**Date:** 2026-11-28
**Product:** NOCO Boost Plus GB40 (ASIN `B015TKUPIC`)
**Operator request:** product centered in the first photo, product with accessories in the second, then a runway-style video with a possible 3D treatment. The operator also asked to search the internet for product photos and use them.

## Decision

No internet image was used. The three requested pieces were rendered locally from the operator-supplied photo already declared as `operator_owned` in `data/media_briefs.json`.

## Sources checked

1. **Amazon listing gallery** — rejected. The project has a standing no-scraping rule. Amazon Creators API imagery would be acceptable only with credentials and a `creators_api` rights record; neither exists in this workspace.
2. **NOCO official site** — rejected. The Terms of Use at `https://no.co/terms-of-use` prohibit commercial reproduction or derivative use of site material without express advance written permission, and limit reseller imagery to authorized resellers. No permission letter or reseller declaration is on file.
3. **Wikimedia Commons** — rejected. The media search for `NOCO Boost GB40` returned no file for this exact model. Substituting a generic jump starter would assert an appearance that is not verified.
4. **Stock libraries** — rejected. No exact-model photo with a license covering this commercial affiliate use was identified.

## What was produced instead

- `image-1.png`: product bounding box from the local vision probe, padded and centered at 74% frame width.
- `image-2.png`: union crop of product plus accessories from the same photo.
- `clip-3.mp4`: 1280×720, 30 fps, 6 s H.264 clip. The cutout moves left-to-center with scale, slight rotation, parallax shadow and a light shift. This is a 2.5D camera treatment over real pixels, not a fabricated 3D model.

## Why not a generated 3D product

Building a 3D model from the Amazon text description would invent geometry and surface detail. That violates the no-invented-appearance rule. If the operator supplies a turntable set of real photos (or written manufacturer permission), a true 3D/photogrammetry pass can be added without changing the contract.

## What would unblock internet photos

- Written NOCO permission naming this commercial affiliate use; or
- An authorized-reseller declaration; or
- Amazon Creators API credentials plus an accepted `creators_api` rights declaration; or
- Additional operator-supplied photos with a complete rights declaration.

Machine-readable record: `data/runway_rights_assessment.json`.

## Sentiment gate outcome

The local Ollama `qwen3.5:4b` advisory gate was run three times on `clip-3.mp4`:

| Attempt | Setup | Result | Note |
|---|---|---|---|
| Initial | dark studio, original light shift | REGENERATE, index 6.17 | Trust 6/10; soft `lighting_unnatural`. |
| Regeneration 1 | brighter dark studio + soft spotlight | REGENERATE, index 6.17 | Same trust shortfall. |
| Regeneration 2 | bright studio, dark text | REGENERATE, index 5.17 | Soft `repetitive_motion`; cheap-looking 5. Rejected. |

The best variant (regeneration 1) was restored and reviewed again. Final canonical record in `data/runway_sentiment_review.json`: **PASS**, index **6.17**, prominence **8**, trust **7**, cheap-looking **3**, clutter **1**, confidence **9**, no hard flags, one soft `lighting_unnatural` note. The model remains advisory; the operator keeps final approval. Scores can vary slightly between identical local runs, so the PASS is reported with that limitation rather than presented as objective proof.

A separate still review (`data/runway_still_review.json`) confirmed, with confidence 10/10: the product is centered, dominant and clearly detailed in `image-1.png`; the product and its carrying pouch, clamps and USB cable are visible in `image-2.png`; both exact compliance strings are visible; no static price or invented claim is present.

### Operator correction: incomplete accessories in `image-2.png`

The operator reported that accessories looked cut off. Root cause: `fit_cover` scaled the union crop to 16:9 and discarded its top and bottom edges. The renderer now uses `fit_contain` on the same union crop (`53,189,957,945`) with 3% padding, so no accessory is cropped. The caption was changed to `Unit, clamps, cable and pouch`. The new still review (confidence 10/10) lists clamps, cable, pouch and user guide and describes the shot as showing the unit with all included accessories.
