# WOLFBOX MegaVolt 24Air — deep research dossier (ASIN `B0DWRYJWKG`)

**Status:** `RESEARCH_ONLY` — no page, no promoted asset, no publication.
**Collected:** `2026-11-29T13:17:05Z`
**Scope:** product n.º 2 of `data/catalog.json`, its Amazon-facing identity, the official WOLFBOX product page, manufacturer help center, manufacturer editorial guides, and all official product-page media.

## 1. Identity and boundary

| Field | Value | Source |
| --- | --- | --- |
| ASIN | `B0DWRYJWKG` | `data/catalog.json` |
| Catalog title | `WOLFBOX MV24A 4000A Jump Starter with 160PSI Air Compressor, 12V Car Battery Booster, 88.8Wh Portable Jump Box (10L Gas/6L Diesel) with 65W Fast Charging, Tire Inflator, Jumper Cables, LED Light` | `data/catalog.json` |
| Third-party model string | `megavolt 24 air` | `data/evidence_snapshots/asin-B0DWRYJWKG-identity.html` (keywords only) |
| EAN in third-party snapshot | `697426578123` | same snapshot, identity only, not a claim |
| Official product title | `Jump Starter with Air Compressor 4-in-1 | Wolfbox MegaVolt 24Air` | official product JSON |
| Official SKU | `jumpstarter-MegaVolt-24Air` | official product JSON |
| Affiliate link (not used in this dossier) | `https://www.amazon.com/dp/B0DWRYJWKG?tag=vettedgearlab-20` | `data/catalog.json` |

`asin_identity` is a mapping only. Amazon text was used solely to read the product URL in memory for deterministic dHash comparison. No Amazon bytes were stored, published, or sent to a model.

## 2. Official sources captured

| Source | URL | Local snapshot | SHA-256 |
| --- | --- | --- | --- |
| Official product page | `https://wolfbox.com/products/jump-starter-with-air-compressor-4-in-1-wolfbox-megavolt-24air` | `data/evidence_snapshots/wolfbox-megavolt24air-product-page-text.json` | `502418229ba135e52637e6ae9015d3abfa47dc50117f7e0684df17200d075cdb` |
| Shopify product JSON (description, 11 images, 1 video, variants) | same URL + `.js` | `data/evidence_snapshots/wolfbox-megavolt24air-product.json` | `49ddb98cf89949e6401f8dd10fd14dc4b35246af77b11aecda69704f5a57c3a9` |
| Help center manual index | `https://helpcenter.wolfbox.com/articles/articles/850265782895177728` | `data/evidence_snapshots/wolfbox-megavolt24air-manual-index.json` | `ce4f62966987e12e8bbddc3f6ebdceeaeebf92f499424c114d5162d667dae635` |
| Manufacturer review roundup | `https://wolfbox.com/blogs/jump-starter-with-air-compressor/wolfbox-jump-starter-with-air-compressor-review-what-testers-say` | `data/evidence_snapshots/wolfbox-megavolt24air-reviewtesters.json` | `9c64fd666907c0861c62356aaa233d2caacef40fb0e8143d8d8b0f0b28f5166e` |
| Manufacturer Amazon-picks guide | `https://wolfbox.com/blogs/jump-starter-with-air-compressor/best-jump-starter-with-air-compressor-on-amazon-top-picks-for-2026` | `data/evidence_snapshots/wolfbox-megavolt24air-amazon-picks.json` | `b731bbb5b2061c4886ac98e697a4837ad377871e2102c548a7c2047b08cfd6a7` |
| Manufacturer tire-charge guide | `https://wolfbox.com/blogs/jump-starter-with-air-compressor/how-many-tires-can-a-jump-starter-inflate-on-one-charge` | `data/evidence_snapshots/wolfbox-megavolt24air-tire-charge.json` | `6a644b04b408e1e28cd9978c805d7c07b6a9e7e10f8656b878cf54972fc54799` |
| Manufacturer comparison guide | `https://wolfbox.com/blogs/jump-starter-with-air-compressor/wolfbox-vs-stanley-jump-starter-with-air-compressor-value-compared` | `data/evidence_snapshots/wolfbox-megavolt24air-vs-stanley.json` | `c3a20831e4ae2b383fe38258d9cf972677a4746e6197c83610797c4799d5d97a` |
| WOLFBOX Terms of Service (rights clause) | `https://wolfbox.com/policies/terms-of-service` | `data/evidence_snapshots/wolfbox-terms-of-service.html` | `1ebebdcefd9f8f7888ce7f598f96ffee8021f424bd9da3d6e58dbb8fc4e9669e` |
| WOLFBOX Affiliate Program (free to join; contact) | `https://wolfbox.com/pages/affiliate-program` | `data/evidence_snapshots/wolfbox-affiliate-program.html` | `7ff486058c3bc8d680f780ef86014683da19621923e29da91aff93e76f46f15c` |
| WOLFBOX Content Creator Program | `https://wolfbox.com/pages/content-creator-program` | `data/evidence_snapshots/wolfbox-content-creator-program.html` | `993038ed94e1135b9898d8fdaa162c0e689102b471fd225d3bf47ee36c888787` |

