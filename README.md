# The Hotel Mac & Suites: static website

Plain HTML, one `styles.css`, a small `main.js`. No framework, no build step, no npm. Bookings still go to the existing OnRes booking engine.
This is the preview build: it is hidden from search engines until launch.

## Preview locally

```
cd hotelmac-site
python3 -m http.server 8000
# open http://localhost:8000/
```

Links are root-absolute (`/rooms/`), so serve the folder at the root of a host or domain, not in a sub-folder.

## Layout

- `index.html`, `rooms/`, `accommodation/<slug>/` (15 rooms), `about/`, `restaurant/`, `around-town/`, `gallery/`, `contact-directions/`
- 7 SEO pages: `hotel-near-chevron-richmond/`, `extended-stay-richmond-ca/`, `hotel-near-kaiser-richmond/`, `group-rooms-east-bay/`, `historic-hotel-point-richmond/`, `fireplace-rooms-bay-area/`, `dog-friendly-hotel-point-richmond/`
- `images/` (WebP, 800px and up to 1600px wide), `404.html`, `robots.txt`, `sitemap.xml`
- `REVIEW.md`: every VERIFY item and every rewrite, for the owner to check before launch

## Tracking

Meta Pixel is off until `META_PIXEL_ID` is set in the build script (then it loads after the dataLayer push and before GTM, and `main.js` sends `InitiateCheckout` and `Contact` events). GTM container `GTM-58499MVM` on every page. `dataLayer.push({site_version:'new-2026'})` runs before GTM. Booking links carry `data-track="booking_click"`; `tel:`/`sms:`/`mailto:` carry `call_click`/`text_click`/`email_click`, each with a `link_location` (`hero`, `nav`, `room`, `sticky`, `footer`, `page`). `utm_*` parameters in the page URL (kept for the browser session) are appended to booking-engine links.

## Launch checklist

1. Resolve the VERIFY items in `REVIEW.md` (search the site for `VERIFY:` comments too) and replace the low-resolution room photos.
2. Flip the preview protection (one line, from the site folder): `printf 'User-agent: *
Allow: /
Sitemap: https://www.thehotelmac.com/sitemap.xml
' > robots.txt && grep -rl 'noindex, nofollow' --include='*.html' . | xargs sed -i '/<meta name="robots" content="noindex, nofollow">/d'`
3. Point `thehotelmac.com` / `www` DNS at the new host and confirm HTTPS works.
4. Add redirects on the host if any old WordPress URLs outside this site map are still linked (old `/page/2/` and `/page/3/` blog pagination were not rebuilt).
5. In GTM Preview, confirm the container loads, `site_version = new-2026` is in the dataLayer, and `booking_click`, `call_click`, `text_click`, `email_click` fire.
6. Set `META_PIXEL_ID` in `build/build.py`, rebuild, verify with Meta Pixel Helper; mark `InitiateCheckout` and `Contact` as conversion events in Events Manager.
7. Submit `https://www.thehotelmac.com/sitemap.xml` in Google Search Console and check the booking links open the OnRes engine.
