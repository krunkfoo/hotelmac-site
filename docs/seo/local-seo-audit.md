# Local SEO and listings audit

Prepared 2027-01-01 from public pages only. No account was accessed, no listing changed, no outreach sent.

## Canonical business facts used for comparison (from the new site, build output in this repo)

- Name: The Hotel Mac & Suites (site title and JSON-LD)
- Address: 10 Cottage Ave, Point Richmond, CA 94801 (Annex 36 Railroad Ave, Carriage House 30 Railroad Ave, gated lot 21 Washington Ave, per the site map text)
- Phone: (510) 253-5088 (calls and texts); restaurant (510) 292-5991 is a separate business
- Email: info@thehotelmac.com
- Website: https://www.thehotelmac.com/
- Rooms: 15 across three buildings. Check-in 3 PM, check-out 11 AM. Non-smoking.

## Results by platform

| Platform | What we could see publicly | Consistency findings | Needs Raj's account access? |
|---|---|---|---|
| Google Business Profile and Google Maps | **Not observable.** Google Maps and Search are not readable by our fetch tool. Status of claim, category, duplicates, hours, photos: unknown, needs login or manual search. | Google's own guidance says hotel profiles can edit attributes only when claimed and verified, hotels cannot edit business hours, and booking links and prices come from Hotel Ads and free booking links (https://support.google.com/business/answer/9177958?hl=en). | Yes: confirm the profile is claimed, check primary category is a hotel category, confirm address/phone/website match, confirm website link goes to https://www.thehotelmac.com/ after cutover. |
| Google Hotels | **Not observable** directly. | Free booking links are unpaid and route clicks to the partner landing page; a hotel using a reservation system "may already be connected through their provider" (https://support.google.com/hotelprices/answer/10472393?hl=en). Whether Hotel Mac currently has links is unknown. | Yes, plus OnRes confirmation (see section below). |
| Bing Places | Not observable. | Unknown. | Yes: claim or import from Google and confirm NAP. |
| Apple Business Connect | Not observable. Apple documents the programme at https://support.apple.com/en-il/guide/apple-business-connect/abcb98816a34/web . | Unknown. | Yes: claim place card, confirm name, address, phone, URL, hours, photos. |
| Yelp | Yelp page was blocked to our fetcher (robots). A search for "Hotel Mac Yelp" returned no Yelp result. Existence unknown. | Unknown. | Yes. |
| Tripadvisor | Our search for a Hotel Mac Tripadvisor page returned no Tripadvisor URL (only OTAs). Existence, rank, rating: unknown, needs manual check. | Unknown. | Yes. |
| Expedia (and Hotels.com, Travelocity, Orbitz) | Readable. Listing "Hotel Mac", 10 Cottage Avenue, Richmond CA 94801, 9.2/10 from 461 reviews, property class 2.5, "3 buildings and 3 floors", 15 rooms, 78+ photos. https://expedia.com/Richmond-hotels-Hotel-Mac.h20957059.Hotel-information . Hotels.com mirror: https://no.hotels.com/ho671625888/hotel-mac-richmond-united-states-of-america | See discrepancies below. | Yes: Expedia Partner Central edits (through OnRes channel manager if connected; unknown). |
| Booking.com | Page did not load for our fetcher (JavaScript check). A Kayak page reports a Booking.com score line of 89 reviews, but that is not a primary source. Listing details: unknown. | Unknown. | Yes. |
| Kayak / MapQuest / lastminute / Trip.com | Kayak: "Hotel Mac", 10 Cottage Avenue, phone +1 510 253 5088, 7.3 from 93 reviews, 2 stars, "restaurant, free parking, bar, free Wi-Fi", "some include a kitchen" https://www.kayak.com/Richmond-Hotels-Hotel-Mac.214602.ksp . MapQuest: "Hotel Mac", 10 Cottage Ave, Richmond CA 94801 (no phone or site shown) https://www.mapquest.com/us/california/hotel-mac-11937359 | Phone matches on Kayak. | Low priority. |
| Richmond Chamber of Commerce (rcoc.com) | Directory has a "Hospitality: Hotels, Motels, BnB" category. The first page we read shows 3C to Appleberry only, so membership is unknown. Join route: https://www.rcoc.com/member-directory ; (510) 234-3512. | Unknown. | Yes if joining. |
| Point Richmond Business Association | Membership $100 per year ($50 nonprofits), monthly luncheon, website promotion; no public member directory on the page read. https://pointrichmondbusiness.com/?p=2202 | Unknown if member. | Yes. |
| Visit Richmond (City of Richmond) | City page does not list hotels or accept submissions; mentions only the historical Carquinez Hotel. https://richmondca.gov/4540/55670/Visit-Richmond | Gap: no lodging listing route found. | Ask city; no account. |
| PointRichmond.com neighborhood guide | Features Hotel Mac and describes it as a 1911 historic hotel housing Ristorante Biancoverde; offers "Suggest an Edit". https://www.pointrichmond.com/ | Restaurant name spelled "Biancoverde" there; brand casing varies. | Contact via Suggest an Edit. |
| Wikipedia | Says Hotel Mac has 10 rooms, 1911 built, NRHP listed 1979, and that the restaurant reopened as Ristorante Biancoverde July 2023. https://en.wikipedia.org/wiki/Hotel_Mac | Room count conflicts with 15 on the site. Not a listing to edit by the hotel; use Talk page with sources. | No. |

## Discrepancies found (public evidence only)

1. **Name variants.** Site: "The Hotel Mac & Suites". Expedia, Hotels.com, Kayak and MapQuest: "Hotel Mac". Hotels.com also shows "Richmond Mac, Richmond Hotel Mac" as alternative names. Decide a primary name and keep aliases intentional.
2. **Locality.** Aggregators label it "Richmond, CA", not "Point Richmond". The postal locality "Richmond" is correct for 94801; the site JSON-LD uses addressLocality "Point Richmond". Pick one for structured data and listing profiles, and keep Point Richmond in the description and neighborhood fields. **Owner decision.**
3. **Aggregator URL labelling.** Expedia-family URLs for the same property carry both "Richmond-hotels-Hotel-Mac" and "Concord-Hotels-Hotel-Mac" paths (same property id h20957059). This looks like a regional label quirk, not a duplicate listing; confirm in Expedia Partner Central.
4. **Amenities on Expedia that the new site does not claim:** "meeting rooms / business services", "bar", "daily housekeeping", "restaurant and bar". REVIEW.md says no meeting room is claimed and the restaurant is a separate business. Expedia itself carries a review noting the restaurant is a separate business. Fix through the channel manager once owner confirms real amenities.
5. **Star class.** Expedia shows class 2.5; Kayak shows 2 stars. Class is platform-assigned. Not directly editable in most cases.
6. **Hotels.com description** says "about 15 minutes' drive from the bay and UC Berkeley". That is aggregator text with no stated source. Do not copy it to the site. Verify with a live mapping tool.
7. **Room count.** Wikipedia says 10 rooms; site and Expedia say 15.
8. **Restaurant phone.** The old restaurant phone (510) 374-6511 was replaced on the new site by (510) 292-5991. Any directory still listing the old number is a gap; search not done here.
9. **Rating scale noise.** Expedia 9.2/10 (461) vs Kayak 7.3 (93) measure different samples; never merge them into one statistic.

## Gaps

- No public evidence of a Hotel Mac Tripadvisor page, Yelp page, Bing Places entry, Apple Maps place card or Google Business Profile could be obtained with our tools. They may exist. **Unknown.**
- No visible listing of Hotel Mac in a city-run tourism directory (none found).
- Historic Hotels of America: eligibility criteria are age 50+, National Historic Landmark or NRHP listed or eligible, and historic significance (https://historichotels.org/us/about-historic-hotels/). Hotel Mac's NRHP status needs confirmation before nomination. Nomination form is at https://www.historichotels.org/nominate-hotel .

## Does OnRes support Google connectivity and free booking links?

- OnRes's own marketing page lists "Google Hotel Ads" among direct connections alongside Booking.com and Expedia, and says the booking engine "sits on your own website". https://www.onressoftware.com/?p=1517
- Google says hotels that use a reservation system "may already be connected through their provider". https://support.google.com/hotelprices/answer/10472393?hl=en
- Google's connectivity partner directory was readable only in part (first 100,000 of about 253,000 characters). OnRes did not appear in the portion read, so we **cannot confirm** OnRes is listed as a free-booking-links partner. https://developers.google.com/hotels/connectivity-partners
- OnRes's knowledge base requires login (redirected to onressystems.com login), so setup instructions are unavailable to us.
- **Conclusion: unknown.** Ask OnRes support (phone +1 866 687 7057 per their site https://www.onressoftware.com/) whether Hotel Mac's property is live on Google free booking links, and what landing URL and tracking parameters they send.
- Free booking links cost nothing and ranking is not bid-based (same Google page). Google's tracking guidance: use campaign id or IF-AD-CLICK style parameters to tell ad clicks from free-link clicks, and a verification parameter to exclude Google's test clicks (https://support.google.com/hotelprices/answer/10473662?hl=en). How OnRes exposes these is unknown.

## Exact changes needing Raj's account access (list only; none performed)

1. Google Business Profile: claim/verify, confirm primary category, address, phone (510) 253-5088, website https://www.thehotelmac.com/, add hotel attributes (pet friendly noting Carriage House only, parking, self check-in), remove any amenity Google shows that the hotel does not offer, request "located in" link only if desired (Google support handles).
2. Google Hotels: confirm with OnRes whether free booking links are live; if not, ask whether OnRes can enable them; check that landing page is the production OnRes URL or a site page.
3. Expedia Partner Central (or through OnRes): correct amenities (meeting rooms, bar), description, name, and photo captions; confirm building descriptions.
4. Booking.com extranet: same check.
5. Tripadvisor: claim or create listing, add owner responses policy, correct address and website.
6. Yelp for Business: claim and verify.
7. Bing Places: claim or import from Google; confirm NAP.
8. Apple Business Connect: claim place card, add photos, confirm URL.
9. Richmond Chamber of Commerce and Point Richmond Business Association: join if wanted ($100/year PRBA).
10. OnRes admin: set production URL after DNS cutover; ask about GA cross-domain and confirmation tracking.
11. Google Search Console and Bing Webmaster Tools: verify domain property (DNS TXT), submit sitemap after robots change.
