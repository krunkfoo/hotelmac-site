# Post-launch monitoring: first 14 days

No traffic or ranking baselines are in the repo. Capture baselines from Search Console and GA4 BEFORE cutover (needs Raj); compare like-for-like periods after. Do not judge in the first 2 to 3 days: rankings and impressions commonly fluctuate after a host move.

## Accounts needed (not available to the build)
Google Search Console (owner/full), Bing Webmaster Tools, GA4, GTM `GTM-58499MVM`, Cloudflare (read), Render (logs).

## Day 0 (launch day)
- `curl -I` the 6 redirect and 404 checks in deployment-checklist section 3.6.
- Search Console: verify property, submit sitemap, URL Inspection on `/`, `/rooms/`, 1 room, 1 SEO page. Expect "URL is available to Google" and no "Blocked by noindex/robots.txt".
- Bing Webmaster: add, submit sitemap.
- GTM Preview on live site; confirm events. In GA4 Realtime, confirm `booking_click` arrives and carries `link_location`; `site_version = new-2026` on events.

## Daily, days 1 to 7
1. Search Console > Pages: watch Indexed count vs 31 submitted; look at "Not indexed" reasons. Red flags: "Excluded by noindex tag", "Blocked by robots.txt", "Page with redirect" for pages that should be indexed, "Not found (404)" for an old URL.
2. Search Console > Sitemaps: status Success, 31 discovered.
3. Search Console > Crawl stats (Settings): server errors and host status.
4. Render logs/metrics: 404 paths. Any repeated 404 that matches an old URL needs a redirect rule (edit `docs/migration/redirects.csv`, run tests, update dashboard rules).
5. Booking clicks: GA4 `booking_click` by `link_location` and by landing page vs the same days last year on the old site (old site had the same GTM container, so event names may differ; compare sessions and OnRes bookings from OnRes reports rather than event counts when they do not match). Check OnRes direct-booking count daily.
6. Calls/texts: `call_click`, `text_click`, `email_click` events, plus the phone system's own logs.

## Days 8 to 14
- Twice a week: Performance report, queries and pages, compared with the pre-launch export. Note, do not react to, small moves.
- Check Core Web Vitals report (appears after enough data) and Mobile Usability.
- Spot-check that Google's cached/indexed titles for the 22 old URLs are the new ones; search `site:www.thehotelmac.com`.
- Review backlink targets from the pre-launch export: each still resolves 200 or 301 to a relevant page.
- Bing: crawl errors and indexed count.
- Confirm Cloudflare managed robots.txt has not been re-enabled or prepended unexpectedly (if proxied).
- Decide on rolling back only against the criteria in rollback-plan.md.

## Alert thresholds (operational, not traffic targets)
- Any page in the sitemap not returning 200: fix same day.
- Indexed pages still 0 after 7 days: check robots/noindex/URL Inspection first.
- Booking engine link failure: rollback-plan.md immediately.
