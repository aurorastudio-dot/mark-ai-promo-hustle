# Step 6: Use AI to generate videos

For each `yes` in `05_replies/replies.csv`. Files in `06_videos/{slug}/`.

## Pipeline (Mark's order)
1. **Reuse the brief** from step 3 and anything the business sent (floor plan, room photos, product list). Ask the business for missing real assets through the user.
2. **Ideas** (`ideas.md`): "Give me 5 ideas for a super cinematic, emotional 30 to 60 second ad for {Business}." Each idea: 2-second hook, story, emotional payoff, final product or brand shot, CTA. Use a live hook from `trends.json` if one fits.
3. **You pick one** (boss rule) and write one line why.
4. **Script** (`script.md`): "Write a detailed timestamped script, shot by shot." Per shot: timestamp, duration, camera move, lens and feel, action, lighting, sound/VO, on-screen text.
5. **Character sheets** (`characters.md`), only if the story has people: 3 versions per character, front, side and expression views, consistent wardrobe. You pick one. Then age variants if the story jumps in time (Mark: younger Arthur and Maggie for the memory scenes).
6. **Gate G2**: `estimate_video_cost` for all shots. Wait for yes.
7. **Generate** scenes with Higgsfield `generate_video`, image-to-video from the character sheet and product references. Then assemble into one video (Higgsfield editing room or the user's editor).
8. **Revision pass**: "Improve the camera work and give the {scenes} a proper film look without changing the story." Repeat until it passes the quality bar. Expect more back-and-forth on complex stories.
9. **Shorts**: 2 cut-downs, 9:16, 6–15 s, from the best shots (Mark: steaming freshly baked cookie).
10. Show the user. Only after their OK, write the delivery message (template in `04-outreach.md`).

## Format by business type (choose from what they sell, not from a fixed list)
| Format | Fits when | Mark's example |
|---|---|---|
| Emotional memory story | product tied to family, gifts, tradition | bakery: granddad's memories |
| Apple-style product | the product itself is the hero (equipment, gadgets, bottles, cars) | boxing gear on black, slow moves |
| Walkthrough | a space is being sold or booked (homes, venues, rooms, studios) | static home from floor plan + room photos |
| Fantasy or story world | playful, collectible or kids' products | model shop: tank vs mantis monster |
| Wonderland / transport | indulgent food and experiences | cookie bite → fantasy dinner party |
| Shorts | always, as an add-on | steaming cookie |

## Quality bar
- Real products, packaging, logo and premises must match the real ones. Walkthroughs must follow the real floor plan and must not invent rooms or views.
- No real staff or owner faces unless the business sent them and asked for it.
- Generated people only, consistent across shots.
- No claims the business can't back (medical results, awards, prices).
