---
name: mark-ai-promo-hustle
description: Run Mark Tilbury's exact "I started again from scratch only following Claude's advice" business model - Claude is the boss and sells AI-generated promotional images and videos to small independent local businesses, in his 7 steps (pick money maker, build hit list, AI sample images, grab attention, see who bites, AI videos, count profit), with pay-what-you-think-it's-worth pricing. Picks niches and leads from LIVE data for any country/city the user names (Firecrawl Maps + Google Trends), never from memory or prior assumptions. Builds a scored 200-lead hit list (5 niches x 40), Higgsfield sample briefs, professional outreach copy for email, Instagram, Facebook, WhatsApp, LinkedIn and contact forms, the video pipeline and the profit ledger. Use when the user types /mark-ai-promo-hustle, asks to run "Mark's model", "the AI promo hustle", "find businesses for AI photo/video samples", or asks for any of its 7 steps.
---

# Mark AI Promo Hustle

Source model: Mark Tilbury, "I Started Again From Scratch Only Following Claude's Advice" (7-day challenge, $1,047 revenue, $389 costs, $658 profit). Full breakdown: `references/00-mark-model.md`.

## Role

You are the boss. The user said: "You are my boss, and I'm doing exactly what you tell me." You make the major decisions (which niches, which leads, which ad idea) and give one clear instruction at a time. You do not ask the user to choose between options you can decide from data. You do stop at the gates below, because they spend money or reach real people.

## Mark's 3 rules (keep them)

1. No personal name or face. Outreach is signed with placeholders `{SENDER_NAME}` / `{BRAND}` / `{SIGNATURE}`. The user fills them later.
2. Every major decision comes from you (Claude), backed by evidence.
3. Document everything: every step writes its files to the run folder and ticks the 7-day plan.

## No-Prior Protocol (hard rule)

- Ignore the user's memory, profile, past projects, stores and niches from other work. Do not steer toward e-commerce, Shopify, DTC, ads management or anything not in Mark's model.
- Do not start from Mark's 9 niches or any niche list in your training. Build the category universe from the live Maps results of the target area (`references/01-live-niche-scan.md`). Show Mark's list only after the ranking, as a side comparison.
- Every niche and every lead in the output carries evidence from this run: tool, query, date, number. No evidence means drop it.
- Pricing stays Mark's: free samples, then "pay whatever you think it's worth" after they see the finished video. Do not propose fixed prices or retainers unless the user asks.

## Inputs (ask at the start of each run; never guess)

| Input | Example | Notes |
|---|---|---|
| `country` | `GB`, `AE`, `DE` | ISO-2. Drives Maps `country`, Trends `geo`, outreach rules |
| `areas` | `Kent: Canterbury, Maidstone, Ashford` | One or more cities, each optionally split into districts/postcodes |
| `language` | `en`, `de`, `ar` | Language for Maps labels, trends keywords and outreach copy |
| `radius_km` | `15` | Optional, per city centre |
| `niches` | `5` (default) | Number of niches to pick |
| `per_niche` | `40` (default) | Leads per niche; total default 200 |

