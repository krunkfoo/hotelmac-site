# 30/60/90 day roadmap

Prepared 2027-01-01. Day 0 = the date Raj approves this plan. Each item has an owner (proposed), dependencies, and one status tag:

- **Implemented and tested**
- **Implemented but awaiting verification**
- **Blocked by missing access**
- **Awaiting business approval**
- **Proposed future work**

No item below is tagged "Implemented and tested" by this workstream: this workstream produced research and plans only, nothing was deployed. Where the site repo already contains an implementation (tracking events, schema, sitemap), its test status is "awaiting verification" because the README says GTM Preview and booking-link checks are still pending.

## Days 0 to 30: launch safety and foundation

| # | Item | Owner | Depends on | Status |
|---|---|---|---|---|
| 1 | Confirm VERIFY items gating pages (parking free?, pet fee, weekly terms, Chevron/Kaiser drive times) | Raj / hotel manager | Owner time | Awaiting business approval |
| 2 | Decide crawler policy (allow search bots; training bots optional) per crawler-access.md | Raj | Owner decision | Awaiting business approval |
| 3 | Remove preview noindex and block-all robots.txt in production (README step 2) | Site developer | Item 2; host cutover | Implemented but awaiting verification (script exists; production effect not verified) |
| 4 | Check Cloudflare bot rules on thehotelmac.com; open them for the chosen crawlers | Whoever controls Cloudflare | Cloudflare access; item 2 | Blocked by missing access |
| 5 | DNS cutover, HTTPS check (README step 3) | Raj / DNS holder | Redirect map complete; Render domain verification | Blocked by missing access |
| 6 | Export indexed URLs/backlinks from Search Console and complete the 301 map (README step 4) | Site developer | Search Console access | Blocked by missing access |
| 7 | GTM Preview test: container loads, site_version set, booking_click, call_click, text_click, email_click fire (README step 5) | Site developer | Preview site access | Implemented but awaiting verification |
| 8 | Verify booking links open OnRes with UTMs preserved | Site developer | OnRes URL | Implemented but awaiting verification |
| 9 | Verify Search Console Domain property and submit sitemap | Raj / SEO operator | DNS TXT access | Blocked by missing access |
| 10 | Bing Webmaster Tools verify and submit sitemap | SEO operator | Bing account | Blocked by missing access |
| 11 | Claim/verify Google Business Profile, Bing Places, Apple Business Connect; fix name and locality | Raj | Account access; locality decision | Blocked by missing access |
| 12 | Ask OnRes about Google free booking links, GA tagging, UTM storage, date parameters | Raj | OnRes support call | Awaiting business approval |
| 13 | Correct Expedia amenities (meeting rooms, bar) and name variants | Raj via channel manager | OnRes/Expedia access | Blocked by missing access |
| 14 | Run AI panel baseline (pre-launch) | Operator | measurement-protocol.md | Awaiting business approval |

## Days 31 to 60: content and listings

| # | Item | Owner | Depends on | Status |
|---|---|---|---|---|
| 15 | Expand Around Town into visitor guide with sourced ferry, attraction, Bay Trail facts | Content writer | Items 1, 5; source checks | Proposed future work |
| 16 | Publish romantic weekend guide and regional guide | Content writer | Fact gates; drive times sourced | Proposed future work |
| 17 | Build inquiry flows (crew, group) | Site developer | Owner answers on terms; routing | Proposed future work |
| 18 | First outreach wave: PRBA, Richmond Chamber, PointRichmond.com edit, Masquers, BiancoVerde link swap | Raj (approves each message) | outreach-templates.md; approval | Awaiting business approval |
| 19 | Pet directories and Historic Hotels eligibility check | Raj | Pet fee confirmed; NRHP status confirmed | Awaiting business approval |
| 20 | Re-run AI panel at launch + 2 weeks | Operator | Launch | Proposed future work |
| 21 | First Search Console and GA4 report (dashboard spec) | Operator | Items 5, 9 | Proposed future work |

## Days 61 to 90: measure and refine

| # | Item | Owner | Depends on | Status |
|---|---|---|---|---|
| 22 | Re-rank keyword map with real Search Console data; cut targets with zero impressions | Operator | 8+ weeks of data | Proposed future work |
| 23 | Second outreach wave, based on what replied | Raj | First wave results | Proposed future work |
| 24 | OnRes cross-domain tracking or confirmation import, if OnRes supports it | Site developer + OnRes | Item 12 | Blocked by missing information |
| 25 | Replace low-resolution or missing photos; owned/licensed photos for Around Town | Raj | Photography | Awaiting business approval |
| 26 | Review listings for duplicate pages (Google, Tripadvisor, Yelp, Booking.com) | Raj | Account access | Blocked by missing access |
| 27 | Review cadence set: quarterly fact review, monthly AI panel | Operator | Calendar | Proposed future work |

## Dependencies in short

Owner decisions (items 1, 2, 12) gate content and crawler changes. DNS, Search Console, Cloudflare, listing and OnRes accounts gate items 3 to 13, 24 and 26. Nothing in this roadmap should be executed without the listed approval.
