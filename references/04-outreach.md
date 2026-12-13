# Step 4: Grab their attention (all channels)

Write one file per lead: `04_outreach/{slug}.md`, in the target `language`. Placeholders the user fills later: `{SENDER_NAME}`, `{BRAND}`, `{SIGNATURE}`, `{SAMPLE_LINK}` (shared folder or attachments).

## Rules (Claude's 6, from the video)
1. Lead with the work. The samples are theirs to keep, free, no strings attached.
2. Personal: one specific, true detail about their business (a product name, a review line, their slogan, their premises). Use `visual_gap` privately to choose what to show. Never insult their current photos.
3. Match their tone: professional for luxury and property, warm for family businesses, playful for cafés and sweets.
4. Short: 3 to 4 lines of body for email, 2 to 3 for DMs.
5. Memorable: one fresh line tied to them (a pun, a detail, a live seasonal hook).
6. The offer: a full 30-60 s promotional video; they see it first, and if they love it they pay whatever they think it's worth.

Also:
- Be honest that the images are AI-made. Never pretend they were photographed.
- One clear opt-out line in every first message (email and form). Required for cold B2B email in the UK/EU and good practice everywhere. If the target country has stricter rules (for example sole traders in the UK need consent, Germany is strict on cold email), say so in the run report and prefer contact forms and DMs there.
- Never use the owner's personal email if a generic one (info@, hello@) exists.

## Templates (adapt per lead; never send as-is)

### Email, first touch
**Subject (≤ 6 words), pick one style:**
- `{Product} gave me an idea`
- `Made these for {Business}`
- `A little gift for {Business}`

**Body:**
> Hi {first name or "team at {Business}"},
>
> {Personal line: one true detail, e.g. "Your pistachio cruffins have 40 reviews mentioning them by name, so I had to try something."}
> I made a few AI advertising images of {product/space} for you. They're yours to keep, free, no strings: {SAMPLE_LINK}
> If you like them, I'd love to make you a full 30–60 second video ad. You see it first, and if you love it, you pay whatever you think it's worth.
>
> {Memorable closing line}
> {SIGNATURE}
>
> P.S. Not for you? Just reply "no thanks" and I won't contact you again.

### Email, follow-up D+3
> Hi {name}, just making sure the images for {Business} reached you: {SAMPLE_LINK}. I also had an idea for your video: {one-line concept tied to them}. Happy to make it if you'd like to see it.
> {SIGNATURE}

### Email, follow-up D+7 (last)
> Hi {name}, last note from me. The images are still yours to use anywhere. If a video ad for {season/occasion} would help, just reply "yes" and I'll make it; you only pay what you think it's worth.
> {SIGNATURE}

### Instagram DM
> Hi {Business}! {Personal line, 1 sentence}. I made you a few free AI ad images of {product}, no strings: {SAMPLE_LINK} 🎁 If you like them, I can make a full video ad; you see it first and pay what you think it's worth.

### Facebook Page message
> Hello {Business} team, {personal line}. I created some free AI advertising images of {product} for you to keep: {SAMPLE_LINK}. If they're useful, I'd be happy to make a 30–60 s video ad, and you'd only pay what you feel it's worth after seeing it. {SENDER_NAME}

### WhatsApp Business (only to a number the business publishes for customer contact)
> Hi, this is {SENDER_NAME} from {BRAND}. {Personal line}. I made a few free AI ad images of {product} for {Business}: {SAMPLE_LINK}. Would you like a full video ad too? You'd see it first and pay what you think it's worth. Reply STOP and I won't message again.

### LinkedIn (owner or manager, connection note ≤ 300 chars)
> Hi {name}, I made a few free AI ad images of {product} for {Business}: no strings, they're yours. Happy to share them here or by email if useful.

After accept:
> Thanks for connecting! Here they are: {SAMPLE_LINK}. If they help, I can make a 30–60 s video ad; you see it first and pay what you think it's worth.

### Website contact form
> Subject: Free ad images for {Business}
> Hi, {personal line}. I made some AI advertising images of {product} for you to keep, free: {SAMPLE_LINK}. If you'd like, I can also make a full video ad; you'd see it first and pay whatever you think it's worth. To opt out, just reply "no thanks". {SENDER_NAME}, {BRAND}

### Video delivery
> Hi {name}, here's your video: {VIDEO_LINK}. Plus {N} Shorts for Instagram/TikTok. As promised, if you love it, pay whatever you think it's worth: {PAYMENT_LINK}. And if it's not right, tell me what to change.

### After payment (thank you + referral ask)
> Thank you so much, {name}! If you know another business owner who'd like something similar, I'd be grateful for an intro. And whenever you want another ad or a few Shorts, just reply here.

## Tone variants (swap the personal and closing lines)
| Tone | Personal line example | Closing line |
|---|---|---|
| Luxury / property | "Your {property} deserves visuals as good as its views." | "Wishing you a strong season ahead." |
| Family / local | "Your regulars clearly love {product}; the reviews say it all." | "Hope these bring a smile." |
| Playful / food | "Your {product} gave me an idea (and a sugar rush)." | "Hope this brightens your day as much as {product}." |
| Fitness / active | "Your members rave about the coaching." | "Keep swinging." |

## File layout per lead
```
# {Business} ({niche}, {area})
Score {score} | Gap: {visual_gap} | Contact: {email / IG / FB / WhatsApp / LinkedIn / form}
## Email: subject, body, D+3, D+7
## Instagram DM
## Facebook
## WhatsApp
## LinkedIn
## Contact form
```
Write only the channels the lead actually has (from `site_links`, phone, email). Mark the best channel first.