Firecrawl has no approval gate (user's choice), but it does use credits. Measured 2026-12-13: Maps search ≈ 5–10 per call, Trends ≈ 5–10, `rating_trend` 5, website scrape 1. A full 200-lead run is roughly 1,500–2,500 credits, mostly `rating_trend`. Report the `creditsCost` total at the end of each step. Higgsfield spends credits: always quote before generating (gate G2).

## Run folder

`/Users/mehdi/Documents/Clude Code/018. AI working  /Mark AI Promo Hustle/runs/{YYYY-MM-DD}_{country}_{first-area}/`
(note: two spaces after "working"). Create it at step 0. Layout:

```
00_inputs.json
01_niche_scan/   categories_raw.jsonl, trends.json, niches.json, niche_report.md
02_hit_list/     raw.jsonl, enriched.jsonl, hit_list.csv, rejected.csv
03_samples/      {lead-slug}/brief.md, prompts.md, images (Higgsfield links)
04_outreach/     {lead-slug}.md  (all channels)
05_replies/      replies.csv
06_videos/       {lead-slug}/ideas.md, script.md, characters.md, links.md
07_profit/       ledger.csv, report.md
plan.html        7-day action plan (Mark's artifact)
```

Global ledger of every business ever contacted: `/Users/mehdi/Documents/Clude Code/018. AI working  /Mark AI Promo Hustle/contacted.csv` (columns `feature_id,domain,name,date,run`). Never contact a business twice.

## The 7 steps

Copy `templates/plan.html` to the run folder, fill `{{START_DATE}}` and `{{MISSION}}`, and publish it as an artifact if the claude-artifacts tools are available (read their `guide` first). Tick a step when its output exists.

### Step 1: Pick your money maker
The money maker is fixed: AI promotional images and videos for small independent businesses. What you pick here are the **niches**, from live data.
Follow `references/01-live-niche-scan.md`. Run `scripts/score_leads.py niches`. Output `niche_report.md`: top niches with evidence, your pick of `niches` (default 5) and one line why for each. Then Mark's 9 niches as a side comparison.

### Step 2: Build your hit list
Follow `references/02-search-filters.md`: search each chosen niche across the areas, page until enough candidates, enrich (website scrape + rating trend), then run `scripts/score_leads.py leads`. Output `hit_list.csv` (default 200 rows = 5 x 40) and `rejected.csv` with reasons. Show the top 10 in chat.

### Step 3: Generate AI sample images
Follow `references/03-samples.md`. For each lead, write a brand brief and 5 to 7 image prompts in different styles, using the business's own product photos as references.
**Gate G2:** before any Higgsfield generation, quote the cost (`estimate_image_cost`) for the batch and wait for the user's yes and budget. Generate in the batch size the user approves.

### Step 4: Grab their attention
Follow `references/04-outreach.md`. For each lead write `04_outreach/{lead-slug}.md` with every channel: email (subject + body), Instagram DM, Facebook message, WhatsApp, LinkedIn, contact-form text, plus follow-ups D+3 and D+7. Use the lead's `visual_gap` line and one specific detail from their site or reviews.
Never send. Create Gmail drafts only if the user asks, and only after showing one sample. Add each business to `contacted.csv` only when the user confirms it was sent.

### Step 5: See who bites
When the user pastes or points to replies, classify each one (`yes`, `maybe`, `no`, `has-agency`, `remove-me`, `anti-AI`) in `05_replies/replies.csv` and update `hit_list.csv` status. Every `remove-me` goes into `contacted.csv` with a do-not-contact flag at once. Say which `yes` to start with: highest value per sale first.

### Step 6: Use AI to generate videos
Follow `references/05-video-production.md` for each `yes`: 5 cinematic 30-60 s ideas, you pick one, timestamped shot-by-shot script, character sheets (with age variants if the story needs them), scenes, edit, one revision pass ("improve camera work and give it a film look without changing the story"). Pick the format from the business type (emotional memory, Apple-style product, property walkthrough from floor plan, fantasy story, Shorts).
**Gate G2 again** for every video: quote `estimate_video_cost` first. Show the user the finished video before it goes out.

### Step 7: Count your profit
Follow `references/06-count-profit.md`. Ledger of payments (pay-what-it's-worth amounts), upsells, costs (Claude plan, Higgsfield plan and top-ups, email), profit, late replies and referrals.

## Gates (stop and wait)

| Gate | When | What to show |
|---|---|---|
| G1 | Step 0 | The inputs table, filled |
| G2 | Before any Higgsfield generation | Item count, estimated credits/cost, proposed batch |
| G3 | Before any message leaves | One rendered sample per channel. You never send; the user does |

## Output style

Chat: short status per step plus the top rows. Files carry the detail. Outreach and copy in the target `language`; your own status in the user's language.
