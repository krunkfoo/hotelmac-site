# REVIEW: items for the owner before launch

Generated with the site build. Everything below is something the build could not confirm, rewrote, or skipped.

## 1. VERIFY items (also marked as `<!-- VERIFY: ... -->` in the HTML)

- `Site-wide`: "Free parking" appears in room facts (old site). Owner confirmed: gated guest lot at 21 Washington Ave plus plenty of street parking. Confirm whether the lot is free.
- `Site-wide`: Business, nonprofit and group rates are "available on request" with no codes or percentages, per spec. The old site's promo-code field is not carried over.
- `/`: OnRes date/guest URL parameter names are not documented on the public booking page (only ?property= is visible), so the homepage has a plain Check availability button to the unchanged URL instead of a date picker. If OnRes confirms the parameter names in writing, a date picker can be restored.
- `/`: Before publishing each guest review, owner confirms it is current and its platform terms allow display here.
- `/contact-directions/`: 3D building finder: guest entry at 10 Cottage Ave confirmed by owner (Dec 17 2026). Building footprints, heights and the exact dot position are approximate, traced from a 2024 aerial by the ChatGPT prototype.
- `/contact-directions/`: Illustrated map: exact positions of Annex and Carriage House on the Washington/Railroad block (Carriage House, 30, drawn slightly north of the Annex, 36). Drawn from a satellite view; check the placement.
- `/contact-directions/`: Illustrated map: exact position of the gated guest lot at 21 Washington Ave on the Washington side of the Annex / Carriage House block. Check the placement.
- `/accommodation/the-bellows-suite/`: "Free parking" is carried over from the old site. Confirm guests still park free in the gated lot.
- `/accommodation/annex-one/`: Annex 201: old site says both "Outdoor Patio" and "Rooftop Deck", and lists both a glass/oversized shower and a full bath with tub. Outdoor space and bathroom details left out of the copy until confirmed.
- `/accommodation/annex-two/`: Annex 202: the old rooms page says "oversized shower", the room page says "glass shower". Used "glass shower"; confirm.
- `/accommodation/annex-three/`: Annex 203: same shower wording conflict as Annex 202 (oversized vs glass). Used "glass shower"; confirm.
- `/accommodation/the-carriage-house-101/`: Carriage House rooms: kitchenware and kitchen are carried over from the old site; confirm still accurate.
- `/accommodation/the-carriage-house-102/`: Carriage House 102: old site shows both "Outdoor Patio" and "Rooftop Deck" on some Carriage House rooms; outdoor space left out of the copy. Also confirm ADA features beyond the accessible shower with bench, and service-animal wording (old site: ADA/Service Pet compliant room).
- `/accommodation/carriage-house-103/`: Carriage House 103: old site lists both "Outdoor Patio" and "Rooftop Deck"; outdoor space left out of the copy until confirmed.
- `/accommodation/carriage-house-105/`: Carriage House 105: old site lists both "Outdoor Patio" and "Rooftop Deck"; outdoor space left out of the copy until confirmed.
- `/about/`: National Register of Historic Places listing: the owner has not confirmed it. Wording is carried over from the old site; confirm the listing (and exact name) before launch.
- `/about/`: About page history is carried over from the old site (dates, names, Duncan Hines). Confirm it is still the story the owner wants told, and add current ownership/renovation history if desired.
- `/restaurant/`: Confirm the BiancoVerde website URL (https://www.biancoverdehotelmac.com/ came from the old site) and whether to link it. Hours and menu intentionally not stated.
- `/around-town/`: Around Town planner: verify place schedules each season (data array in build.py).
- `/around-town/`: Place cards are text-only: no hotel-owned or Wikimedia Commons (public domain / CC BY / CC BY-SA) photos of these places were available to the build. Supply owned photos or licensed Commons files with credits to add them.
- `/around-town/`: Owner's 3-business local perk pilot can be added as a 'Hotel Mac guest perks' filter.
- `/around-town/`: Confirm the nearest Bay Trail access point and route before adding directions.
- `/around-town/`: Confirm BART station, connection options, and current ferry service before adding travel advice.
- `/around-town/`: Confirm travel routes and times for Chevron, Kaiser, Berkeley, and San Francisco before giving directions or distances.
- `/gallery/`: Gallery uses only photos that existed in the crawl. Several newer/larger room photos referenced by the old gallery were not in the crawl.
- `/contact-directions/`: Directions (from Oakland and Marin) are carried over from the old site. Re-drive or check against current maps before launch; add directions from SF and from the south if wanted.
- `/hotel-near-chevron-richmond/`: Distance/drive time from the hotel to the Chevron Richmond refinery (and which gate) is awaiting an owner-confirmed source. Not stated; left out.
- `/hotel-near-chevron-richmond/`: Confirm whether work trucks, vans or trailers fit in the gated lot, any height/length limits, and how many vehicles per room.
- `/hotel-near-chevron-richmond/`: Chevron drive time and gate not stated; owner to supply.
- `/hotel-near-chevron-richmond/`: Gated lot vehicle size limits (work trucks/trailers) not stated.
- `/hotel-near-chevron-richmond/`: Confirm weekly rate availability, minimum stay and housekeeping frequency for long stays before quoting on the site.
- `/hotel-near-chevron-richmond/`: Confirm whether crews arriving late/after hours can self check-in (page only says arrival details are sent on the day of arrival).
- `/extended-stay-richmond-ca/`: Confirm the Historic rooms and Annex 202/203 have no kitchen beyond a mini-fridge (old site lists mini-fridge/Keurig only).
- `/extended-stay-richmond-ca/`: Weekly/monthly rate structure, minimum stay and deposit terms.
- `/extended-stay-richmond-ca/`: Housekeeping frequency and linen change for long stays; laundry access (not stated on the old site).
- `/extended-stay-richmond-ca/`: Whether utilities/Wi-Fi are included in long-stay quotes (Wi-Fi listed as a room feature).
- `/extended-stay-richmond-ca/`: Any local lodging-tax rules that change after 30 days, if the owner wants to mention them.
- `/hotel-near-kaiser-richmond/`: Distance/drive time to Kaiser Permanente Richmond Medical Center is awaiting an owner-confirmed source; also confirm the facility name. Not stated; left out.
- `/hotel-near-kaiser-richmond/`: Distance/drive time to Kaiser Richmond Medical Center, and the exact facility name to reference.
- `/hotel-near-kaiser-richmond/`: Whether the hotel offers any hospital-visitor or medical-stay rate (none stated; no rate mentioned on the page).
- `/hotel-near-kaiser-richmond/`: Which rooms are furthest from the rail line, if the owner wants to recommend quieter rooms (not stated; page only says to call).
- `/hotel-near-kaiser-richmond/`: Shuttle/transit options to the hospital, if any.
- `/group-rooms-east-bay/`: Maximum group size / whether the hotel can be booked in full, and any buyout rate. Not stated; left out.
- `/group-rooms-east-bay/`: Meeting space: none is mentioned on the old site, so no meeting room is claimed. Owner to confirm whether any space can be used for sessions.
- `/group-rooms-east-bay/`: Full-hotel buyout availability and rate.
- `/group-rooms-east-bay/`: Cancellation/deposit terms for group blocks.
- `/group-rooms-east-bay/`: Whether the restaurant takes group bookings (page only gives its phone).
- `/historic-hotel-point-richmond/`: National Register of Historic Places listing: the owner has not confirmed it. Wording is carried over from the old site; confirm before launch.
- `/historic-hotel-point-richmond/`: Any additional history (current ownership, renovation dates, National Register listing details) the owner wants stated.
- `/historic-hotel-point-richmond/`: Whether the building has any accessibility limits beyond the elevator (not stated).
- `/fireplace-rooms-bay-area/`: Fireplace type (gas/wood) and any rules for guests.
- `/dog-friendly-hotel-point-richmond/`: Pet fee amount, maximum number/size of dogs, breed restrictions, whether dogs may be left alone in rooms, and the service-animal policy. Only "dogs allowed in Carriage House only, a pet fee applies" is confirmed.
- `/dog-friendly-hotel-point-richmond/`: Pet fee amount and whether it is per night or per stay.
- `/dog-friendly-hotel-point-richmond/`: Number/size/breed limits for dogs.
- `/dog-friendly-hotel-point-richmond/`: Service animal policy wording (old site says room 102 is "ADA/Service Pet compliant").
- `/dog-friendly-hotel-point-richmond/`: Nearby dog walking spots (nothing stated; none added).
- `/historic-hotel-vs-carriage-house-vs-annex/`: Elevator: only the Historic Hotel building is stated to have one. Confirm whether the Annex and Carriage House have elevators or step-free access beyond room 102.
- `/historic-hotel-vs-carriage-house-vs-annex/`: Kitchens: Historic rooms list only a mini-fridge and Keurig (plus a microwave in some). Confirm nothing else is provided.

## 1b. Privacy page

- `/privacy/` is a plain-language draft. Owner/counsel should review it before launch, especially the California opt-out wording, and update it when the Meta Pixel ID is switched on.

## 2. Copy rewritten from the old site

- Privacy page (/privacy/) is new and written in plain language from how the site is built (Google Tag Manager / Google Analytics, optional Meta Pixel). Not legal advice.
- About: history text lightly edited from the old About page. Dropped the sentences about the restaurant having "new owners" and its "seasonal menus / full bar" (restaurant is now a separate business; spec says no menu claims). Kept the 1911, McAfee, Duncan Hines, 1971 fire and 1978 reopening history as stated.
- Restaurant: old page text (re-open announcement, "fine Italian cuisine", changing menu) replaced with a short neutral intro. No hours or menu stated. Old phone (510) 374-6511 replaced with (510) 292-5991. Old restaurant address (50 Washington Avenue) not used.
- Around Town: the old page had one sentence and a link to pointrichmond.com. The page now has an interactive "What's on during your stay" planner (data in PLACES in build.py, owner-approved facts only) above the short old text.
- Contact & Directions: directions from Oakland and Marin kept from the old site (lightly reworded); email and phone corrected per owner facts; old restaurant phone removed; FAQ is new and uses only owner facts.
- Room descriptions: lightly reworded from the old room pages (facts unchanged, "Please note: located in a building adjacent" replaced with the building and address from the owner facts). Room facts lists are taken from each old page's "Room Facilities" and description.
- Old homepage and Rooms-page text is not reused as-is; cards use the old room summaries, shortened.
- Homepage hero now leads with Point Richmond, room choice, gated parking, and self check-in; all are existing site facts.
- Room filters and badges are derived from the existing room records. The Long stay / desk badge requires an explicit desk or extended-stay description.
- Room descriptions: lightly reworded from the old room pages (facts unchanged, "Please note: located in a building adjacent" replaced with the building and address from the owner facts). Room facts lists are taken from each old page's "Room Facilities" and description.
- Old homepage and Rooms-page text is not reused as-is; cards use the old room summaries, shortened.

## Mobile pass

- Header menu has a viewport-height scroll area on narrow screens. Room filters wrap and the complete card list remains available without JavaScript. The illustrated map scrolls horizontally at small widths so its labels stay readable. The sticky CTA has extra page clearance above the safe area.
- The homepage has a plain Check availability button to the unchanged OnRes URL. OnRes date parameter names are not documented publicly, so the date picker was removed rather than guessed.
- A visual browser pass and screenshots remain pending: the local browser access host was unavailable in this environment. CSS and generated markup were checked locally.


## 3. Photos: ownership and quality

- Restaurant photos: owner wants new photos; add current BiancoVerde photos once supplied (with the tenant's permission). The 2017 bar/restaurant photos are no longer used and were removed from `images/`.
- The Hotel Mac exterior/sign photos and room photos look like the hotel's own professional shots; no stock-looking images were found. Ownership was not verifiable from the crawl.
- Low-resolution photos: fixed. Full-size originals were fetched from the live site on 2026-11-30.
- Alt text was written from what each photo appears to show; please skim for accuracy. Room numbers (Bellows 301, HMS Wanderer 302, Country Garden 303, Coventry 304, Highcliff 305, Raffles 306, Tally Ho 307) were confirmed by the owner by the fireplace match. All four fireplaces (301, 302, 303, 307) work, confirmed by the owner. There is no Carriage House discount for stays of five nights or more (owner confirmed); none appears on the site.

## 4. Skipped or not done

- `/page/2/` and `/page/3/` (blog pagination on the old site) not rebuilt, per spec.
- The homepage date picker was replaced by a Check availability button (OnRes date/guest parameter names are not publicly documented). Guests choose dates in OnRes.
- The guest proof section reads `build/reviews.json` and stays hidden while it is empty. No review text has been added.
- No embedded Google Map (speed); a "Open in Google Maps" link is used and a schematic SVG shows the three buildings.
- No ratings, reviews or awards in the current site, and no rates are stated. Distances and drive times are not stated anywhere: the straight-line distance sentences on the Chevron and Kaiser pages were removed until the owner confirms a source (see `docs/content/sources.md`).
- Old restaurant phone (510) 374-6511, restaurant address (50 Washington Avenue) and the old email-protection markup were not used. The old Contact page also listed hotel phone 510-253-5088 (kept) and email (replaced with info@thehotelmac.com).
- Old site slider, WooCommerce, WordPress scripts, shortcodes and tracking were not carried over, except GTM-58499MVM.
- Redirects: see `docs/migration/redirects.csv` (and `render-routes.yaml`). Enabled 301s: `/page/2/` and `/page/3/` to `/`, and `/accommodation/` to `/rooms/`. No-slash variants are `verify-on-render`; `/index.html` duplicates cannot be enforced on Render (canonicals cover them); HTTP/HTTPS and apex/www are handled by Render. Re-verify old-site statuses with `curl -I` before launch.
