# How to write a video script (spec)

Every file in `specs/` becomes one ~40-second vertical video. Push a new spec to `main`
and the **Render new videos** workflow turns it into a video, adds it to `queue.json`,
and the **Post Reels** workflow posts it to Instagram at `post_at`.

## File name
`specs/YYYY-MM-DD_HHMM_short-slug.json` (date/time = when it posts, Chicago time).
The file name (without .json) becomes the video name, so keep it lowercase with dashes.

## Fields
```json
{
  "series": "money",                      // "money" or "ai_tips" are auto-approved (config.json)
  "post_at": "2026-12-28T11:30:00-06:00", // Chicago time, slots: 11:30, 15:30, 19:30
  "caption": "Hook sentence 💸 CTA 👇 #tag #tag #tag #tag #tag #fyp",
  "accent": "200,240,96",                 // R,G,B of the accent color (vary it per video)
  "seed": 3,                              // music variation (1-6)
  "slug": "money",                        // shown in the window title bar
  "speed": 1.15,                          // voice speed
  "hook": {
    "slam": [{"t": "NEED MONEY"}, {"t": "THIS WEEK?", "acc": true}, {"t": "DO THIS.", "size": 120}],
    "icon": "$",                          // 1-2 characters, no emoji
    "title": "5 legit ways to make money <em>this week</em>",
    "sub": "No scams. No sign-up fees.",
    "say": "Need money this week? Do this. Five legit ways, no scams, no sign up fees."
  },
  "highlight": ["money", "week"],         // words shown in the accent color
  "items": [                              // exactly 5 items
    {"name": "Sell what you don't use", "sub": "Facebook Marketplace", "head": "SELL WHAT YOU <em>DON'T USE</em>",
     "say": "One. Sell stuff you don't use...", "demo": {"type": "listing", "price": "$40", "title": "Gaming monitor", "msgs": [{"t": "Is this still available?"}]}}
  ],
  "cta": {"title": "Which one are you starting today?", "word": "1", "pill": "Comment the number",
          "say": "Which one are you starting today? Comment the number, and follow for more."}
}
```

## Demo types (pick the one that shows the idea best)
| type | fields |
|---|---|
| `listing` | price, title, meta?, msgs:[{t, from?}] (marketplace card + buyer messages) |
| `notif` | time, items:[{app, t, c?}] (phone lock screen notifications) |
| `chat` | msgs:[{who:"you"\|"ai", text, h?}] |
| `prompt` | prompt, out:[3 short lines] |
| `compare` | before, after |
| `schedule` | rows?, rh?, days?, fill?:[7 labels], total?, unit? |
| `memory` | facts:[3-4 short lines] (checklist chips) |
| `files` | project, files:[3-5 names], tag? |
| `search` | query, results:[{t, u}] x3 |
| `upload` | n, unit, names? |
| `redflag` | items:[{t, from?}] x3 (red ✕ stamps; for scams/warnings) |
| `mindmap` | center, nodes:[6 short words] |
| `flash` | cards:[{q, a}] x2 |
| `wave` | label, tag? |
| `curve` | label |
| `terminal` | lines:[{t, out?}], tag? |
| `artifact` | ask, title |
| `grid` | label, n |
| `podcast` | label |

## Content rules (these keep the account safe and trusted)
- Legit, doable ideas only. **No income promises or made-up earnings** ("make $500/day"), no get-rich-quick, no gambling or crypto hype.
- Every fact about a real product, feature, law or price must be **checked against a current source** before writing it.
- No real people's names or likeness, no brand logos, no copyrighted characters, music or quotes.
- The hook `slam` lines must be short (2-3 lines, under ~14 characters each) and make people stop scrolling.
- The `say` lines are spoken: short sentences, numbers written out ("five", "one hundred").
- Each `say` for an item: 15-25 words. Whole video ≈ 35-45 seconds.
- CTAs ask for an easy comment (a number, YES/NO, one word). Don't promise to DM people anything.
- Set `"hold": true` on anything you're unsure about. It renders but won't post until approved.