The direct HTTP capture of `wolfbox.com` returned `429`, so the official page was read through the local Orca browser with the same `Agent/vettedgearlab-affiliate-engine` User-Agent policy recorded in the collector, and the JSON response was stored byte-for-byte. No Amazon Program Content was copied into these snapshots.

## 3. Candidate product facts (not approved claims)

All entries below are quoted from official WOLFBOX sources. They are **candidates** for a future evidence pack; none has been approved by the operator, and none may be used in a page yet.

| # | Candidate fact | Official source | Note |
| --- | --- | --- | --- |
| 1 | `24,000 mAh` battery and `4000A` peak current | product JSON description | consistent with guides |
| 2 | `88.8 Wh` battery energy | review/stanley guides | not in the short product description |
| 3 | `45 L/min` airflow and `160 PSI` maximum pressure | product JSON + guides | consistent |
| 4 | inflates `315/70 R17` pickup tire from `30 PSI` to `36 PSI` in `2 minutes and 30 seconds`; `275/70 R17` SUV tire in `1 minute and 20 seconds` | product JSON description | exact test conditions stated by manufacturer |
| 5 | `65W USB-C` fast charging, multiple USB-A ports, `160W DC output` | product JSON description | candidate; verify port semantics before writing |
| 6 | `400-lumen LED` with SOS, strobe and high beam | product JSON description | candidate |
| 7 | operates down to `-4°F` and rated `IP64` | product JSON description | candidate |
| 8 | `10 safety protection features` | product JSON description | vague; needs exact list before use |
| 9 | `up to 10L gas or 10L diesel engines` | product JSON description | **CONFLICT** — see below |
| 10 | gasoline up to `10L`, diesel up to `6L` | Amazon-picks guide and catalog title | **CONFLICT** with item 9 |
| 11 | low-voltage booster function | product JSON description | candidate |
| 12 | recharge in about two hours | product JSON description | guide says `1.5 to 2 hours` with suitable charger |

### Important conflict

The official product-page description says **10L gas or 10L diesel**, while two other official WOLFBOX sources and the catalog title say **10L gas / 6L diesel**. Do not publish any engine-size claim until the operator resolves this discrepancy against a verified manufacturer manual or specification sheet. This is a fail-closed issue.

### Third-party tester references

The manufacturer guides cite Popular Science (winter starts, February 11, 2026) and Car and Driver (Best Inflator/Jumper Combo, February 2026). Those are **second-hand summaries on a manufacturer page**. They cannot be used as independent evidence until the original articles are retrieved, snapshotted and human-reviewed. No ratings or review counts were copied into a claim.

## 4. Manuals and PDFs

The official help center has a `MegaVolt16 / 24 Air User Manual` article listing two PDFs:

- `Wolfbox-MegaVolt1624 Air User Manual-English & Spanish Version.pdf` — 3.08 MB
- `Wolfbox-MegaVolt1624 Air User Manual-5-Language Version.pdf` — 7.39 MB

Clicking `Download` redirected to `Redirecting to sign in…`. The PDF bytes were therefore **not** obtained and no PDF hash can be recorded. These PDFs are `BLOCKED_PENDING_ACCESS` as claim sources. The help-center index snapshot above records the titles and sizes only.

## 5. Official media inventory

Collected by `scripts/collect_manufacturer_media.py` into gitignored `data/manufacturer_media/B0DWRYJWKG/`. Full URLs, raw SHA-256, clean SHA-256 and dimensions are in that directory's `inventory.json`.

All 11 product images contain EXIF; the collector produced EXIF-stripped PNG previews for local review. All media remain **manufacturer copyright, not licensed** — do not publish, promote into `assets/`, or send to any model.

| # | Alt / subject | Size | dHash distance to Amazon in-memory reference | Editorial value if rights are cleared |
| --- | --- | --- | --- | --- |
| 1 | generic product title image | 2000×2000 | 37 | low; duplicate angle |
| 2 | all-in-one jump starter with air compressor | 2000×2000 | 36 | medium; feature overview |
| 3 | generic product title image | 1600×1600 | 41 | low; duplicate angle |
| 4 | `4000Amp` graphic | 2000×2000 | 39 | medium; spec graphic needs fact check |
| 5 | `45 L/min` compressor | 2000×2000 | 29 | high; compressor section |
| 6 | `24000mAh` graphic | 2000×2000 | 27 | high; battery section |
| 7 | smart / precise inflate | 1500×1500 | 36 | medium; compressor UI |
| 8 | `4000A` graphic | 1600×1600 | 36 | medium; spec graphic needs fact check |
| 9 | 3-nozzle compressor | 2000×2000 | 38 | high; accessories section |
| 10 | `400-Lumens` flashlight | 2000×2000 | 29 | high; lighting section |
| 11 | intro video, 5.8 s | 480p downloaded, 1080p/m3u8 also listed | n/a | high if rights cleared; disclosure required inside video |
| 12 | generic product title image | 2000×2000 | 24 | closest angle; best hero candidate if rights cleared |

