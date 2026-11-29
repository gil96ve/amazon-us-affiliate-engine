# Amazon Influencer Store content policy

Official sources:

- Storefront: <https://www.amazon.com/-/es/b?node=53641474011>
- Shoppable videos: <https://www.amazon.com/-/es/b?node=53633762011>
- Creator Ads: <https://www.amazon.com/-/es/b?node=53636072011>
- AI content: <https://www.amazon.com/-/es/b?node=206296140011>
- Do's and Don'ts: <https://www.amazon.com/-/es/b?node=53643932011>
- Policy guide: <https://www.amazon.com/-/es/b?node=204242707011>
- FAQ: <https://www.amazon.com/-/es/b?node=51812349011>
- Full audit: `docs/creator-university-audit.md`

This document is an operating rule set for local artifacts. It never uploads, schedules or publishes content.

## Allowed content types

| Type | Official requirement | Engine support |
|---|---|---|
| Shoppable Photos | Real own/licensed/API photo, tagged to an Amazon product; minimum width 105 px; `.jpg`, `.jpeg`, `.png` or `.bmp`; under 5 MB and greater than 72 dpi. | `docs/media/<slug>/image-*.png` can be exported only after the photo is real and rights are declared. |
| Idea Lists | Recommendations grouped by theme, with optional creator descriptions up to 140 characters each. | Planned. Must reference verified ASINs only. |
| Collages | Grouped storefront media, each item tied to Amazon products. | Not created yet. |
| Media Lists | Books, movies, series, podcasts and music. | Not applicable to the current physical-product catalog. |
| Shoppable Videos | Active US Storefront; MP4/MOV under 5 GB; at least 30 seconds recommended; up to 10 tagged products; only products that actually appear. | Existing `clip-*.mp4` files are six-second, 1280×720 drafts and remain blocked. |
| Creator Ads | Optional for eligible Influencer Program members; photo 9:16 or 1:1 at 1080 px, or vertical video 1080×1920, 10–30 seconds with clear voice above half the runtime. | Not produced yet. |

## Storefront conditions

1. An active Amazon Influencer Store in the United States is required for videos. Associates may qualify for a Storefront with three sales in the last 180 days; the feature set is the same, and there is one Storefront per country.
2. Every piece of Store content must be associated with at least one Amazon product. Our generator reads the ASIN from the product page CTA. `under-desk-cable-tray.html` uses an Amazon search URL, not a product detail URL, so it is excluded with `NO_AMAZON_PRODUCT_ASIN`.
3. External links are limited to the creator's own social channels when allowed by Amazon; no links to competing sellers and no generic external storefronts.
4. Content must be original. The same item may not be uploaded twice.
5. Sharing through Amazon's own Share button adds affiliate tracking. Our links always carry `tag=vettedgearlab-20`.
6. Titles, captions and auto-tags from Amazon AI must be reviewed and edited by the creator. A checkbox for AI-generated people must be used where Amazon requires it.

## Photos

- Use only operator-owned, licensed or official-API images. Rights values accepted locally: `operator_owned`, `licensed`, `creators_api`, legacy `pa_api`.
- Never scrape or reuse product-detail-page imagery, listing media, other creators' media, or screenshots of Amazon screens.
- Nine current media sets are concept drafts. They are not final product photography and must not be exported as Shoppable Photos.
- The NOCO set is composed locally from an operator-supplied photo with EXIF/XMP/ICC removed before composition.
- Amazon auto-tagging may identify products, but every tag must be checked manually before a photo is considered ready.

## Videos

- Keep every current clip in `draft` status until the US Storefront is confirmed and the clips are rebuilt to at least 30 seconds with voice-over and no music.
- Tag only products visibly present in the video, with a maximum of ten tagged products.
- Do not ask viewers to follow, comment or perform actions unsupported by Amazon's player.
- Reuse on our own social channels is allowed when the same file still meets these rules; Amazon may show videos with music muted.
- Never add static prices, countdown price claims or stale promotions.

## Creator Ads

- Photo: 9:16 or 1:1 at 1080 px, well lit, focused, product clearly dominant, minimal clutter.
- Video: vertical 1080×1920, 10–30 seconds, clear spoken explanation occupying more than half the runtime, without music.
- Prohibited: explicit prices or discount percentages, competitor brands, `dupe`, `inspired by [Brand]`, `lookalike`, `look for less`, `better than [Brand]`, trademark-copycat products, screenshots of Amazon or other apps, player controls, wrong product links, excessive overlay text, extreme close-ups, alcohol, tobacco, violence or inappropriate content.
- Calls to action such as `link in bio` are not accepted.
- Exceptions are not available on request; participation is invitation-based.
- By joining the Influencer Program, the creator grants Amazon rights to use Storefront content in advertising, with opt-out and Storefront-selection controls. Anything uploaded is therefore a deliberate decision.

## AI and Amazon data

1. Any content created or assisted by software AI must be labeled both **sponsored** and **AI-generated**. When AI only audits local pixels and does not create the image, the conservative local wording is `Sponsored content. AI-assisted visuals.` The NOCO operator-photo composition uses `Sponsored content. Visuals composed locally from an operator-supplied photo.`
2. The exact Associate disclosure is never modified: `As an Amazon Associate I earn from qualifying purchases.`
3. Amazon data must never be sent to an LLM or AI service, local or remote. Our Ollama review reads locally generated pixels only; prompts contain no titles, features, prices, ratings or other product data from Amazon.
4. Amazon data may not be used to train models, for price tracking or price alerts, in third-party shopping engines, or for direct paid search traffic to Amazon with affiliate links.
5. Credentials for PAAPI or Creators API are never shared, logged or committed. They live outside the repository in `%USERPROFILE%\.amazon_creators_api_credentials.json`.

## Links, traffic and conduct

- Use tracking on every affiliate link and place the disclosure visibly next to the link.
- No unsolicited email, SMS, phone or printed affiliate links; no forum, auction or coupon-site posting; no incentives, rebates or donations for purchases.
- No bidding on `Amazon`, `Kindle`, Amazon brands, variants or misspellings, and no paid traffic sent directly to Amazon.
- Do not frame Amazon or imitate its look in a confusing way; do not use Amazon trademarks in a domain, handle, alias or group name.
- Do not collect or store customer order numbers, names, addresses or other Amazon customer data.

## Machine-readable manifest

`data/influencer_store_manifest.json` is generated by:

```sh
python scripts/build_influencer_store_manifest.py
python scripts/add_store_disclosures.py
python scripts/validate_contracts.py
```

Each entry carries:

- `content_type`: `shoppable_photo`, `video` or `list`;
- `product_asins`: at least one verified ASIN;
- `width` and `ext` for images;
- `ai_generated`;
- `disclosures`: array containing the mandatory strings;
- `rights_status`;
- `status`: `draft`, `blocked` or `planned`;
- `blockers`: non-empty when `status` is `blocked`.

The validator rejects entries without an ASIN, unsupported image formats, images narrower than 105 px, or missing sponsored/AI disclosures. It also rejects video durations below 30 seconds, more than ten tagged products and missing voice-over metadata.

## Current status

- Ten product pages have real ASINs and media folders.
- Nine of those media sets are AI-generated concept drafts, not final ads.
- One set (`noco-boost-gb40`) is derived from an operator-supplied photo.
- One page (`under-desk-cable-tray`) is excluded: no product ASIN.
- Videos are blocked until an active US Influencer Store exists and the drafts are rebuilt to the current video standard.
- Lists and Creator Ads are planned.
- Nothing has been uploaded to Amazon or any social platform.
