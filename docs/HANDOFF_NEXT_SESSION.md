# Handoff — Next session

**Status timestamp:** 2026-11-30T11:00:04Z
**Enfoque actual (cambio del operador):** no hay muestra física para fotografiar. Se investigan los 20 ASIN buscando fotos con derechos verificables (CC0/CC BY con URL HTTPS, autor y modelo exacto) o términos oficiales de prensa que permitan uso comercial. Las fotos del fabricante siguen sin ser usables sin permiso escrito. Nada se promueve ni publica.
**Tras reinicio de Orca (2026-11-30):** verificados `git status`, commit `51aa55a` y los tres gates (`RESEARCH PASS`, contratos `0/0`, cold tests `10/10`). Los reportes `group-a.json` y `group-d.json` sobrevivieron; `group-b.json` y `group-c.json` no se escribieron antes del corte, pero sí quedaron sus reportes parciales y archivos staged. Se reanudaron solo los trabajadores B y C para completar esos dos JSON sin repetir A/D.
**Power-cut recovery:** after any interruption, run `git status --short` and `git log -1 --oneline` before doing anything else. Expected tree: clean except untracked `scripts/build_concept_media.py` and the generated `docs/research/catalog-photo-rights-deep-dive.md` until it is committed. Gitignored research files under `data/manufacturer_media/`, `data/image_candidates/` and `data/deep_photo_research/` survive locally; do not assume a commit landed just because it was attempted. Re-run the three gates before continuing.
**Branch:** `docs/creator-university-compliance` (PR #23 open, not merged). `main` was at `2d4eedf` before this work.
**Language:** chat `es-ES`; published artifacts `en-US`.
**Current phase:** research-first Fase 0 implemented; generation remains frozen until an evidence pack exists.

## Done in this session

- PR #17 merged: skill 05, runway renderer, rights assessment, local reviews.
- PR #18 merged: refreshed review contact sheet.
- Operator correction applied: `image-2.png` now uses `fit_contain` on the union crop `53,189,957,945` with 3% padding, so no accessory edge is discarded. Caption is `Unit, clamps, cable and pouch`.
- New still review: `data/runway_still_review.json`, confidence 10/10, lists clamps, cable, pouch and user guide, describes "all included accessories".
- `python scripts/validate_contracts.py` → `ok: true`, 0 errors, 0 warnings.
- `python tests/run_cold_tests.py` → 10/10.
- Engine version bumped to `1.2.1`.
- PR #22 merged: Amazon Influencer Store compliance policy, disclosures, manifest builder and validator checks.
- Full Creator University audit read from the official hub and 33 linked nodes: `docs/creator-university-audit.md`. Policy, validator and director skill hardened with video/AI/data rules.
- Fase 0 research-first: `docs/research-first-strategy.md`, `scripts/validate_research_evidence.py` and `data/evidence_packs/` added. `python scripts/validate_research_evidence.py --all` returns `BLOCKED: NO_EVIDENCE_PACKS` by design.
- Amazon Associates Program Policies (updated April 14, 2026) and FTC Endorsement Guides reviewed. Corrections applied: API images may not be stored, Agent user-agent required, no Amazon data to models, exact disclosure inside every CTA section, solicited opt-in email/SMS allowed.
- `scripts/fetch_paapi_images.py` is now data-only (title verification, 24 h expiry, no image download). `docs/creators-api-data-intake.md` replaces the deprecated image guide.
- Skill 00 bumped to v1.2.0 with a mandatory research preflight before skills 01–05. All 11 product pages now place the exact Associate disclosure before the affiliate link; validator enforces it.
- Operator confirmed fewer than 10 qualifying sales in the last 30 days, so Creators API is not available. The gate now supports `manufacturer_docs` evidence with byte-verified local snapshots (`scripts/capture_evidence_snapshot.py`).
- First real evidence pack built: `data/evidence_packs/B015TKUPIC.json`. Eight claims traced to `https://no.co/gb40` and `/specs`, captured with hashes in `data/evidence_snapshots/`.
- Operator explicitly approved the pack and the single-page regeneration. `account_status.operator_approval` is now `approved`, all eight claims carry `approved_by: operator`, and `scripts/validate_research_evidence.py --all` returns `PASS`.
- `docs/p/noco-boost-gb40.html` and its `data/products.json` record were regenerated with manufacturer-verified claims. No prices, exact strings preserved, disclosure before the affiliate link. `validate_contracts.py` and cold tests are clean.
- The gate now recomputes the SHA-256 of every claim snapshot and validates `asin_identity` separately (third-party mapping only, never a claim source). Both packs were migrated to the stricter schema.
- Research for `B0HJ9ZNRKT` is complete and operator-approved: `data/evidence_packs/B0HJ9ZNRKT.json` has 10 claims from official Apple specs, byte-verified snapshots, ASIN→model mapping `MJKR4LW/A`, and no prices. The gate is `PASS` for both ASINs. No page, media or product record was created for this ASIN.
- Operator requested automated image discovery. `scripts/find_licensed_product_images.py` searches Openverse **and Wikimedia Commons direct**, accepts only `cc0`/`by` licences with verifiable URL, supports alternate queries, retries transient limits, requires exact model match, compares by deterministic dHash and is fail-closed. Operator explicitly authorised Amazon photos **as an in-memory reference only**: the URL is read from a local third-party identity snapshot, the image is fetched in memory, hashed and discarded. It is never stored, published or sent to any model; no ML is used. Details: `docs/licensed-image-discovery.md`.
- Batch scaled to all 20 catalog ASINs via `scripts/batch_find_product_images.py` and `data/image_search_rules.json`, now against both providers. Eighteen missing identity snapshots were captured from `camelcamelcamel.com/product/<ASIN>` as text only. Result: 20 processed, 0 fatal errors, 0 promotions, **4 `REVIEW_REQUIRED`** (3 for NOCO GB40, 1 for eero Pro 7 CC0) and 16 `BLOCKED`. Reports and summary are gitignored under `data/image_candidates/`.
- Product n.º 2 (`B0DWRYJWKG`, WOLFBOX MegaVolt 24Air) received a deep research pass: official product page/JSON, help-center manual index, four manufacturer guides, 11 product images and one 5.8 s video. Official media is staged under gitignored `data/manufacturer_media/B0DWRYJWKG/` with hashes and EXIF-stripped previews. No page, evidence pack, claim approval or promotion. A 10L diesel vs 6L diesel spec conflict was found and blocked. Dossier: `docs/research/wolfbox-megavolt24air-deep-dive.md`.
- Answered the attribution question with captured WOLFBOX Terms of Service: images are WOLFBOX copyright and may be used only with **express written permission**; a disclaimer or source credit does not grant a licence. Snapshots: `wolfbox-terms-of-service.html`, `wolfbox-affiliate-program.html`, `wolfbox-content-creator-program.html` with hashes in the dossier. The affiliate disclosure string remains separate from copyright permission.
- Prepared a ready-to-send permission-request email in English at `docs/research/wolfbox-image-permission-request.md`. It is `DRAFT_FOR_OPERATOR` and was NOT sent. It lists the exact 11 image URLs, the video sources, the proposed credit line, and the evidence fields required if a reply arrives.
- Explained the operator-owned-photo path in detail at `docs/research/operator-photo-path.md`: why it is $0 and lower risk, what it does not solve, exact photo brief for `B0DWRYJWKG`, rights declaration, local pipeline commands, metadata stripping and the blockers that remain.
- Operator changed approach: no physical sample exists, so the goal is now to find already-usable photos for all 20 catalog ASIN. Four parallel research workers are investigating groups A–D and writing gitignored reports under `data/deep_photo_research/`. `scripts/summarize_deep_photo_research.py` combines them into `docs/research/catalog-photo-rights-deep-dive.md` plus `data/deep_photo_research/combined.json`.
- After the 2026-11-30 restart: A and D were already complete; B and C had only partial per-ASIN reports. B/C workers were resumed without repeating A/D. The consolidator was upgraded to emit an English actionable shortlist (no raw Spanish worker notes in the committed report), while the gitignored JSON keeps the full evidence.
- Group B completed and validated at `data/deep_photo_research/group-b.json`: eero Pro 7 and RockJam `REVIEW_REQUIRED`; JBL PartyBox Mic and California Air Tools 8010A `MANUFACTURER_PERMISSION_NEEDED`; Ring Floodlight Wired Plus 2nd Gen `PRESS_KIT_NEEDS_HUMAN_REVIEW`. Consolidated partial total: 15/20 ASIN, 0 rights-cleared.
- Local Wi-Fi optimisation (machine only, no repo artifacts): flushed DNS, reconnected to `TECNO SPARK Go 2023`, restored `connectionmode=auto`. RX improved 39→65 Mbps, TX 11→65 Mbps, signal 70%→78%. Adapter is a single-band 2.4 GHz Tenda W311MI v6, so 5 GHz cannot be enabled by software; power-management changes require admin and were not made.
- Group C completed and validated at `data/deep_photo_research/group-c.json`. Final consolidated report: 20/20 ASIN, **0 rights-cleared**; 7 `REVIEW_REQUIRED`, 9 `MANUFACTURER_PERMISSION_NEEDED`, 3 `PRESS_KIT_NEEDS_HUMAN_REVIEW`, 1 `BLOCKED`. `docs/research/catalog-photo-rights-deep-dive.md` is the committed English shortlist; `data/deep_photo_research/combined.json` remains gitignored evidence.
- Retried the two exact-model CC0 iPad candidates with the exact required `User-Agent`: `File:IPad 11 (A16).png` downloaded but dHash 30 > 12; the Apple-hosted candidate returned 404. Both remain `REVIEW_REQUIRED`; nothing was promoted.

## Pending operator decisions

1. **Approve or reject** the corrected `image-2.png` and the runway clip. The local video review is advisory `PASS` (index 6.17, no hard flags, one soft `lighting_unnatural` note) and the operator remains the final decision maker.
2. Final photo shortlist: **no ASIN is rights-cleared yet**. Review candidates are `B015TKUPIC` (NOCO CC BY, dHash 31), `B0C6RBS846` (eero CC0, dHash 32), `B085DV34VC`, `B083ZCWWWK`, `B0HJB69GJL`, `B0DZ75TN5F` and `B0D95VWQB7`. The iPad candidates need a successful download/dHash check; AirPods 5 has no accepted CC0/CC BY exact-model file. Do not create pages from the other verdicts without written manufacturer permission or verified press terms.
2a. **Review staged candidates before any promotion.** NOCO GB40 has three (two copies of the Tony Webster CC BY 2.0 product photo and one accessory photo whose description mentions the GB40); eero Pro 7 has one CC0 photo, `data/image_candidates/B0C6RBS846/201871672.jpg`. All are listed with licence, attribution, SHA-256 and staged path in their `report.json`. dHash distance 31–38 means the angle differs from the Amazon in-memory reference. Promotion requires explicit per-file approval, EXIF cleanup and a `media_rights` entry. The other 16 ASINs have no licensed match.
2b. **WOLFBOX deep-dive review:** decide the 10L vs 6L diesel spec conflict before any claim; review `data/manufacturer_media/B0DWRYJWKG/` previews #12, #6, #5, #9 and #10 plus the staged video. These are manufacturer-copyright files: WOLFBOX Terms require express written permission, so a credit sheet or disclaimer is not enough. The lowest-risk alternative is the operator's own photo; see `docs/research/operator-photo-path.md` for the exact brief and pipeline. No `assets/products/B0DWRYJWKG.jpg` or media brief record exists yet. A draft permission email is ready at `docs/research/wolfbox-image-permission-request.md`; the operator must send it from their own account. PDFs require help-center sign-in and are `BLOCKED_PENDING_ACCESS`. Second-hand Popular Science/Car and Driver references need original sources before use.
3. A true 3D product model still requires operator-supplied turntable photos or written manufacturer permission. Do not invent geometry from the Amazon description.
4. Decide whether to delete duplicate `assets/products/cono.jpg` now that `assets/products/B015TKUPIC.jpg` exists. It has not been removed.
5. `scripts/build_concept_media.py` remains untracked and was not touched. Do not delete or commit it without asking.
6. `social-publish` has not been used. Ask before any upload, scheduling or posting.
7. **Operator chose the official Amazon API**, but the operator does not have it yet. Official prerequisites verified 2026-11-29: accepted US Associates account, **at least 10 qualifying sales in the last 30 days**, primary account owner, final acceptance via the Contact Us form (3–4 days). Only then: Tools → Creators API → Create Application → Add New Credential → copy Credential ID, Secret, Version. The tag must match the assigned Associate tag (`vettedgearlab-20` is currently hardcoded). `--dry-run` returns `BLOCKED: MISSING_CREATORS_API_CREDENTIALS`. Guide: `docs/creators-api-data-intake.md`. The connector is **data-only**: no API image may be stored. If eligibility is not met, the research gate needs a documented operator/manufacturer evidence path before any artifact is created.
8. **Amazon Influencer Store policy adopted** from <https://www.amazon.com/-/es/b?node=53641474011>. Every Store item needs an Amazon product ASIN, only social channels may be linked externally, and AI-created content must say `Sponsored content. AI-generated visuals.` Product pages now carry that line. `data/influencer_store_manifest.json` is generated by `scripts/build_influencer_store_manifest.py`; `under-desk-cable-tray` is blocked (`NO_AMAZON_PRODUCT_ASIN`), videos are blocked until an active US Influencer Store exists, and nothing has been uploaded.
9. **Creator University constraints now enforced locally:** Store videos must be ≥30 s with voice and ≤10 tagged products; Creator Ads are 10–30 s vertical 1080×1920 with no prices, dupes or competitor brands; no Amazon data may be sent to any LLM/AI. Current `clip-*.mp4` files are 6 s, 1280×720 drafts and must not be uploaded.
10. **NOCO pilot approved and completed for one page.** Any further NOCO change needs its own evidence review. Batch 4 stays frozen until each ASIN has a valid, approved pack.
11. **Influencer Program status still unconfirmed.** Videos remain blocked with `INFLUENCER_STORE_NOT_CONFIRMED`, `US_ONLY`, `VIDEO_STANDARD_NOT_MET`.

## Do not repeat

- Do not use Amazon listing images, NOCO official-site images, or generic stock photos without a recorded license.
- Do not run more sentiment regenerations on `clip-3.mp4`: the two-attempt budget was already used. Re-run the review only if the operator explicitly asks for a new creative.
- Do not claim pixel-level inspection of the 30-example research sources.

## Resume commands

```sh
python scripts/validate_research_evidence.py --all
python scripts/validate_contracts.py
python tests/run_cold_tests.py
python scripts/review_runway_stills.py
python scripts/review_creative_sentiment.py --slug noco-boost-gb40 --clip clip-3.mp4 --output data/runway_sentiment_review.json
python scripts/build_influencer_store_manifest.py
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
- `docs/creator-university-audit.md` — full official audit, allowed/conditional/forbidden matrix.
- `docs/amazon-influencer-store-content-policy.md` — operational Store/Ads/AI rules.
- `data/influencer_store_manifest.json` — local preparation manifest, never an upload queue.
- `docs/research-first-strategy.md` — source hierarchy, evidence pack schema and freshness limits.
- `scripts/validate_research_evidence.py` — fail-closed preflight before skills 01–05.
- `data/evidence_packs/` — one verified pack per ASIN; empty on purpose so no artifact can be created yet.
- `docs/creators-api-data-intake.md` — data-only Creators API credentials guide.
- `data/evidence_snapshots/` — byte-exact official sources with SHA-256; the gate recomputes the hash.
- `data/evidence_packs/B015TKUPIC.json` — first verified and operator-approved pack.
- `data/evidence_packs/B0HJ9ZNRKT.json` — Apple Watch SE 3 GPS 40mm pack, verified and pending operator approval.
