# Analytics and attribution plan

Prepared 2027-01-01. The repo and README say GTM container GTM-58499MVM loads on every page; `dataLayer.push({site_version:'new-2026'})` runs before GTM; booking links carry `data-track="booking_click"`; tel/sms/mailto carry `call_click`, `text_click`, `email_click` with a `link_location`; UTM parameters from the URL are kept for the browser session and appended to booking-engine links (README.md, main.js). Meta Pixel is off until a pixel id is set. Whether GA4, Search Console and Bing Webmaster Tools are already configured for thehotelmac.com: **unknown, needs account access**.

## 1. What is being measured

Three layers, never mixed:

1. **Discovery** (did people find us): impressions, clicks, average position per page and query from Search Console and Bing Webmaster Tools; Google Business Profile views and actions (needs GBP access); AI panel results (measurement-protocol.md).
2. **Engagement** (did they act on the site): GA4 sessions by source/medium, key pages, `booking_click`, `call_click`, `text_click`, `email_click`, `room_finder`, scroll and page views of proposed guides.
3. **Commercial** (did they become business): confirmed reservations, room-nights and revenue in OnRes, attributed where possible.

**A booking click is not a reservation.** `booking_click` means someone clicked a link to the OnRes booking engine. It says nothing about whether they finished. Reporting must label it "booking click" or "booking intent". Only an OnRes-confirmed reservation is a "booking".

## 2. Setup checklist

### GA4
1. Confirm a GA4 property exists and that its tag is delivered through GTM-58499MVM. Unknown today. If a legacy Universal Analytics tag is in the container, remove it.
2. Create GA4 events from the dataLayer events: booking_click, call_click, text_click, email_click, room_finder. Parameter: `link_location`. Mark booking_click, call_click, text_click, email_click as key events (call them "Contact intent" and "Booking intent" in reports).
3. Custom dimension: `site_version` (value new-2026) to compare the old and new site during the cutover window.
4. Exclude internal traffic (hotel staff IPs) with a data filter once IPs are known.
5. Link GA4 to Search Console (requires Editor on GA4 and owner on Search Console).

### Search Console
1. Verify the **Domain** property for thehotelmac.com by DNS TXT (needs DNS access; blocked until Raj or the DNS holder acts). Also keep the URL-prefix `https://www.thehotelmac.com/`.
2. After the robots.txt and noindex change on production, submit `https://www.thehotelmac.com/sitemap.xml` (README step 7).
3. Export current indexed URLs and queries from the old site before cutover so the redirect map is complete (requires Search Console access).
4. Record the date of robots change and first successful fetch in URL Inspection.

