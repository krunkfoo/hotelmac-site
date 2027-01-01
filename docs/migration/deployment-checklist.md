# Deployment checklist: thehotelmac.com cutover to Render

Status: PLAN ONLY. Nothing here has been run. No DNS, Render or account setting has been changed.
Owner of the go decision: Raj. DNS at Cloudflare; Steve at OnRes changes the records (or gives Raj access).

> Old-site statuses in `url-inventory.csv` and `redirects.csv` ("observed 200/301/404") came from the migration agent's fetches. `docs/content/sources.md` notes the old site was unreachable from some environments, so re-verify every status with `curl -I <old URL>` before launch and correct the CSVs (and the redirect rules) where they differ.

## 0. Facts this plan rests on
- Preview service: Render static site `hotelmac-site-preview`, branch `main`, publish path `site/`, build command `echo static`.
- `site/` is committed and preview-safe (noindex on every page, `robots.txt` = `Disallow: /`). It must stay that way.
- Production is built by `SITE_ENV=production python3 build/postprocess.py`, which writes `dist-production/` (no noindex, permissive robots, production sitemap, self-referencing www canonicals, noindex 404).
- Old site: static mirror behind Cloudflare, origin A record `162.244.239.223` (per OnRes). Old robots.txt is Cloudflare-managed and allows search.
- Render redirect rules are not applied where a file exists at the path, so `/index.html` style duplicates cannot be 301'd on Render (see redirects.csv). Canonicals cover them.
- Render redirects non-www/www and HTTP to HTTPS automatically once both domains are added to the service.

## 1. Before launch (no customer impact)
1. Raj: export from Google Search Console (Pages > Indexed; Performance > Pages, 16 months) and Links (top linked pages). Also Bing Webmaster if verified. Diff against `url-inventory.csv`; add rules for any indexed or linked URL not listed. NOT AVAILABLE to the build; needs Raj.
2. Resolve the VERIFY items in `REVIEW.md` that Raj wants fixed before go-live (content workstream).
3. Run `python3 tests/test_migration.py` and `python3 build/check.py` on the release commit. All green.
4. Confirm booking links still open `https://www.onressystems.com/reservations/?property=The-Hotel-Mac` and GTM `GTM-58499MVM` loads (GTM Preview).
5. Decide the preview question (section 6) and record the decision.
6. Steve (OnRes) or Raj: export the full current Cloudflare DNS zone (screenshot or BIND export) and save it. It is the rollback source of truth.

## 2. Render settings that must change at cutover (do not change before)
| Setting | Preview (today) | Production |
|---|---|---|
| Build command | `echo static` | `SITE_ENV=production python3 build/postprocess.py` |
| Publish directory | `site` | `dist-production` |
| Environment variable | none | `SITE_ENV=production` (the command sets it inline; the variable is a second guard) |
| Redirect rules | none | paste `docs/migration/render-routes.yaml` (enabled rules only) in Dashboard > Redirects/Rewrites, or under the service in `render.yaml` |
| Custom domains | none | `www.thehotelmac.com` (add first, primary) and `thehotelmac.com` |
Do NOT add an `X-Robots-Tag: noindex` header to the service: it would ship to production.
Render's Python is available at build time on static sites; if the build fails, fall back to committing `dist-production/` and setting only the publish path (remove it from `.gitignore` in that case).

## 3. Cutover (pick a low-traffic hour, TTL lowered first)
1. Lower TTL to 300 s on the apex and www records at least 24 h before (Cloudflare "Auto" is 300 s; confirm).
2. Apply the settings in section 2 and deploy. Open the `*.onrender.com` URL and confirm: view-source has no `noindex`, `/robots.txt` says `Allow: /`, `/sitemap.xml` lists www URLs, `/page/2/` redirects to `/`.
3. In Render, add custom domain `www.thehotelmac.com`, then `thehotelmac.com`. Render shows the DNS target (`<service>.onrender.com`); copy it from the dashboard, do not guess.
4. Steve changes exactly two records in Cloudflare DNS for thehotelmac.com:
   - `www`: CNAME to `<service>.onrender.com`, proxy status DNS only (grey cloud).
   - `@` (apex): CNAME to `<service>.onrender.com` (Cloudflare flattens it), DNS only (grey cloud).
   Remove the old A record(s) for `@` and `www` (old origin `162.244.239.223`) and any AAAA records for those two names (Render has no IPv6).
   Leave every other record untouched: MX, SPF/DKIM/DMARC TXT, autodiscover, `_domainkey`, OTA/channel-manager and any other subdomain records.
5. In Render click Verify on both domains; wait for certificates to show issued. Do not proxy (orange cloud) until certs are valid; afterwards stay DNS only for the first 2 weeks so failures are unambiguous. If proxied later, set SSL/TLS mode to Full, and check Cloudflare's managed robots.txt does not prepend blocks you do not want.
6. Smoke test (curl -I from a terminal, should be one hop each):
   - `http://thehotelmac.com/` -> `https://www.thehotelmac.com/` 
   - `https://thehotelmac.com/rooms/` -> `https://www.thehotelmac.com/rooms/`
   - `https://www.thehotelmac.com/page/2/` -> `/`
   - `https://www.thehotelmac.com/nope/` -> 404 with noindex page
   - 15 room pages, 7 SEO pages, `/robots.txt`, `/sitemap.xml` return 200.
   - Click Check availability on desktop and mobile; confirm OnRes opens.
7. GTM Preview on the live domain: `site_version = new-2026`, `booking_click`, `call_click`, `text_click`, `email_click` fire.

## 4. After DNS is live (same day)
1. Search Console: add/verify the `www` property (or Domain property via DNS TXT, which Steve adds without touching other records). Submit `https://www.thehotelmac.com/sitemap.xml`. Inspect `/`, `/rooms/`, one room page, one SEO page with URL Inspection and Request Indexing.
2. Bing Webmaster Tools: import from Search Console or add site, submit sitemap.
3. Tell Steve/OnRes the domain moved, in case any OnRes-hosted link, widget or email template points at the old site.
4. Follow `post-launch-monitoring.md`.

## 5. Go / no-go gates
Do not cut over unless: tests green, production build has no noindex, booking links verified, Search Console export reviewed, rollback doc read by whoever has Cloudflare access.

## 6. Decision for Raj: preview URL after cutover
Using the same Render service for production means the `*.onrender.com` address will also serve the indexable production build (duplicate content; canonicals point at www, which limits the risk). Options: (a) accept, (b) keep `hotelmac-site-preview` as preview and create a second service for production (cleanest, recommended), (c) later remove the onrender hostname if Render allows. Not decided here.
