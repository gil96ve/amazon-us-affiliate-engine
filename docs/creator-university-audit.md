# Amazon Creator University compliance audit

**Date:** 2026-11-29
**Official source:** [Creator University hub](https://www.amazon.com/-/es/b?node=48482381011) and 33 linked nodes.
**Method:** Amazon returned HTTP 503 to direct fetches, so the rendered pages were read with the Orca headless browser. No third-party summaries were used.
**Scope:** Affiliate links, Influencer Storefront, Shoppable Photos, Idea Lists, Shoppable Videos, Amazon Live, Creator Ads, Amazon AI tools, PAAPI/Creators API, reports and the Do's/Don'ts policy.
**Artifact language:** en-US. Chat language remains es-ES.

> Policies can change. This audit is a point-in-time operating map derived only from the official pages listed at the end. The live Amazon policy is the final authority.

## Executive summary

An autonomous affiliate engine is allowed if its content is original, tied to Amazon products, visibly disclosed, and built from owned, licensed or official-API media. The main gaps for this repository are:

1. **Videos are not eligible yet.** Store videos require an active US Storefront; current clips are six seconds and 1280×720, while the quality guidance is at least 30 seconds and Creator Ads require 10–30 seconds at 1080×1920 with voice.
2. **AI is allowed with two hard limits:** label content as sponsored and AI-generated, and never pass Amazon data to an AI model or train a model with Amazon data.
3. **Nine media sets are concept drafts.** They are not final product photography and must not be uploaded as Shoppable Photos.
4. **The cable tray page is correctly blocked from Store content.** Amazon affiliate links may point to search results, but Store items need at least one tagged Amazon product.

## Allowed

### Affiliate links

- Create links with GetLink for mobile, SiteStripe / the web toolbar on desktop, or the Share button in the Storefront.
- Use a tracking ID on every link. `tag=vettedgearlab-20` satisfies this rule.
- As an Associate, links may point to a product, search results, the Amazon homepage or another Amazon.com page. Product search bars are also permitted on a site.
- Attribution generally lasts 24 hours from a click: if the shopper adds an eligible item to the cart inside that window, the commission can still be credited after checkout.
- Sharing a Storefront or list through Amazon's Share button adds tracking automatically.
- Lists may be organized by category, price, season or niche.

### Storefront

- Associates and Influencers with three sales in the last 180 days can have a Storefront; Amazon describes the feature set as the same for both.
- One Storefront per country per account is allowed.
- Supported content: Shoppable Photos, Idea Lists, Collages, Media Lists for books/movies/series/podcasts/music, Shoppable Videos and Amazon Live.
- Shoppable Videos are listed as US/India in the Storefront FAQ; Live is US-based with the Amazon Live Creator app.
- Outside the US/India markets, Store content is limited to lists and tagged photos.
- Global Earning extends a Storefront to nine additional markets with translated content and locally available products.
- Up to eight posts can be pinned, and seasonal content can be archived.

### Shoppable Photos

- Use creator-owned photos and let Amazon AI auto-tag products, then review and edit the tags.
- Technical FAQ requirements: minimum width 105 px; `.jpg`, `.jpeg`, `.png` or `.bmp`; under 5 MB; greater than 72 dpi.
- The described mobile flow permits up to 15 tagged products in one photo.
- Title AI and Caption AI can draft the title and description, but the creator must edit/review them.
- For Creator Ads, Amazon recommends 9:16 or 1:1 images at 1080 px, good lighting, a sharp subject, product in use and low visual clutter.

### Idea Lists

- Group products by theme and add products from recent orders, browsing history or search.
- Add creator descriptions of up to 140 characters per product.
- Publish, save as a draft or schedule the list.
- Use the Share flow to obtain a tracked affiliate link; the `#FoundItOnAmazon` hashtag does not earn a commission by itself.

### Shoppable Videos

- Upload MP4 or MOV files smaller than 5 GB when an eligible Storefront is active.
- Amazon recommends at least 30 seconds for quality and allows up to 10 tagged products or subscriptions per video.
- Tag only products visible in the video.
- Store videos may appear in the Storefront, Amazon homepage, search results and product pages.
- Reuse of the creator's own social content is allowed when it still meets the guidelines.
- Voice-over explaining the product is preferred; music-free videos avoid muting and Creator Ads rejection.
- Only calls to action supported by Amazon's player should be used.

### AI and automation

- AI/automation may assist headlines, social copy, overlays and creative workflows.
- All content created or assisted by AI software must clearly state both that it is sponsored and that it is AI-generated.
- A specific checkbox is available for AI-generated people in some jurisdictions.
- The creator remains responsible for reviewing generated text.

### Creator Ads and other earnings

- Creator Ads is available to eligible Influencer Program members in the US, Canada, the UK, Germany, France, Spain and Italy.
- Amazon may use Storefront content in ads on Meta, TikTok, Pinterest, Snapchat and Reddit. Joining AIP grants usage rights, with opt-out and Storefront-selection controls.
- Creator Ads Boost extends Instagram Stories with affiliate links, deep linking, Meta approval, a professional account and a verified handle.
- Additional earnings: Creator Connections with brands, eligible subscriptions such as Prime, Audible, Amazon Music and Kindle+, Amazon Live, print-on-demand, Global Earning and Creator Central reporting.
- Creator Central provides daily reports, featured products, onsite commissions and payments roughly 60 days after month end.

## Conditional

| Activity | Condition |
|---|---|
| Store upload | Active Storefront in the correct country; active US Storefront for Shoppable Videos. |
| Image reuse | Own photo, written license, or official Creators API evidence recorded in `data/media_briefs.json`. |
| AI disclosure | `Sponsored content. AI-generated visuals.` for generative work; conservative `AI-assisted` wording when AI only audits local pixels. Keep the exact Associate disclosure unchanged. |
| Amazon AI tags/titles | Review and edit every generated tag, title and caption before publishing. |
| Video length | At least 30 seconds recommended for Store; 10–30 seconds for Creator Ads. |
| Video audio | Clear voice-over; no music if the video must remain fully eligible. |
| Product tags | Maximum 10 in a Store video, and only products that visibly appear. |
| API data | Use only to drive traffic to Amazon; never share credentials, scrape prices, create price alerts, or send data to third-party shopping engines. |
| Paid social | Only for our own channels and without sending paid traffic directly to Amazon through affiliate links. |

## Forbidden

### Content and rights

- Images, videos or screenshots from product detail pages or listing media.
- Copied or minimally modified content from other creators.
- The same content uploaded twice to the Storefront.
- Content that is not ours, misleading, false, defamatory, violent, illegal or sensitive.
- Amazon trademarks in a domain, subdomain, username, alias or group name.
- Amazon logos in confusing backgrounds or Amazon screenshots/recordings outside the allowed flows.
- Logos of external sellers on our site.
- Counterfeits, copies, replicas or IP-infringing lookalike products.
- Framing Amazon or imitating its style in a confusing way.

### Links and traffic

- Paid ads or search engines sending direct affiliate traffic to Amazon.
- Bidding on `Amazon`, `Kindle`, Amazon brands, variants or misspellings.
- Posting affiliate links in third-party forums, auctions or coupon sites.
- Sending links by email, SMS, phone, print or to people who did not request them.
- Incentives, rebates, discounts, points, donations or bonuses tied to purchases.
- Asking friends, family or associates to buy through our links.
- Asking users to bookmark our affiliate links.
- Collecting customer order numbers, names, addresses or other Amazon customer data.

### API and data

- Sharing PAAPI/Creators API credentials.
- Using API data in Google Product Search, Bing Shopping or other third-party shopping engines.
- Price tracking or price alerts built from API data.
- Combining API automation into a prohibited workflow.
- Training an AI model with Amazon data.
- Passing Amazon information to an AI service or automation tool. The FAQ answer is explicit: not permitted.
- Mobile apps linking to Amazon without the required amendment/approval.

### Storefront and video

- Content without at least one Amazon product.
- Links to other sellers for items not sold on Amazon.
- External links other than allowed social channels.
- Video uploads without an active US Storefront.
- Tagging products that do not appear in the video.
- Unsupported calls to action in video overlays.
- Music in videos that must remain eligible for Creator Ads or fully audible in Amazon's player.

### Creator Ads

- Explicit prices or discount percentages.
- Competitor brands.
- Phrases such as `dupe`, `inspired by [Brand]`, `[Brand] lookalike`, `look for less`, `better than [Brand]`, `[Brand] vs Amazon` or `[Brand] alternatives`.
- Products that copy iconic brand designs, or authentic luxury goods placed next to counterfeit versions.
- Screenshots of other apps, playback controls or product detail pages.
- Wrong product links.
- Excessive overlay text, extreme close-ups, a product merely lying on a table, or packaging-only shots.
- Alcohol, tobacco, violence or otherwise inappropriate content.
- Amazon grants no exceptions on request; participation is invitation-based.

## Application to this repository

### Already compliant

- Exact disclosure: `As an Amazon Associate I earn from qualifying purchases.`
- Exact CTA: `Check Latest Price on Amazon`.
- Tracking tag: `vettedgearlab-20`.
- No static prices; the validator rejects dollar-plus-digit forms, `USD` plus digits and `only` plus digits.
- Public site on GitHub Pages.
- No Amazon image scraping; rights are declared in `data/media_briefs.json`.
- `under-desk-cable-tray` is blocked from Store content with `NO_AMAZON_PRODUCT_ASIN`.
- Product pages carry sponsored/AI disclosures.
- Ollama reviews local pixels only and receives no titles, features, prices or ratings from Amazon.
- Nothing has been uploaded or scheduled externally.

### Open items

1. Confirm whether an active US Influencer Store exists, or whether the account has reached three sales in 180 days for an Associate Storefront.
2. Rebuild current six-second clips to at least 30 seconds with voice-over and no music before any Store upload. Creator Ads need a separate 10–30 second vertical 1080×1920 cut.
3. Keep the nine concept media sets as drafts until real images with declared rights replace them.
4. Configure Creators API credentials outside the repository; run the dry run, then a three-ASIN pilot.
5. Decide whether to correct or remove the cable tray page.
6. Keep the explicit guardrail that no Amazon text or numeric data may be passed to an LLM, local or remote.
7. Ask for explicit operator approval before using any publishing tool.

## Official sources consulted

- Hub: `node=48482381011`
- Do's & Don'ts: `node=53643932011`
- Policy guide: `node=204242707011`
- Storefront: `node=53641474011`
- Global Store: `node=53643234011`
- Shoppable Videos: `node=53633762011`
- Amazon Live: `node=53633063011`
- Links: `node=53629917011`
- AI: `node=206296140011`
- Creator Ads: `node=53636072011`
- FAQ: `node=51812349011`
- Reports: `node=53644025011`
- Creator Central: `node=122172806011`

Operational_rules: [Amazon Influencer Store content policy](amazon-influencer-store-content-policy.md).
