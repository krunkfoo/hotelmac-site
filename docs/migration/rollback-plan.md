# Rollback plan

Trigger any time in the first 14 days if: booking links broken, site down or certificate errors, a key page 404s, or Search Console shows `Excluded by noindex` on pages that should be indexed.
Because DNS is the only thing that moves traffic, rollback is a DNS change. Target time to restore: TTL (300 s) plus propagation, usually under 15 minutes.

## Before launch (required)
- Saved export of the full Cloudflare zone from before cutover.
- Old origin: A record `162.244.239.223` (per OnRes; confirm against the saved zone export, including whether `www` was an A record or a CNAME to the apex).
- Steve at OnRes (or Raj) has Cloudflare access on the day, and confirms the old origin still serves the old site while the new site is live. Keep the old hosting paid and untouched for at least 30 days.
- TTL already at 300 s.

## Fast rollback (DNS)
1. In Cloudflare DNS for thehotelmac.com:
   - Delete the `@` and `www` CNAMEs that point to `<service>.onrender.com`.
   - Re-create the records exactly as in the saved export. Expected shape: `@` A `162.244.239.223`, and `www` as it was (A to the same IP, or CNAME to `@`), with the same proxy status as in the export.
   - Do not touch MX/TXT/email/OTA records.
2. Verify: `curl -I https://www.thehotelmac.com/` shows the old site (old pages include the "Hotel Mac | Historic Hotel in Point Richmond, CA" title and the old robots.txt with Cloudflare content signals).
3. In Render, leave the service running (do not delete the custom domains yet); removing them is optional later cleanup.
4. Search Console: if Google already crawled the new site, URLs are unchanged for the 22 old paths, so no removal request is needed. Remove the submitted sitemap only if it lists URLs that now 404 on the old site (the 8 new pages would 404 on the old origin).

## Partial rollbacks (no DNS change)
- Wrong robots or noindex in production: fix by redeploying with `SITE_ENV=production`; verify `view-source` and `/robots.txt`; in Search Console use Validate Fix. Do not revert DNS for this alone.
- A bad redirect rule: delete that rule in the Render dashboard (takes effect on save); run `python3 tests/test_migration.py` before re-adding.
- Bad content deploy: in Render, redeploy the previous commit from the Deploys tab.

## After a rollback
Write down what failed, fix on the branch, re-run the tests, and repeat the checklist from step 3 of the cutover. Redirect and canonical behavior during a short outage is temporary; Google tolerates short 5xx periods but avoid serving different sites for days.
