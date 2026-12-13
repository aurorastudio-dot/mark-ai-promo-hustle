# mark-ai-promo-hustle

A Claude Code skill that runs Mark Tilbury's "I started again from scratch only following Claude's advice" business model: Claude is the boss, and you sell AI-generated promotional images and videos to small independent local businesses. Free samples first, then a full video, and they pay whatever they think it's worth.

Unlike the video, niches and leads come from **live data** for any country and city you name (Google Maps + Google Trends through Firecrawl), never from memory or a fixed niche list.

## Install

```bash
git clone <this-repo> ~/.claude/skills/mark-ai-promo-hustle
python3 ~/.claude/skills/mark-ai-promo-hustle/scripts/score_leads.py selftest
```

Then in Claude Code type `/mark-ai-promo-hustle`.

Needs these connectors in Claude: **Firecrawl** (Maps, Trends, scrape) and **Higgsfield** (images and video). Optional: Gmail (drafts only), Google Sheets.

## Map

```mermaid
flowchart TD
    A[Step 0: Inputs<br/>country, areas, language, radius<br/>5 niches x 40 leads] -->|G1| B

    subgraph S1[Step 1: Pick your money maker]
      B[Maps broad search per area<br/>shops / services / restaurants...] --> C[Category universe<br/>count primary categories]
      C --> D[Trends: interest_over_time 12m<br/>related_queries rising<br/>trending_now 7d]
      C --> E[Reviews sample<br/>visual-word rate]
      D --> F[score_leads.py niches]
      E --> F
      F --> G[Top 5 niches + evidence<br/>Claude picks]
    end

    G --> H
    subgraph S2[Step 2: Build your hit list]
      H[Maps search grid<br/>niche x district, paged] --> I[score_leads.py leads --stage pre<br/>status, rating, reviews, chain, contact, contacted]
      I --> J[Enrich survivors<br/>website scrape + rating_trend]
      J --> K[score_leads.py leads<br/>agency + store-locator filter<br/>Visual Gap Score 0-100]
      K --> L[hit_list.csv 200 rows<br/>rejected.csv with reasons]
    end

    L --> M
    subgraph S3[Step 3: AI sample images]
      M[Brand brief per lead] --> N[7 prompts, 7 styles<br/>own product photos as refs]
      N -->|G2 cost quote| O[Higgsfield generate_image]
    end

    O --> P
    subgraph S4[Step 4: Grab their attention]
      P[Outreach per lead<br/>email + D3 + D7, Instagram, Facebook,<br/>WhatsApp, LinkedIn, contact form] -->|G3 user sends| Q[contacted.csv]
    end

    Q --> R[Step 5: See who bites<br/>classify replies, remove-me -> do-not-contact]
    R --> S
    subgraph S6[Step 6: AI videos]
      S[5 cinematic ideas -> Claude picks] --> T[Timestamped shot-by-shot script]
      T --> U[Character sheets + age variants]
      U -->|G2 cost quote| V[Higgsfield scenes + edit]
      V --> W[Revision: film look<br/>+ 2 Shorts] -->|user approves| X[Delivery message]
    end
    X --> Y[Step 7: Count your profit<br/>ledger.csv, report.md vs Mark's benchmark]
```

## Files

```
mark-ai-promo-hustle/
├── SKILL.md                     orchestrator: boss role, 3 rules, no-prior protocol, 7 steps, gates
├── references/
│   ├── 00-mark-model.md         the video's model: prompts, steps, results
│   ├── 01-live-niche-scan.md    category universe, trends, visual dependence, niche score
│   ├── 02-search-filters.md     search grid, hard filters, Visual Gap Score, scale
│   ├── 03-samples.md            brand brief, 7 image styles, Higgsfield
│   ├── 04-outreach.md           Claude's 6 rules + templates for every channel
│   ├── 05-video-production.md   idea -> script -> characters -> scenes -> revision
│   ├── 06-count-profit.md       ledger and report
│   └── 07-equivalents.md        similar models and repos (reference only)
├── templates/
│   ├── hit-list.csv             tracker columns
│   └── plan.html                7 Day Action Plan with ticks and countdown
└── scripts/
    └── score_leads.py           niche ranking, lead filters and scoring (with selftest)
```

## Gates
| Gate | When |
|---|---|
| G1 | Inputs confirmed |
| G2 | Before any Higgsfield generation: cost quote and your budget |
| G3 | Before any message leaves: you send, never the skill |

## Hard filters (defaults, all flags)
Operational · rating ≥ 4.2 · 15 to 800 reviews · not a chain (name/domain ×3 or store-locator link) · no agency footer credit · reachable · never contacted before.

## Notes
- Firecrawl uses credits: roughly 1,500–2,500 for a full 200-lead run (measured December 2026).
- Cold outreach rules differ by country. Every first message has an opt-out line. Check local law (for example UK PECR, German UWG) before sending.
- The images are AI-made: say so. No real staff faces. Samples are for that business only.
