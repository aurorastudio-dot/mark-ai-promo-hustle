# Step 1: Live niche scan (no priors)

Goal: rank the niches that exist in the target area today, from live data only, and pick `niches` (default 5).

All calls go through `alexandria_library_read` (Firecrawl). Firecrawl is free for this user: no credit gate, but keep calls lean.

## B. Category universe (from the map, not from your head)

For each area (city, and its districts/postcodes when the city is large):
1. Run `firecrawl-maps` `businesses/search` with broad, category-free queries written in `language`:
   - "shops in {area}", "services in {area}", "restaurants in {area}", "things to do in {area}", "stores in {area}", "studios in {area}"
   - options: `country`, `language`, `locality` = area, `include_opening_hours: false`. Add `latitude`/`longitude`/`radius_km` when the user gave a radius (take the centre from the first page's results or from the user).
2. Page with `next_cursor` up to 3 pages per query. Dedupe by `feature_id`.
3. Save every place to `01_niche_scan/categories_raw.jsonl`.
4. Count `categories[0]` (primary category) across places. Merge obvious duplicates only when Maps itself names them the same in `language`. Keep the top 25 categories by count.

Broad queries under-sample some categories. Add a second pass: for each of the top 25, run `"{category} in {area}"` one page and record the page count (20 = saturated, more exist). This is the supply number.

## C. Demand signal (Google Trends, live)

`geo` = `country` (or a US metro code for US cities). Keywords = category names in `language`.
- `trends/interest_over_time`, `time: "today 12-m"`, up to 5 keywords per call. Per category: `trend_ratio` = mean of the last 13 weekly points ÷ mean of all 52. Ignore `partial` buckets. `has_data` false everywhere means insufficient volume: set ratio 1.0 and mark `low_volume`.
- `trends/related_queries`, `time: "today 3-m"`, top 10 categories only. Count rising queries that are local intent or service intent (contain "near me", the city name, "book", "best", "prices", "open"). `rising_count` = that count; `rising_strength` = median percent of those (Breakout = 5000).
- `trends/trending_now`, `geo: country`, `hours: 168`. Not a niche score input. Keep the top 20 terms in `trends.json` for ad ideas (events, holidays, weather, sports) in steps 3 and 6.

## D. Visual dependence (from real reviews)

For each top-10 category, take the 3 places with the most reviews from the raw file and call `businesses/reviews` with `count: 60`, `sort: "newest"`, `language: "en"` (English so the word list works in any country).
`visual_word_rate` = share of reviews containing any of: look, looks, looked, beautiful, gorgeous, stunning, presentation, presented, photo, photos, picture, instagram, decor, interior, view, views, colour, color, design, display, aesthetic, pretty, lovely, amazing looking, cute.

## Scoring

Write `01_niche_scan/niches.json`: a list of objects
`{category, independent_count, trend_ratio, rising_count, rising_strength, visual_word_rate, website_share, evidence:[...]}`.
`website_share` = share of that category's independent places with a `website`.
`independent_count` = places in that category after dropping chains (same normalized name ≥3 times, or same website domain ≥3 times).

Run:
```bash
python3 ~/.claude/skills/mark-ai-promo-hustle/scripts/score_leads.py niches "<run>/01_niche_scan/niches.json" > "<run>/01_niche_scan/niches_ranked.csv"
```
Weights (min-max normalized within this run): supply 25, trend 20, rising 15, visual 20, and 20 for the share of sampled places with a website (a reachable owner).

## Your decision (Step 1 output)

`niche_report.md`:
- Table of the top 10 with every number and its evidence line (`firecrawl-trends interest_over_time geo=GB 2026-12-13: last-13w mean 64 vs 52w mean 48 → 1.33`).
- Your pick: the top `niches` by score. You may swap at most one for the next-ranked if the evidence shows a reason (for example, a seasonal peak in the next 6 weeks from `interest_over_time`). Write the reason.
- Side comparison: which of Mark's 9 niches overlap your pick. Information only.
