# Remaining gaps: what is not known or not done

An honest list as of 2027-01-01. Nothing here has been deployed or changed.

## Not done (by design)

- No listing, account, DNS, robots.txt, site file or OnRes setting was changed.
- No outreach was sent. All 111 rows in `backlink-prospects.csv` are "not sent".
- The AI discovery panel was **not run**. There are no baseline results.

## Not known (needs access, a tool, or the owner)

1. **Search performance**: impressions, rankings, queries, traffic, conversions for any page, for Hotel Mac or competitors. Needs Search Console, Bing Webmaster Tools, GA4, or a keyword/rank tool. All keyword volumes in `keyword-map.csv` read "unknown".
2. **Google Business Profile, Google Hotels, Bing Places, Apple, Yelp, Tripadvisor, Booking.com state**: none could be read with our tools (robots block, JavaScript walls, no account). Their claim status, duplicates and accuracy are unknown.
3. **Whether OnRes has Hotel Mac live on Google free booking links**: unknown. OnRes's marketing page lists Google Hotel Ads as a direct connection; Google's partner directory was only partly read; OnRes's help centre is behind a login.
4. **Whether OnRes allows GA4 tagging, UTM storage or a confirmation event** on its booking engine: unknown.
5. **Cloudflare configuration**: reported by Raj that AI crawlers are blocked; exact settings unknown.
6. **Current ferry, BART, Amtrak connections and Bay Trail access**: only the ferry route page was read (about 35 minutes, daily; no stops or address shown). BART and Amtrak facts were not retrieved.
7. **Drive times** from Hotel Mac to Berkeley, UC Berkeley campus, Marina Bay, the ferry terminal, Rosie the Riveter park, Chevron, Kaiser, San Rafael: none sourced. An aggregator snippet (hotels.com) says "about 15 minutes' drive from the bay and UC Berkeley"; it is unsourced and not used.
8. **Competitor facts for seven rows** (ESA Hilltop, TownePlace Suites San Pablo, Claremont, Hilton Garden Inn Emeryville, Lodge at Tiburon, Best Western Corte Madera, Holiday Inn Express Mill Valley) are from aggregator lists only; amenities and policies are unknown. Several rating numbers come from aggregator pages via a summarising fetch tool and could differ on the live page.
9. **Historic status**: Hotel Mac's National Register listing (Wikipedia: 1979, contributing property in the Point Richmond Historic District) is unconfirmed by the owner. The Wikipedia room count (10) conflicts with the site (15).
10. **Owner VERIFY items** from REVIEW.md remain open: free parking, pet fee and limits, kitchen features per room, weekly and monthly terms, group size and buyout, meeting space, fireplace type, Carriage House outdoor space, shower wording, accessibility beyond room 102.
11. **Restaurant**: BiancoVerde's hours, menu, phone and ownership are its own business. The hotel site states only the phone (510) 292-5991 and the separate-business relationship.
12. **Red Oak Victory status**: the ship's About page said it was closed through 2027-01-03 because of a port power outage; status after that is unknown.
13. **Membership status** in Richmond Chamber and PRBA: unknown.
14. **Privacy and consent**: the privacy page is a draft; whether a consent banner is needed is a legal question not answered here.
15. **Backlink prospects**: 111 rows, of which many URLs were seen only in search results or are domains whose exact page was not verified (the `url_verification` column says which). Contact emails are limited to addresses published on fetched pages. Confidence values are judgement, not measured response rates.
16. **Old-site redirects**: the README mentions blog pagination and possible other old WordPress URLs. Full redirect coverage cannot be confirmed without the Search Console export (roadmap item 6).
17. **Whether the aggregator "Concord" URL paths** for Hotel Mac indicate an Expedia regional-label quirk or a true duplicate listing: unconfirmed.

## Risks to watch

- Publishing "near Berkeley" or any drive-time claim without a source.
- Printing "free parking" or kitchen claims before confirmation.
- Going live with noindex/robots block-all from the preview, or leaving Cloudflare AI-crawler blocks on.
- Treating `booking_click` as a reservation.
- Building thin city pages.
