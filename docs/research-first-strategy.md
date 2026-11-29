# Research-first strategy for the affiliate engine

**Date:** 2026-11-29
**Artifact language:** en-US.
**Status:** Phase 0 implementation in progress. No content was generated or published by this strategy.

## Principle

> No product, page, script, image, clip, list or ad may be created until a complete, fresh, human-reviewed evidence pack exists for that exact item.

If evidence is missing, stale or contradictory, the engine returns `BLOCKED`. It never fills the gap with an assumption.

This replaces the previous order (`research → generate → validate`) with:

`research → evidence gate → human decision → generation → compliance gate → publication request`

Image research has its own fail-closed pipeline, documented in
`docs/licensed-image-discovery.md`. It never uses an Amazon image or an ML model.

## Sources consulted for this strategy

- [Amazon Associates Program Policies](https://affiliate-program.amazon.com/help/operating/policies) — updated April 14, 2026.
- [Creator University hub](https://www.amazon.com/-/es/b?node=48482381011) and the 33 linked nodes audited in `docs/creator-university-audit.md`.
- [FTC Disclosures 101 for Social Media Influencers](https://www.ftc.gov/business-guidance/resources/disclosures-101-social-media-influencers).
- [FTC Endorsement Guides: What People Are Asking](https://www.ftc.gov/business-guidance/resources/ftcs-endorsement-guides-what-people-are-asking).

## Source-of-truth hierarchy

| Rank | Source | Role |
|---|---|---|
| 1 | Associates Program Operating Agreement and Program Policies | Contract. Wins any conflict. |
| 2 | Creators API License and Specifications | Data access, caching, agent identity and model-use limits. |
| 3 | Creator University | Operational instructions for Storefront, videos, AI and reports. |
| 4 | FTC Endorsement Guides | Law on disclosures and endorsements for US audiences. |
| 5 | Operator evidence | Photos, written permissions, account status and final approvals. |
| 6 | Repository artifacts | Derived outputs. Never a primary source. |

When two sources conflict, apply the higher rank and record the conflict with date and URLs. Example: a strict Creator University statement about email links is reconciled with the Program Policies rule that solicited, opted-in email and SMS are allowed; unsolicited messages remain prohibited.

## Corrections adopted from the April 2026 policies

| Finding | Rule adopted in this engine |
|---|---|
| Product Advertising Content images may not be stored or cached; only a link may be kept for up to 24 hours. | Creators API is used for text evidence only. No API image download, no local image from API. Final photos must be operator-owned, licensed or covered by written permission. |
| Any autonomous software is an Agent and must identify itself. | Every API request sends `User-Agent: Agent/vettedgearlab-affiliate-engine`. |
| Program Content may not develop or improve LLM, multimodal or machine-learning technology. | No Amazon title, feature, price, rating or review text is passed to Ollama or any model. Local AI reviews generated pixels only. |
| Disclosures must be hard to miss and close to the recommendation. | The exact Associate disclosure is placed inside the CTA section before the affiliate link. The footer copy is preserved for redundancy. |
| In video, a disclosure should be in the video itself; in audio and visual when the endorsement is both. | Future videos must burn in the disclosure and speak it. The description alone is not sufficient. |
| Commission session ends at order placement; cart completion may follow within 89 days and shipment within 180 days. | The audit summary was corrected in the policy document. |
| Solicited email, SMS and social DM links are allowed; unsolicited are not. | Policy now distinguishes solicited from unsolicited. No unsolicited campaign is planned. |
| Displaying API text requires the Amazon “AS IS” disclaimer; displaying price requires timestamp, disclaimer and at least hourly refresh. | The engine keeps showing no static prices and does not publish API text verbatim. |
| Amazon Marks require a corresponding Special Link and may not be altered. Third-party seller logos need written authorization. | No Amazon logos or third-party seller logos are used in generated creatives. |

## Evidence pack contract

Each pack lives at `data/evidence_packs/<ASIN>.json` and contains:

```json
{
  "schema_version": "1.0",
  "asin": "<ASIN>",
  "product_url": "https://www.amazon.com/dp/<ASIN>",
  "market": "US",
  "retrieved_at": "<UTC timestamp>",
  "api_evidence": {
    "source": "creators_api | manufacturer_docs",
    "source_url": "<official URL; required for manufacturer_docs>",
    "retrieved_at": "<UTC timestamp>",
    "expires_at": "<UTC timestamp; creators_api only>",
    "api_eligibility": "eligible | not_eligible",
    "snapshot_path": "data/evidence_snapshots/<name>.html",
    "evidence_sha256": "<sha256 of the exact snapshot bytes>",
    "ai_use": "PROHIBITED | human_reviewed_only"
  },
  "asin_identity": {
    "source_url": "<third-party ASIN tracker, identity mapping only>",
    "retrieved_at": "<UTC timestamp>",
    "snapshot_path": "data/evidence_snapshots/<name>.html",
    "evidence_sha256": "<sha256 of the exact snapshot bytes>",
    "model": "<manufacturer model number>",
    "note": "Identity mapping only. Never used as a claim source."
  },
  "claims": [
    {
      "claim": "<exact sentence to publish>",
      "source_url": "<official source>",
      "source_node": "<node id or endpoint>",
      "retrieved_at": "<UTC timestamp>",
      "snapshot_path": "data/evidence_snapshots/<name>.html",
      "snapshot_sha256": "<sha256 of that exact snapshot bytes>",
      "approved_by": "<operator or null>",
      "approved_at": "<UTC timestamp or null>"
    }
  ],
  "policy_snapshot": [
    {
      "url": "<official URL>",
      "node": "<node id>",
      "retrieved_at": "<UTC timestamp>",
      "snapshot_path": "data/evidence_snapshots/<name>.html",
      "content_sha256": "<sha256>"
    }
  ],
  "media_rights": [
    {
      "path": "<local path or null>",
      "rights": "operator_owned|licensed|written_permission",
      "permission_path": "<local path or null>",
      "metadata_stripped": true
    }
  ],
  "disclosure_plan": {
    "exact_string": "As an Amazon Associate I earn from qualifying purchases.",
    "placement": "inside CTA section before affiliate link",
    "ai_label": "none|sponsored_ai_generated|ai_assisted"
  },
  "account_status": {
    "influencer_store_us": "confirmed|not_confirmed",
    "creators_api_credentials": "configured|missing",
    "operator_approval": "pending|approved"
  }
}
```

Rules:

1. Every publishable claim needs an entry in `claims`, with `snapshot_path` and `snapshot_sha256`; the gate recomputes the hash of each one.
2. `asin_identity` maps the ASIN to a model using a third-party tracker. It is never a source for product claims, prices or availability.
3. Every image needs an entry in `media_rights`.
4. `operator_approval` must be `approved` before generation.
5. No field may be filled from memory, a third-party tracker, an LLM guess or an unverifiable source.
6. Amazon data in `api_evidence` is for human review only and expires after 24 hours.

### Fallback when the Creators API is not available

Amazon requires an accepted Associates account and at least 10 qualifying sales in the previous 30 days before granting Creators API access. If the operator does not meet that threshold, `api_evidence.source` may be `manufacturer_docs` instead of `creators_api`, provided that:

- the source is official manufacturer documentation over HTTPS, captured byte-for-byte with `scripts/capture_evidence_snapshot.py`;
- `snapshot_path` points to that local file and `evidence_sha256` matches its exact bytes — the gate recomputes the hash;
- the evidence is no older than 30 days;
- `ai_use` is `human_reviewed_only`: a human paraphrases the facts and no Amazon or manufacturer text is sent to a model;
- `api_eligibility` is explicitly `not_eligible`, with the reason recorded;
- no Amazon PDP, listing copy, price, rating or review text is used as a claim source.

This fallback does not waive media rights or operator approval. It only replaces the product-text verification source.

## Freshness limits

| Evidence | Maximum age |
|---|---|
| Associates Program Policies and Creator University pages | 7 days |
| FTC guidance | 30 days |
| Creators API product data | 24 hours |
| Rights and written permissions | 30 days, or immediately after any operator change |
| Store and account status | Reconfirmed before every upload |

A stale pack is treated as missing. The engine emits `BLOCKED: STALE_EVIDENCE` and stops.

## Gate flow

1. `scripts/validate_research_evidence.py --asin <ASIN>` runs before any skill that creates an artifact.
2. It checks pack existence, schema, freshness, claim sources, rights, disclosure plan and operator approval.
3. On success it emits `RESEARCH_GATE: PASS` with the pack hash.
4. Only then may skills 01–05 create outputs.
5. `scripts/validate_contracts.py` still runs at the end as the compliance gate.
6. Publishing always requires a separate explicit operator request.

The gate does not upload, schedule or modify product data.

## Phase status

### Phase 0 — base corrections

- Done: exact disclosure moved into every product-page CTA section before the affiliate link.
- Done: validator rejects missing, late or absent CTA-section disclosure.
- Done: Creators API connector changed to data-only; no image downloads, no local API images.
- Done: Agent user-agent added to token and catalog requests.
- Done: this strategy document records the source hierarchy and evidence contract.
- Done: skill 00 v1.2.0 makes the research gate a mandatory preflight before skills 01–05 and fail-closes when no pack exists.
- Done: `docs/amazon-influencer-store-content-policy.md` updated with the April 2026 corrections.

### Phase 1 — operator decisions

- Confirm whether the US Influencer Store is active.
- Configure Creators API credentials outside the repository.
- Decide whether to correct or remove `under-desk-cable-tray`.
- Approve or reject the final NOCO still and clip.

### Phase 2 — single-product proof

Use `B015TKUPIC`, which already has an operator-supplied photo. Build its evidence pack, pass the gate, then regenerate only that page. No new concepts.

### Phase 3 — three-ASIN pilot

`B0HJ9ZNRKT`, `B0HJB69GJL`, `B0DZ75TN5F`. Every ASIN gets its own evidence pack before anything is created.

### Phase 4 — scale

Scale only after three consecutive batches with clean evidence gates, zero validation errors, zero warnings and documented operator approvals.

### Phase 5 — Store and ads

Store uploads require an active US Storefront and rebuilt videos of at least 30 seconds with voice, no music and no more than ten visible tagged products. Creator Ads require a separate vertical cut and eligibility or invitation.

## Non-negotiables

- Never invent a specification, price, rating, availability claim or review.
- Never put `$` plus digits, `USD` plus digits or `only` plus digits in a published page.
- Never pass Amazon data to a model or use it for training.
- Never store or cache an image obtained as Product Advertising Content.
- Never scrape Amazon images or reuse listing media.
- Never use unlicensed third-party media.
- Never force-push, commit directly to `main` or auto-merge.
- Never use `social-publish` without an explicit operator request.
- Never claim PASS without running `scripts/validate_contracts.py`.

Operational rules: [Amazon Influencer Store content policy](amazon-influencer-store-content-policy.md). Full policy audit: [Creator University audit](creator-university-audit.md).
