# WOLFBOX image permission request — draft only, NOT SENT

**Status:** `DRAFT_FOR_OPERATOR`. No email has been sent. No rights have been granted. Nothing in this file changes the `REVIEW_ONLY` status of `data/manufacturer_media/B0DWRYJWKG/`.

**Send it from:** the operator's own email account. This agent must not send it.
**To:** `service@wolfbox.com` — optional cc: `affiliate@wolfbox.com`.

## Subject

`Permission request — product images for editorial article (WOLFBOX MegaVolt 24Air, ASIN B0DWRYJWKG)`

## Body

```text
Hello WOLFBOX team,

I write on behalf of an independent US editorial site that publishes product
guides and participates in the Amazon Associates program. We are preparing an
article about the WOLFBOX MegaVolt 24Air jump starter / air compressor
(ASIN B0DWRYJWKG), based on your official product page and documentation.

We read your Terms of Service and understand that the images and video on
wolfbox.com are owned by WOLFBOX or its suppliers and that any use requires
express written permission. We are therefore asking for that permission; we
are not assuming it.

Could you please confirm in writing that we may:

  1. reproduce, crop, remove EXIF metadata, re-encode and host the 11 product
     images listed below on our site;
  2. display them in a single editorial article about this product;
  3. use the 5.8-second product intro video listed below, with our standard
     affiliate disclosure included inside the video (spoken audio plus
     on-screen text);
  4. use the credit line below, or tell us the exact wording you require.

If you prefer to grant only a subset, our priority files are:
  #12 main product angle, #6 "24,000 mAh" graphic, #5 "45 L/min" compressor,
  #9 three nozzles, and #10 "400 lumens" flashlight.

Proposed credit line:
  "Images and video courtesy of WOLFBOX. Source:
   https://wolfbox.com/products/jump-starter-with-air-compressor-4-in-1-wolfbox-megavolt-24air
   (c) WOLFBOX. Used with permission."

Please also confirm:
  - whether this covers only this article or also future updates of it;
  - any expiry date or revocation conditions;
  - whether a specific attribution format is mandatory;
  - whether the video is included in the same permission or needs a separate one.

If you do not grant permission, we will publish a text-only article and/or use
our own photograph of the unit. We will not use your images or video until we
receive your written confirmation.

Thank you,
[Operator name]
[Site URL]
[Reply email]
```

## What to do when a reply arrives

Do **not** promote anything on the strength of a verbal or implied answer. Store the reply as operator evidence with:

- raw message snapshot path and SHA-256;
- sender address and timestamp;
- exact ASIN, image URLs and video URL covered;
- allowed transformations (`crop`, `EXIF_strip`, `re-encode`, `host`);
- required credit wording;
- expiry / revocation terms;
- whether the video is covered.

Then add a `media_rights` record and ask for human approval before any file leaves staging. Until then the files stay in gitignored `data/manufacturer_media/B0DWRYJWKG/` and nothing is published.

## Appendix — exact assets covered by the request

Product page: `https://wolfbox.com/products/jump-starter-with-air-compressor-4-in-1-wolfbox-megavolt-24air`

| # | Source URL |
| --- | --- |
| 1 | `https://cdn.shopify.com/s/files/1/0722/1077/6353/files/20260306-133516_2.webp?v=1774494247` |
| 2 | `https://cdn.shopify.com/s/files/1/0722/1077/6353/files/2_354a67b7-dbc5-414f-95f6-728859ed331c.webp?v=1775557592` |
| 3 | `https://cdn.shopify.com/s/files/1/0722/1077/6353/files/1_135bb53c-16d1-45bc-b375-60c958250245_1.webp?v=1775557592` |
| 4 | `https://cdn.shopify.com/s/files/1/0722/1077/6353/files/3_dd5b7d65-7bc5-4df8-832e-38fc84ad43cd.webp?v=1792667959` |
| 5 | `https://cdn.shopify.com/s/files/1/0722/1077/6353/files/5_ecb13990-a902-4004-9354-363ee61a1261.webp?v=1775557592` |
| 6 | `https://cdn.shopify.com/s/files/1/0722/1077/6353/files/Jump_Starter_with_Air_Compressor-24000mAh.webp?v=1775557592` |
| 7 | `https://cdn.shopify.com/s/files/1/0722/1077/6353/files/22_cb8ea56c-3b6c-43b5-854e-207d443e884f.webp?v=1775557592` |
| 8 | `https://cdn.shopify.com/s/files/1/0722/1077/6353/files/4000A_6cb9da96-71c0-4de0-a6fb-de5469fd1e75.jpg?v=1781075249` |
| 9 | `https://cdn.shopify.com/s/files/1/0722/1077/6353/files/20251022-142128.webp?v=1775557592` |
| 10 | `https://cdn.shopify.com/s/files/1/0722/1077/6353/files/8_2ba60c99-c9de-4e96-a931-2c7ae1758536.webp?v=1775557592` |
| 12 | `https://cdn.shopify.com/s/files/1/0722/1077/6353/files/20260224-193939_ae6e2cd9-3ddd-4634-9c6c-b700ca10537c.webp?v=1775557592` |

Video, 5.8 s, source `b4a20d6ccfd04dfe9f069a81a520ae16`:

- 480p: `https://cdn.shopify.com/videos/c/vp/b4a20d6ccfd04dfe9f069a81a520ae16/b4a20d6ccfd04dfe9f069a81a520ae16.SD-480p-1.5Mbps-58124455.mp4`
- 720p: `https://cdn.shopify.com/videos/c/vp/b4a20d6ccfd04dfe9f069a81a520ae16/b4a20d6ccfd04dfe9f069a81a520ae16.HD-720p-4.5Mbps-58124455.mp4`
- 1080p: `https://cdn.shopify.com/videos/c/vp/b4a20d6ccfd04dfe9f069a81a520ae16/b4a20d6ccfd04dfe9f069a81a520ae16.HD-1080p-7.2Mbps-58124455.mp4`
- HLS: `https://cdn.shopify.com/videos/c/vp/b4a20d6ccfd04dfe9f069a81a520ae16/b4a20d6ccfd04dfe9f069a81a520ae16.m3u8`
