# Crawler access: what each provider documents, and the decision for Raj

Prepared 2027-01-01. Each statement below is taken from the provider's official documentation page as read by our fetch tool (which sometimes returns a stored copy; retrieval dates in brackets come from the tool). Re-read each page before changing robots.txt.

## Provider summary

| Crawler | Purpose (per provider) | robots.txt control | Source |
|---|---|---|---|
| Googlebot | Google's main crawler. Crawling preferences for `Googlebot` "affect Google Search (including Discover and all Google Search features)" and products such as Images, Video, News. | Token `Googlebot`. Google's overview says common crawlers "always respect robots.txt rules for automatic crawls". | https://developers.google.com/search/docs/crawling-indexing/google-common-crawlers ; https://developers.google.com/search/docs/crawling-indexing/overview-google-crawlers [retrieved 2027-01-01 and 2026-12-31] |
| Google-Extended | A robots.txt token used "in a control capacity" with existing Google user agents; it has no user-agent string of its own. The common-crawlers page does not itself say what it does or does not affect; it links to a separate Google-Extended page that we did not read. Our fetch tool also reported that Google plans a shared training signal `__usage_ai-training` in early 2027; confirm on Google's page. | Token `Google-Extended`. | https://developers.google.com/search/docs/crawling-indexing/google-common-crawlers |
| Bingbot | Microsoft's official crawler page did not render for our tool (JavaScript app), so we cannot quote it. What Microsoft's webmaster blog does say: Bing fetches sitemaps right after submission and rechecks about daily; `lastmod` is a key freshness signal and should reflect real content changes; changefreq and priority are ignored; IndexNow notifies Bing and participating engines of new, changed or removed URLs; no tool guarantees appearance in Copilot AI answers. | Standard robots.txt (not confirmed from an official Bingbot page). | https://blogs.bing.com/webmaster/July-2025/Keeping-Content-Discoverable-with-Sitemaps-in-AI-Powered-Search . Bingbot page (unreadable): https://www.bing.com/webmasters/help/which-crawlers-does-bing-use-8c184ec0 |
| OAI-SearchBot | OpenAI search crawler that "surfaces websites in ChatGPT's search features". Sites that opt out will not appear in ChatGPT search answers, though they can still appear as navigational links. OpenAI recommends allowing it. | `robots.txt`. About 24 hours for search changes to take effect. | https://developers.openai.com/api/docs/bots [retrieved 2027-01-01] |
| GPTBot | Crawls content that "may be used to train OpenAI's generative AI foundation models". Disallowing it indicates content should not be used for training. | `robots.txt`. Independent of OAI-SearchBot. | same page |
| ChatGPT-User | Visits pages when a user asks ChatGPT or a custom GPT, not automatic crawling; robots.txt rules "may not apply" because users initiate the visit; it does not decide Search appearance. | robots.txt may not apply. | same page |
| ClaudeBot | Anthropic training crawler that collects public web content that may contribute to model training. | `User-agent: ClaudeBot` with `Disallow: /`. Non-standard `Crawl-delay` is supported. | https://support.claude.com/en/articles/8896518-does-anthropic-crawl-data-from-the-web-and-how-can-site-owners-block-the-crawler |
| Claude-User | Fetches a page when a user asks Claude a question. Disabling it "may reduce your site's visibility in user-directed web search". | robots.txt. | same page |
| Claude-SearchBot | Crawls to improve search result quality and indexes content for search. Disabling it "may reduce your visibility and accuracy in Claude's search results". | robots.txt. | same page |
| PerplexityBot | Surfaces and links websites in Perplexity search results; the page says it is not used to crawl for AI foundation models. Sites that want to appear should allow it (and its published IP ranges). | Respects robots.txt. | https://docs.perplexity.ai/guides/bots |
| Perplexity-User | User-initiated visits; not used to collect training data; generally ignores robots.txt because a user triggered the fetch. | Generally ignores robots.txt. | same page |

Anthropic advises against blocking by IP address because that can stop its bots from reading robots.txt, and publishes crawler IPs at claude.com/crawling/bots.json (same Anthropic page).

## Facts about Hotel Mac's current situation

- The preview site at https://hotelmac-site-preview.onrender.com blocks crawlers on purpose (every page has `noindex, nofollow`, and robots.txt blocks all). The README launch checklist step 2 flips this for production.
- Raj reports the old site's Cloudflare configuration blocks AI crawlers. **We cannot confirm the exact Cloudflare settings without dashboard access. Unknown.** If DNS or proxying for thehotelmac.com remains on Cloudflare after cutover, those bot rules may keep applying to the new origin, because they act in front of the origin, not inside the site files.

## The decision Raj needs to make

Crawlers fall into three groups. The groups are independent per the provider pages above.

1. **Search indexing crawlers**: Googlebot, Bingbot, OAI-SearchBot, Claude-SearchBot, PerplexityBot. Blocking these removes Hotel Mac from those search products. For a small independent hotel that wants direct bookings, the cost of blocking is being absent from those discovery surfaces; providers themselves state this (OpenAI, Anthropic, Perplexity pages above).
2. **Model-training crawlers**: GPTBot, ClaudeBot, Google-Extended. Allowing them lets content be used for model training. Blocking them is a content-licensing preference; providers state it does not control search appearance for OpenAI (separate settings). For Google, confirm on Google's Google-Extended page before relying on any claim about Search.
3. **User-triggered fetchers**: ChatGPT-User, Claude-User, Perplexity-User. These run when a person asks an assistant about the hotel. Providers say robots.txt may or may not apply (OpenAI: may not; Perplexity: generally ignores). Blocking them at Cloudflare reduces assistants' ability to read the site when a guest asks.

**Recommended default (for Raj to approve): allow group 1 and group 3, decide group 2 as a policy choice.** Rationale: hotel content (address, policies, amenities) is public marketing, and the risk we can evidence is being absent or mis-described in assistants, not content theft. But that is a judgement call for the owner; it is not verified that allowing the bots yields any bookings.

**Questions for Raj:**
1. Do you want Hotel Mac discoverable in ChatGPT search, Claude search and Perplexity? (Yes means allow OAI-SearchBot, Claude-SearchBot, PerplexityBot.)
2. Do you object to model training on the site's text and photos? (If yes, disallow GPTBot, ClaudeBot and Google-Extended; photos and guest reviews may have separate rights issues.)
3. Who controls Cloudflare for thehotelmac.com, and will DNS remain proxied there after cutover?

## Proposed robots.txt for production (not applied; a draft for approval)

```
User-agent: *
Allow: /

# Search and assistant retrieval crawlers: allowed
User-agent: OAI-SearchBot
Allow: /
User-agent: Claude-SearchBot
Allow: /
User-agent: PerplexityBot
Allow: /

# Training crawlers: owner decision (uncomment to opt out)
# User-agent: GPTBot
# Disallow: /
# User-agent: ClaudeBot
# Disallow: /
# User-agent: Google-Extended
# Disallow: /

Sitemap: https://www.thehotelmac.com/sitemap.xml
```

## Verification steps after launch

1. Fetch `https://www.thehotelmac.com/robots.txt` and confirm it is the production file, not the preview block-all.
2. In Cloudflare (if used): check Security > Bots and any "AI Scrapers and Crawlers" or managed robots.txt settings. Exact setting names: **unknown, check dashboard**.
3. Search Console URL Inspection (Googlebot) and Bing Webmaster Tools URL inspection show whether pages are fetchable.
4. Check server logs (Render log stream) for the user agents above. Log access on the new host is unverified here.
5. Wait for provider propagation (OpenAI states about 24 hours for search).
