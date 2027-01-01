# Content sources

Facts on the site come from the repo (build/SPEC.md, REVIEW.md, build/build.py room records), the owner's records, and the sources below. Retrieved 2027-01-01.

## Distances on landing pages

NOTE (removed): the distance sentences ('about 0.2 miles' on /hotel-near-chevron-richmond/ and 'about 1.4 miles' on /hotel-near-kaiser-richmond/) were removed from the pages pending owner confirmation. The figures below are kept only as research notes and must not be published until the owner confirms a source (and whether to state straight-line distance or drive time).

Straight-line distances (haversine, rounded) between U.S. Census geocoded address points. They are not driving distances or drive times.

- Hotel: 10 Cottage Ave, Point Richmond, CA 94801. U.S. Census Geocoder (Public_AR_Current benchmark): x -122.384811501605, y 37.92725574139. https://geocoding.geo.census.gov/geocoder/locations/onelineaddress?address=10+Cottage+Ave%2C+Point+Richmond%2C+CA+94801&benchmark=Public_AR_Current&format=json
- Chevron Richmond: 841 Chevron Way, Richmond, CA 94801, as listed on Chevron's Richmond contact page (https://richmond.chevron.com/contact; the page does not label it explicitly as the refinery gate). Census point: x -122.386628214289, y 37.929525825296. Straight-line distance from the hotel: about 0.19 mi, stated on /hotel-near-chevron-richmond/ as "about 0.2 miles".
- Kaiser Permanente Richmond Medical Center: 901 Nevin Ave, Richmond, CA 94801, per https://healthy.kaiserpermanente.org/northern-california/facilities/richmond-medical-center-100336. Census point: x -122.361361096275, y 37.936873711259. Straight-line distance: about 1.44 mi, stated as "about 1.4 miles".

## Structured data

- `geo` on the Hotel block: the Census point above rounded to 4 decimals (37.9273, -122.3848). It is a geocoded address point, not a surveyed entrance.
- `hasMap`: Google Maps search URL already used on the site.
- `sameAs` is intentionally omitted: no Google, Yelp, Tripadvisor or Facebook profile URL could be confirmed as the hotel's own from an authoritative source (the old site thehotelmac.com was not reachable from the build environment; third-party listings such as Expedia and MapQuest are not the hotel's profiles).
- Restaurant entity: name BiancoVerde, URL https://www.biancoverdehotelmac.com/ and phone (510) 292-5991 exactly as already on /restaurant/. No address, hours, cuisine, ratings or menu are marked up.

## Booking engine

https://www.onressystems.com/reservations/?property=The-Hotel-Mac was fetched on 2027-01-01. Its only visible URL parameter is `property`; the form labels (Adults, Children, Youth, Senior, Check-In, Check-Out, Promotional Code) do not expose field names. No date parameters are documented, so none are used.

## Other

- https://www.pointrichmond.com/ loads over https (canonical and assets are https); links now use https.
- Room-copy differences (302/303, 304/305, 202/203) use details already in this repo's photo descriptions (ALT text in build/build.py). They are flagged for owner confirmation.
