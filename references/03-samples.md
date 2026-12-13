# Step 3: AI sample images (Higgsfield)

Mark's samples worked because they showed the business's **own** products, packaging and premises, "straight out of a proper advertising campaign."

## Per lead

1. **Brand brief** (`03_samples/{slug}/brief.md`). Read the website scrape from step 2 (and the site again if needed). Write:
   - products and best-sellers (named), signature item
   - visual identity: colours, logo, packaging, typography, premises look
   - slogan or tagline (verbatim if they have one)
   - tone (luxury / family / playful / technical)
   - customer type
   - the visual gap, in one line (from `hit_list.csv`)
   - 3 real product photo URLs from `site_images` to use as references (best lit, product clearly visible)
   - live hook: one term from `01_niche_scan/trends.json` (`trending_now`) or a seasonal peak that fits this business, if any. Otherwise none.
2. **Prompts** (`prompts.md`). 7 images, each a different style:
   1. Studio hero: product on seamless background, softbox lighting
   2. Lifestyle: product in use by the right customer type
   3. In-premises: product on display in their real shop or venue look
   4. Macro close-up: texture, steam, droplets, crumbs, stitching
   5. Dynamic: floating or splash or motion freeze
   6. Seasonal or live hook: tied to the upcoming season or trend
   7. Flat-lay or packaging: their real box, bag or label with their branding
   Each prompt: subject, their real product details, setting, lighting, lens/camera, mood, aspect ratio (4:5 for feed, 9:16 for Stories).
3. **Generate** (only after gate G2). Import the 3 reference photos with Higgsfield `media_import_url`, then `generate_image` with those references, so products and packaging match the real ones. Load the `higgsfield-generate` or `higgsfield-product-photoshoot` skill for model choice if needed.
4. Save links and IDs in `03_samples/{slug}/images.md`. Pick the best 3 to 5 for outreach.

## Gate G2

Before generating: `estimate_image_cost` for (leads in batch × 7). Show count, cost and proposed batch (default: the top 20 leads by score). Wait for yes. The user sets the Higgsfield budget per run.

## Quality bar
- Packaging, logo and product must match the real ones. Reject any image with wrong text, mangled logo, or a product they don't sell.
- No real people's faces from the business (staff, owner). Use generated people only.
- Samples are for that business only. Do not publish them anywhere else.
