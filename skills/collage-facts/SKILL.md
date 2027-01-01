---
name: collage-facts
description: Make fast, funny fact or list videos ("5 stars who became famous by accident", "6 facts that sound fake") with free-licence photos turned into paper stickers, bold type, narration and captions, in widescreen and vertical. Use for list videos, trivia, history or celebrity facts.
---

# Collage fact video

Ninety seconds to two minutes. One surprise every 12-18 seconds. Every one of them true.

## Facts

- Two independent sources per fact, one of them primary or a major outlet. Save links in `sources.json` and show a short source on screen.
- Prefer facts the person has told themselves. Skip private health, family tragedy, unproven accusations and anything about children.
- State crimes and lawsuits exactly as the record does: "convicted", "charged", "agreed to return". Words matter here.
- If the best version of a story turns out to be a legend, drop it or make the debunking the surprise.

## Photos

- `scripts/commons_photos.py` downloads only CC BY, CC0 and public-domain files, and writes the credits.
- Cut out with `scripts/mac/cutout_photo.sh`, or `uvx --from "rembg[cpu,cli]" rembg i in.jpg out.png` on other systems.
- `scripts/sticker.py` adds the halftone print and die-cut edge. One treatment makes mismatched photos look like a set.
- Look at every cut-out at full size: stray microphones, missing ears, other people's hands.
- Credit on the end card **and** in the description.

## Shape

| Time | What |
|---|---|
| 0-3 s | The strangest true sentence you have. No greeting, no logo |
| 3-8 s | The promise: how many, and a reason to stay ("two of these lead back to the same man") |
| each fact | Claim, pause for doubt, proof, one-line kicker. A repeated stamp ("TRUE") gives the rhythm |
| last fact | The best one, and it pays off the promise |
| last 4 s | A question people want to answer in the comments |

Order them: second-best first, best last, weakest third.

## Build

- 120 BPM. Cut between people on the beat grid. Headlines land on words.
- Sentences under about 12 words. Captions of 35 characters or fewer, phrased by hand.
- **Widescreen and vertical from one source:** same timeline, two layouts chosen by a class. Re-lay out for vertical, do
  not crop. Keep the top 12 % and bottom 20 % clear of text for the app's buttons.
- New episode: copy the last project, swap the data, keep the look. Consistency is what makes a series.
