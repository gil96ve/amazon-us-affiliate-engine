# Local Video Sentiment Review - Method and Results

**Date:** 2026-11-28  
**Status:** COMPLETED, advisory grade  
**Scope:** all 10 generated creative folders in `docs/media/`.

## 1. Objective

Determine whether the engine can inspect and compare its own generated video/still creatives, and obtain the information needed to decide which creative produces the better immediate feeling in a shopper.

Before this work, the answer was **no**: skills `00` to `04` write text contracts and render files, but they cannot see pixels. After this work, the answer is **yes, through a local vision model**, with a human operator retaining final approval.

## 2. Selected tool

| Item | Value |
|---|---|
| Engine | Ollama, already installed locally |
| Model | `qwen3.5:4b`, already installed, 3.3 GB, vision capable |
| Access | Local HTTP at `localhost:11434`, no API key |
| Privacy | No upload, no third-party service, no credentials |
| Cost | $0 marginal cost |
| Frame extraction | `ffmpeg`, already in the stack |
| Script | `scripts/review_creative_sentiment.py` |
| Output | `data/creative_sentiment_reviews.json` |

Google Gemini AI Studio was rejected for this workflow. Its unpaid tier may use submitted images and videos to improve Google products and may involve human reviewers. That is not acceptable for operator-supplied product photos without explicit consent.

## 3. Method

For each creative folder:

1. `ffmpeg` extracts two frames from each of `clip-1.mp4` and `clip-2.mp4` at 1 s and 5 s.
2. The four frames are resized and joined into one contact sheet, in memory and in a temporary directory.
3. The contact sheet is sent to the local Ollama model with a strict English prompt requiring JSON only.
4. The model returns visible product, prominence, five sentiment scores, four composition checks, emotion words, first impression, controlled risk flags and confidence.
5. The script normalizes and clamps every score, maps free-text flags to a controlled enum, applies thresholds and writes the aggregate JSON.

No image was sent outside the machine. No installer, remote script or cloud API was used. Temporary frames were deleted automatically.

## 4. Decision thresholds

A creative receives `PASS` only when all of these hold:

| Guardrail | Threshold |
|---|---:|
| `product_prominence_0_10` | >= 7 |
| `sentiment_0_10.trust` | >= 7 |
| `sentiment_0_10.cheap_looking` | <= 3 |
| `sentiment_0_10.cluttered` | <= 3 |
| `confidence_0_10` | >= 6 |
| Hard risk flags | none |

Hard flags: `text_outside_safe_zone`, `product_not_dominant`, `fabricated_visual`, `static_price`, `missing_product`.  
Soft flags: `lighting_unnatural`, `repetitive_motion`, `other_observer_note`.

## 5. Results

| Creative | Decision | Index | Prominence | Premium | Trust | Excitement | Cheap-looking | Cluttered | Confidence | Flags |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
| `noco-boost-gb40` | PASS | 6.67 | 8 | 6 | 7 | 4 | 2 | 3 | 9 | - |
| `rockjam-61-key-keyboard` | REGENERATE | 5.83 | 7 | 6 | 5 | 3 | 2 | 4 | 9 | `text_outside_safe_zone` |
| `anker-25000mah-power-bank` | REGENERATE | 5.67 | 7 | 4 | 6 | 2 | 3 | 2 | 9 | - |
| `ring-floodlight-cam-wired-plus` | REGENERATE | 5.50 | 6 | 4 | 7 | 3 | 2 | 5 | 8 | `text_outside_safe_zone` |
| `eero-pro-7-mesh-router` | REGENERATE | 5.33 | 6 | 4 | 5 | 2 | 3 | 2 | 9 | `lighting_unnatural` |
| `wolfbox-mv24a-jump-starter` | REGENERATE | 3.83 | 3 | 2 | 4 | 1 | 5 | 2 | 10 | `product_not_dominant` |
| `california-air-tools-8010a` | REGENERATE | 3.50 | 5 | 3 | 4 | 2 | 6 | 7 | 10 | `text_outside_safe_zone`, `product_not_dominant` |
| `dewalt-20v-max-inflator` | REGENERATE | 3.50 | 0 | 2 | 3 | 1 | 4 | 1 | 10 | `product_not_dominant` |
| `jbl-partybox-wireless-mic` | REGENERATE | 3.33 | 0 | 2 | 3 | 1 | 4 | 2 | 10 | `product_not_dominant` |
| `makita-dmp180zx-inflator` | REGENERATE | 3.17 | 3 | 2 | 4 | 1 | 5 | 6 | 10 | `product_not_dominant` |

Summary: 10 discovered, 10 reviewed, 0 failed, 1 PASS, 9 REGENERATE. Total runtime: 1148.3 s.

## 6. Interpretation

The only PASS is `noco-boost-gb40`, which is also the only creative built from an operator-supplied real photo. The model described it as clean, professional, reliable and ready. That is the intended first impression for an emergency power product.

Most REGENERATE results are explained by a known project condition, not by a new defect: the other nine folders are **typographic concept drafts**, not final ads. The model repeatedly reported `product_not_dominant` or zero visible product, which matches the standing rule that concept visuals must never be published as final creatives.

Two useful nuances:

- `rockjam-61-key-keyboard` and `ring-floodlight-cam-wired-plus` scored relatively high but were flagged for text placement. This deserves a human look before any change.
- `anker-25000mah-power-bank` failed only on `trust`, with no flags. It is a borderline case, not necessarily a visual failure.
- `eero-pro-7-mesh-router` failed on prominence and trust with only a soft lighting flag.
- The four lowest scores contain abstract or text-only visuals with little or no visible product.

**No creative was regenerated or republished during this advisory pass.** The model is a sensor, not the decision maker.

## 7. Policy added to the engine

- Run `scripts/review_creative_sentiment.py` after rendering.
- `PASS` means eligible for operator review, not automatic publication.
- `REGENERATE` means inspect first: separate hard flags from soft flags and confirm visually.
- If Ollama or frame extraction is unavailable: `BLOCKED: SENTIMENT_REVIEW_FAILED`.
- The model may never change verified specs, prices, CTA or disclosure.
- Compliance still comes from `scripts/validate_contracts.py`, not from the model.

## 8. Limitations

- A 4B local model is not a human creative director. Scores can be repetitive across similar frames.
- The model can misread small text or over-interpret layout. Flags are suggestions only.
- This is model inference from sampled frames, not pixel-level proof or eye-tracking data.
- `think: false` and low temperature were used for deterministic, cheap output.
- Human operator review remains the final authority for taste, rights and publication.

## 9. Reproduce

```bash
python scripts/review_creative_sentiment.py --output data/creative_sentiment_reviews.json
```

Single creative:

```bash
python scripts/review_creative_sentiment.py --slug noco-boost-gb40 --output data/creative_sentiment_reviews.json
```

## 10. Sources

- Local model metadata: `ollama show qwen3.5:4b`.
- Ollama model library: https://ollama.com/library/qwen3-vl and https://ollama.com/library/qwen2.5vl.
- Gemini API terms, used only to reject cloud upload: https://ai.google.dev/gemini-api/terms.
- Gemini video understanding docs: https://ai.google.dev/gemini-api/docs/video-understanding.

## 11. Conclusion

The engine now has a repeatable, private, $0 way to obtain visual sentiment information and compare its own creatives. The current library has one eligible PASS and nine items that need human triage before any regeneration. No publish action has been taken.
