# Content architecture proposal

Prepared 2027-01-01. The live preview has 31 URLs (sitemap): home, rooms, 15 room pages, about, restaurant, around-town, gallery, contact-directions, privacy, the building comparison page, and 7 SEO landing pages (Chevron, extended stay, Kaiser, group rooms, historic hotel, fireplace rooms, dog-friendly). This proposal adds few pages, consolidates the rest, and names pages not to build.

Review date convention: every page gets a "last reviewed" date visible in the repo and a next-review date. Seasonal facts (ferry schedule, attraction hours, closures) are reviewed every 90 days; policy facts (pets, parking, rates) on every owner change and at least every 180 days.

## Google's rules that constrain the architecture

Google's spam policies say doorway abuse includes "multiple domains or region- or city-targeted pages that funnel users to one page" and "substantially similar pages", and scaled content abuse includes "using generative AI or similar tools to create many pages without adding user value" (https://developers.google.com/search/docs/essentials/spam-policies). Every recommendation below is built to stay clearly outside both.

## Page plan

| # | Page | Status | Search intent served | Distinct visitor need | Verified-facts dependency (blocks publish until true) | Review date |
|---|---|---|---|---|---|---|
| 1 | Home `/` | Exists | Branded + "hotel Point Richmond" | Decide whether Hotel Mac fits; start booking | Address, phone, check-in times, 15 rooms: verified in README. "Free parking", Berkeley distance: not claimed | Quarterly |
| 2 | Rooms `/rooms/` + 15 room pages | Exist | Room choice by feature | Compare by building, sleeps, feature | Room facts carried from old site; outdoor space and shower wording VERIFY per REVIEW.md | On owner change |
| 3 | Three-building comparison ("Which building is mine?") | Partly exists (3D finder and map on contact and home) | "Hotel Mac Annex vs Carriage House", "where is my room" | Guests confused about three addresses; pre-arrival clarity | Building addresses, map placement (VERIFY per REVIEW.md) | Before peak season |
| 4 | BiancoVerde restaurant page `/restaurant/` and dining guide | Restaurant page exists; dining guide proposed as a section of the visitor guide, not a separate page | "Italian restaurant Point Richmond", "BiancoVerde" | Find the restaurant, know it is separate from the hotel | Restaurant is a separate business. No hours or menu on hotel site. Restaurant phone (510) 292-5991 per REVIEW.md | Each time restaurant contact changes |
| 5 | Point Richmond visitor guide | Proposed merge: extend `/around-town/` rather than creating a second page | "things to do in Point Richmond", "ferry", "Bay Trail" | Plan a stay: what to do, how to arrive without a car | Ferry about 35 minutes (https://sanfranciscobayferry.com/richmond-ferry-route); ship closure status (https://redoakvictory.us/about/ said closed through 2027-01-03); Rosie the Riveter visitor center address (https://www.nps.gov/rori/index.htm). Bay Trail access, BART and ferry connections still flagged VERIFY | 90 days |
| 6 | Romantic weekend guide | Proposed new page | "romantic weekend Point Richmond", "fireplace suite" | Couples choosing a room and evening plan | Fireplaces in 301, 302, 303, 307 confirmed working (REVIEW.md). Dining must point to BiancoVerde without claiming hours. Do not promise packages, flowers or anything not offered | 180 days |
| 7 | Extended-stay and corporate inquiry flow | Page exists; add an inquiry form or guided text/call flow | "extended stay Richmond CA", contractors | Crews and relocators need terms: weekly rate, kitchen, parking, invoicing | Weekly/monthly terms, housekeeping frequency, vehicle limits, laundry: all VERIFY. Publish none of them until owner supplies | On owner change |
| 8 | Events and group engine | Page exists (`/group-rooms-east-bay/`); add a simple "request a block" flow | "group rooms East Bay", wedding guest blocks | Coordinators need capacity, terms, contact | Maximum group size, buyout, deposit terms: VERIFY. No meeting space claimed | On owner change |
| 9 | Single regional guide: "Where to stay in the East Bay and Bay Area" | Proposed new page | Tier 2 and Tier 3 regional queries ("independent hotel East Bay", "weekend getaway Bay Area") | A traveler choosing between Berkeley, Oakland, Marin, and Richmond for a quieter alternative | Any "near X" statement needs a sourced drive time from a live mapping tool; none exists now. Until then the guide describes Point Richmond and its access (ferry, bridge) without distances to Berkeley or Marin | 90 days |
| 10 | Dog-friendly `/dog-friendly-hotel-point-richmond/` | Exists | "dog friendly hotel Point Richmond" | Owner of a dog needs policy | Fee, size, breed, service-animal policy: VERIFY | On owner change |
| 11 | Chevron, Kaiser, historic, fireplace pages | Exist | Industrial, hospital, historic, fireplace | Each a distinct visitor type | Drive times, gates, facility names missing; remain VERIFY | On owner change |

## Consolidate, do not multiply

- One regional guide instead of pages for El Cerrito, Albany, Kensington, San Pablo, El Sobrante, Pinole, Hercules, Rodeo, Crockett, Emeryville, Oakland, San Rafael, Marin, Larkspur, Corte Madera, Mill Valley, Sausalito, Vallejo, Martinez, Benicia, Concord, Walnut Creek.
- One visitor guide (expanding Around Town) instead of separate pages for Rosie the Riveter, Red Oak Victory, Ferry Point, Richmond Ferry, BART, Amtrak, Bay Trail. Use sections with anchor links.
- One industrial/corporate hub inside the Chevron page with a Port of Richmond section.

## Flagged as doorway or scaled-content risk: recommend against

1. City pages such as "Hotel in El Cerrito", "Hotel in Pinole", "Hotel in Sausalito" that repeat the same template with the town swapped. The hotel is not in those towns; these would funnel to one destination. Keyword map marks them "no page, do not build".
2. "Hotel near [attraction]" page factories for every attraction, restaurant or school. Only build where a distinct fact set exists and a visitor would otherwise lack it.
3. Mass-generated AI articles (for example "25 things to do in Richmond" repeated weekly). Google lists this pattern explicitly. Any guide must be written from verified facts and updated by a person.
4. Any page that states "in Berkeley", "steps from UC Berkeley", or a drive time not taken from a live mapping tool.
5. A page for "hotel near Alta Bates" or "Doctors Medical Center" with no sourced distance or connection.
6. Event-date pages generated for every graduation or game week with no real availability or rates.
7. Duplicate landing pages with slightly different URLs for the same query (for example /extended-stay/ and /extended-stay-richmond-ca/).
8. Hosting BiancoVerde's menu or hours on the hotel site.

## Free tools (ranked by value vs effort)

Value = likely usefulness to the visitor and support for bookings; effort = build and maintenance cost. Value claims here are judgement, not measured results. Measured value: **unknown, needs analytics data after launch**.

| Rank | Tool | Value | Effort | Dependency |
|---|---|---|---|---|
| 1 | "Which building is my room?" finder (exists) | High (reduces arrival confusion) | Done | Map placement VERIFY |
| 2 | Date-to-OnRes handoff (pass dates) | High | Low, but blocked | OnRes date parameter names unknown |
| 3 | Group/crew inquiry form | Medium | Low | Where inquiries route (email/text) |
| 4 | Around-town planner (exists) | Medium | Done | Seasonal schedule checks each quarter |
| 5 | Printable arrival checklist (PDF) | Medium | Low | Parking, key-code, check-in facts |
| 6 | Distance or drive-time calculator | Medium | Medium, and risky | Requires a mapping API, terms, and live data; avoid static claims |
| 7 | Rate or price estimator | Low | High | Rates are not exposed; prices would be wrong. Do not build |
| 8 | "Ask us" chatbot | Low to unknown | High | Accuracy risk vs VERIFY items. Do not build before facts are confirmed |

## Order of work

1. Confirm the VERIFY items that gate pages 7, 8, 10, 11 (owner).
2. Publish pages 6 and 9 only after their fact dependencies are met.
3. Re-run the keyword map against Search Console data after 8 weeks; any "unknown volume" becomes real data.
