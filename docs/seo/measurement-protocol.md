# AI discovery panel: measurement protocol

The panel is `ai-discovery-panel.csv` (200 prompts: 40 geographic, 25 boutique and historic, 25 restaurants and BiancoVerde, 25 extended stay and corporate, 25 attractions and transportation, 20 universities and events, 20 amenities and room types, 10 competitor and alternative, 10 branded accuracy). It measures whether AI assistants and AI search features mention, recommend and cite Hotel Mac accurately. No baseline exists. Until the first run, every result is **unknown**.

## Cadence and timing

- Run once before launch (baseline, while the preview is still blocked; expect few or no citations), again at launch + 2 weeks, then on the first business day of every month.
- Same prompts each run. Never reword a prompt to make results look better. Add new prompts only as new rows with new ids and keep old ones.

## Systems to test

ChatGPT with search, Google AI Overviews/AI Mode (as visible), Gemini, Claude with web search, Perplexity, Microsoft Copilot. Record the product, the mode (search on or off), whether signed in, location setting, and date. Use a fresh session per prompt; do not use an account with Hotel Mac browsing history. Because answers vary by session and by location, run each prompt 3 times per system and record all three.

## Record per run (one row per prompt, per system, per repetition)

| Field | Values |
|---|---|
| run_date, system, mode, repetition | text/date |
| hotel_mentioned | yes / no |
| recommended | yes / no (named as an option the answer suggests, not merely listed) |
| cited | yes / no, with the cited URL (thehotelmac.com, BiancoVerde site, OTA, aggregator, Wikipedia, other) |
| booking_link | yes / no, and whether it is the direct OnRes link, an OTA or Google Hotels |
| accuracy | correct / partly incorrect / incorrect / not applicable. For `incorrect info` prompts, paste the wrong claim verbatim |
| position | order among named options if there is a list |
| competitors_named | list |
| notes | free text |

Use the `measure` column of the CSV as the primary question for that prompt: mention, recommendation, citation, booking link, or incorrect info. Record the other fields when visible anyway.

## Accuracy rubric

Score answers against the verified fact list only (README.md, REVIEW.md, and owner-confirmed items). Anything in the VERIFY list is "unverifiable" and must not be scored as right or wrong. Known hazards to watch for: calling the hotel "in Berkeley"; "10 rooms" (Wikipedia) instead of 15; claiming a pool, breakfast or meeting rooms; attributing BiancoVerde's menu, hours or ownership to the hotel; "free parking" stated as fact; dogs allowed in all rooms; old restaurant phone (510) 374-6511.

## Reporting honestly

- Report counts per category and per system with the denominator (for example "mentioned in 6 of 120 runs"), never a bare percentage.
- Do not call a change real unless it exceeds run-to-run noise: compare against the spread across the 3 repetitions and the prior month. With 3 repetitions, differences of a few prompts are noise. State that.
- Do not claim cause. Crawler access, launch date, new backlinks and listing fixes all change together.
- Keep raw outputs (screenshots or copied text) in the results folder so any claim can be rechecked. Store results in a dated file; never overwrite history.
- Incorrect information found goes to an issue list with the source the assistant cited, so the fix can target that source (listing, Wikipedia talk page, site copy).
- Assistants sometimes cannot be queried on a given day or return refusal text. Record "no answer", do not omit.
- A mention without a link is not a booking. Connect to analytics-attribution-plan.md only through tracked visits and confirmed reservations, never through panel results.

## Who runs it

A person, or an agent with browser tools under supervision. Logging into assistants uses the operator's own accounts; do not share credentials in files. First baseline run: awaiting business approval (needs someone to run it).
