# Step 2: Hit list search, filters, scale

Target: `niches` × `per_niche` leads (default 5 × 40 = 200).

## Search grid

Maps returns 20 places per page. To reach ~100 raw candidates per niche (40 survive filters):
1. Areas: use the user's cities. If a city returns `has_more` after 5 pages, split it into districts or postal codes (ask Maps: `"{niche} in {district}"` with `locality` = district).
2. Query per area: `"{niche} in {area}"` in `language`, options `country`, `language`, `locality`, `category` = niche phrase (drops off-category places), `include_opening_hours: false`. Add `latitude`/`longitude`/`radius_km` when set.
3. Page with `next_cursor` until `has_more` is false or the niche has 120 raw places.
4. Dedupe by `feature_id`, then by website domain. Drop anything in `contacted.csv`.
5. Append to `02_hit_list/raw.jsonl` with field `niche`.

## Pre-filter before spending enrichment calls

Run the hard filters on the raw rows first (the script does it: `leads --stage pre`). Only survivors get enriched. Enrich at most 60 per niche, best `review_count` in band first.

## Enrichment (per surviving lead)

1. Website: `firecrawl_scrape` with `formats: ["links", "images", "markdown"]`, `onlyMainContent: false`. Store on the row:
   - `site_links`: the links list
   - `site_images`: the image URL list
   - `site_tail`: the last 1,500 characters of markdown (footer: agency credits)
   - `site_error`: true if the scrape failed (do not drop: keep the lead, score without site signals)
   No website: skip, the script treats it as the biggest visual gap.
2. Review momentum: `firecrawl-maps` `businesses/rating_trend` with `feature_id`. Store `trend_months` = the `months` records as returned.
3. Instagram/Facebook handles come from `site_links`. Do not scrape social platforms.
4. Emails: `mailto:` links in `site_links`. If none, take the contact page from `site_links` and scrape that one page for `mailto:`. Never guess or construct emails.

Save each enriched row to `02_hit_list/enriched.jsonl`.

## Hard filters (script, `leads`)

| Filter | Default | Flag | Why |
|---|---|---|---|
| status | `business_status` = operational; null kept with flag | — | closed businesses can't pay |
| rating | ≥ 4.2 | `--min-rating` | "great product, badly shown" |
| reviews | 15 to 800 | `--min-reviews`, `--max-reviews` | alive but small; very large usually has a marketing team |
| chain | same normalized name ≥3, or same domain ≥3, or a store-locator/locations link | `--chain-min` | "Go independent" |
| agency | footer credit like "website/marketing/designed by X" (not a site builder) | — | "we already have a marketing agency" |
| contact | website, phone, email or social link present | — | must be reachable |
| contacted | in `contacted.csv` | `--contacted` | never twice |

## Visual Gap Score (0 to 100, higher = better lead)

| Signal | Points |
|---|---|
| No website | +30 |
| Website with < 5 images | +25 (5 to 12 images: +10) |
| No video on site (no YouTube/Vimeo/TikTok/.mp4 link or image) | +15 |
| No Instagram link | +10; no social link at all: +15 instead |
| Review momentum: last 3 months average ≥ 1.2 × earlier months | +15 |
| A review in the last 60 days | +5 |
| Owner responses ≥ 30% of recent reviews | +10 |
| Rating ≥ 4.6 | +10 |

Capped at 100. The script writes a one-line `visual_gap` (for example "3 photos on site, no video, no Instagram linked") used in outreach.

## Run

```bash
S=~/.claude/skills/mark-ai-promo-hustle/scripts/score_leads.py
python3 "$S" leads "<run>/02_hit_list/raw.jsonl" --stage pre --contacted "<base>/contacted.csv" --out "<run>/02_hit_list/pre.csv"
# enrich the survivors, then:
python3 "$S" leads "<run>/02_hit_list/enriched.jsonl" --contacted "<base>/contacted.csv" --per-niche 40 --out "<run>/02_hit_list/hit_list.csv" --rejected "<run>/02_hit_list/rejected.csv"
```

## Scale notes
- 200 leads ≈ 5 niches × (5 to 10 search pages + ~60 scrapes + ~60 rating_trend calls).
- Run the Firecrawl calls in batches of up to 20 per `alexandria_library_read` call.
- Cache: before searching, check runs from the last 7 days for the same `country` + area + niche, and reuse `raw.jsonl`.
- If a niche yields fewer than `per_niche` after filters, widen in this order: more districts, `--max-reviews 1500`, `--min-rating 4.0`. Write what you widened in the report.