The dHash comparison is deterministic and local only. A distance of 24–41 means the official images are not pixel-similar to the Amazon reference; that is expected because they are different studio/lifestyle shots. It is **not** a licence, approval, or visual quality verdict. This model cannot inspect image pixels, so the operator must review the staged previews visually before any decision to use them.

Video source: `https://cdn.shopify.com/videos/c/vp/b4a20d6ccfd04dfe9f069a81a520ae16/b4a20d6ccfd04dfe9f069a81a520ae16.SD-480p-1.5Mbps-58124455.mp4`, 1,082,905 bytes, SHA-256 recorded in `inventory.json`. It is staged for review only. If used in a future video, the disclosure must be inside the video, preferably audio + text.

## 6. Would a disclaimer or credit sheet make the photos usable?

**No.** A notice saying where the photos came from is good practice *after* permission exists, but it does not create a licence and does not override the copyright owner's terms.

The captured WOLFBOX Terms of Service state verbatim:

> All content included as part of the Service, such as text, graphics, logos, images, as well as the compilation thereof, and any software used on the Site, is the property of WOLFBOX or its suppliers and protected by copyright and other laws that protect intellectual property and proprietary rights.

> You will not modify, publish, transmit, reverse engineer, participate in the transfer or sale, create derivative works, or in any way exploit any of the content, in whole or in part, found on the Site. [...] You will use protected content solely for your personal use and will make no other use of the content without the express written permission of WOLFBOX and the copyright owner. [...] We do not grant you any licenses, express or implied, to the intellectual property of WOLFBOX or our licensors except as expressly authorized by these Terms.

So the exact missing element is **express written permission**, not attribution. Two separate obligations must not be confused:

- `As an Amazon Associate I earn from qualifying purchases.` is the FTC/Associates affiliate disclosure. It says nothing about image rights.
- A photo credit / `Source: WOLFBOX product page` note is attribution. It only becomes relevant once a licence or permission allows the use.

US `fair use` (17 U.S.C. § 107) is a fact-specific defence, not a permission. Here the factors are unfavourable for our intended use: commercial affiliate page, Creative/photographic works, entire images, and a market where those images are exactly the manufacturer's marketing material. We do not rely on it. "Nominative fair use" of the brand name to identify the product is different from reusing copyrighted photographs.

### Paths that would actually unblock the images

1. **Written permission from WOLFBOX.** Contact `service@wolfbox.com` and/or `affiliate@wolfbox.com`. Ask explicitly for permission to reproduce, crop/EXIF-clean, host and display the named product images on our site, including the required credit wording and an expiry/term. Store the reply as operator evidence with snapshot path and SHA-256, then add a `media_rights` record before any promotion.
2. **Join the free WOLFBOX Affiliate Program or Content Creator Program** and obtain official brand assets under a written grant. Both pages were captured above; neither page itself grants a general image licence.
3. **Use the operator's own photograph** of the unit. This remains the $0, lowest-risk route and was already chosen for the interim flow.
4. **Keep the CC0/CC BY Commons/Openverse candidates** as the only automatically promotable source, with verifiable licence URL, exact-model match and attribution.

Until one of those happens, the staged files stay in gitignored `data/manufacturer_media/B0DWRYJWKG/` with status `REVIEW_ONLY`. No crop, re-encode, EXIF-cleaned preview or credit sheet changes that status.

## 7. Decisions and next actions

1. **No content was created** for `B0DWRYJWKG`. No evidence pack, page, product record or promoted asset.
2. **Engine-size claim is blocked** pending resolution of 10L diesel vs 6L diesel.
3. **Manufacturer media cannot be used** under the current rights policy. Only CC0/CC BY candidates with verifiable licences can be promoted automatically. Obtain explicit written permission or keep this as text-only research.
4. **PDFs are blocked** because the help center requires sign-in.
5. **Action for operator:** review `data/manufacturer_media/B0DWRYJWKG/` locally, especially previews #12, #6, #5, #9 and #10, and the staged video. If permission is granted, record that permission as operator evidence before any use.
6. **Action before publishing:** retrieve original Popular Science and Car and Driver articles and create a human-reviewed evidence pack with exact snapshots and hashes. Never use Amazon listing text or ratings as the primary claim source.