### Bing Webmaster Tools
1. Import from Search Console or verify by DNS/meta tag. Submit the sitemap. Bing says it rechecks a submitted sitemap about once a day and ignores changefreq/priority but uses `lastmod` (https://blogs.bing.com/webmaster/July-2025/Keeping-Content-Discoverable-with-Sitemaps-in-AI-Powered-Search).
2. Consider IndexNow after launch; the same Bing post describes it. Implementation on the static host: unknown.

### Microsoft Clarity / heatmaps
Optional; skip until consent is in place.

## 3. OnRes: cross-domain and confirmation tracking

The booking engine lives on a different domain: `onressystems.com/reservations/?property=The-Hotel-Mac` (from the site HTML). That makes three options:

| Option | What it gives | Requirement | Status |
|---|---|---|---|
| A. Track outbound `booking_click` only (current) | Intent counts by source, page, UTM | Already in code (README) | Implemented but awaiting verification in GTM Preview (README launch step 5) |
| B. GA4 cross-domain measurement to onressystems.com | One session from site to booking engine; allows seeing the booking engine pages as part of the journey | Google says each domain's page must carry the Google tag with the same G- ID, and the linker adds `_gl` parameter to links/forms; redirects that drop it break the chain (https://support.google.com/analytics/answer/10071811?hl=en). Whether OnRes lets a hotel add a GA4 tag or GTM to its booking engine: **unknown**. Other PMS vendors document this (for example Mews: https://docs.mews.com/booking-engine-guide/integrations/ga-cross-domain-tracking ) but OnRes's knowledge base requires login, so we cannot read it. | Blocked by missing access (OnRes admin / support) |
| C. Confirmed-reservation import | True bookings by channel | OnRes export or feed. The OnRes MCP/mirror in Raj's workspace receives pushed reservations (reservation count, last message) but carries no source/UTM field we can verify. Whether OnRes records the referrer or UTM at booking: **unknown**. | Blocked by missing information |

Actions:
1. Ask OnRes support (+1 866 687 7057 per https://www.onressoftware.com/): (a) can the hotel insert a GA4 or GTM tag on the booking engine and its confirmation page; (b) do reservations store a source/UTM/referrer; (c) can a "booking confirmed" event or URL be fired; (d) what landing URL and query parameters they send for Google free booking links.
2. Until then, use a manual reconciliation: count `booking_click` sessions per week and compare with OnRes direct-channel reservations per week; report both separately and the ratio, never as a conversion rate of unique people.
3. The homepage date picker does not pass dates to OnRes (parameter names unconfirmed, REVIEW.md). Confirming the OnRes date parameters would let us track a "date selected" event and reduce drop-off, but that is unverified work.

If Google free booking links are live, use the tracking parameters described in Google's guidance (campaign id or IF-AD-CLICK to separate ad clicks from free-link clicks, and a verification parameter to exclude Google's test clicks): https://support.google.com/hotelprices/answer/10473662?hl=en . Whether OnRes passes these through is unknown.

## 4. Phone, text and email click tracking

- Events already in the site code: `call_click`, `text_click`, `email_click` with `link_location` (hero, nav, room, sticky, footer, page).
- These count taps on links, not calls answered. To know calls answered, the phone system's log is needed. Quo (the hotel's phone tool in Raj's workspace) has call and message history tools, but whether the hotel's published number (510) 253-5088 is on Quo is unconfirmed. Do not merge call-tap counts with answered calls without that confirmation.
- Desktop users often click tel: links with no app to handle them; expect undercounting of real intent.
- Call tracking numbers (dynamic number insertion) would break the NAP consistency described in local-seo-audit.md; do not use on the website without a plan that keeps the primary number in structured data.

## 5. Privacy and consent

- The site has a plain-language privacy page (/privacy/) with opt-out instructions and California wording. It is a draft awaiting owner or counsel review (REVIEW.md 1b). The site has no cookie consent banner in the code we searched (no "consent" strings found in main.js). Whether a banner is legally required for the audience is a legal question; not answered here.
- Google says GA4 needs consent for analytics to set first-party cookies when consent mode is in use (https://support.google.com/analytics/answer/10071811?hl=en). If a consent banner is added later, update GTM with consent mode and re-test events.
- Do not put names, emails or phone numbers into GA4 parameters or URLs. The booking handoff must not append personal data.
- The Meta Pixel is off. Switching it on adds advertising-tracking obligations; update /privacy/ first (README and REVIEW.md say so).
- Guest reviews shown on the site need platform terms checked (REVIEW.md).

## 6. Dashboard spec

One page, updated monthly (weekly during the first 8 weeks after launch). Columns are the three layers. **No values are filled in; every cell starts as "unknown until first data".**

| Metric | Layer | Source | Segment | Notes |
|---|---|---|---|---|
| Search impressions | Discovery | Search Console | page, query group (brand, local, amenity, corporate) | Brand vs non-brand split is essential |
| Search clicks | Discovery | Search Console | same | |
| Average position | Discovery | Search Console | same | Use per query, not site average |
| Bing impressions/clicks | Discovery | Bing Webmaster Tools | page | |
| Indexed pages vs sitemap (30 URLs) | Discovery | Search Console, Bing | sitemap | Preview had noindex on all pages |
| Google Business Profile views, calls, website clicks, direction requests | Discovery | GBP Insights | | Needs account access |
| AI panel mention/recommendation/citation rate | Discovery | measurement-protocol.md | system, category | With denominators |
| Sessions by source/medium | Engagement | GA4 | landing page | Organic, direct, referral, AI referrers (chatgpt.com etc. where visible) |
| Engaged sessions, key page views (rooms, room pages, contact) | Engagement | GA4 | | |
| booking_click (labelled "booking intent") | Engagement | GA4 | source, page, link_location | Not a booking |
| call_click, text_click, email_click ("contact intent") | Engagement | GA4 | link_location | Not calls answered |
| room_finder use | Engagement | GA4 | | |
| Confirmed direct reservations, room-nights, revenue | Commercial | OnRes export | channel, week | Source attribution only if OnRes provides it |
| Calls answered, texts received | Commercial | phone system log | | Only if number is on the phone system |
| OTA vs direct share | Commercial | OnRes | | Track trend, not cause |
| Cancellations and no-shows | Commercial | OnRes | | Booking clicks and bookings are not revenue |

Reporting rules: show date ranges and sample sizes; compare like periods (same weekdays; same lead time for year-over-year); do not attribute any change to SEO within the first 8 weeks; never present booking clicks as bookings.

## 7. Implementation status

- Event instrumentation in site code: Implemented but awaiting verification (GTM Preview).
- GA4 property, key events, Search Console domain, Bing Webmaster: Blocked by missing access.
- OnRes cross-domain and confirmation tracking: Blocked by missing access / unknown OnRes capability.
- Dashboard: Proposed future work (after the first data).
