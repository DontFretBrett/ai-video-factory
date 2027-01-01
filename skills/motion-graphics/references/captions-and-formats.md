# Captions and formats

## Captions

Social feeds autoplay muted. Every narration line gets a burned-in caption, plus `.srt`/`.vtt` sidecars.

- **Timing comes from the voice:** word timestamps from TTS alignment. For reused takes without alignment, spread
  words across the detected speech segments by character length. Caption on at first word − 50 ms, off at last
  word + 250 ms, never overlapping the next caption.
- **Phrase by hand** per format, stored with the narration script, and assert the phrases rejoin to the exact
  spoken text. Wide (16:9): up to ~50 characters. Narrow (4:5): up to ~33. Break at punctuation; never end a
  caption on "and", "for", "the", "each", and never leave a one-word orphan.

  ```json
  "captions": { "wide": ["We test fixed workloads for sandboxes and browsers,", "and publish the recorded samples,", "failures included."],
                "narrow": ["We test fixed workloads", "for sandboxes and browsers,", "and publish the recorded samples,", "failures included."] }
  ```
- **Style:** solid navy pill, white 600-weight text, 52–56 px, radius 18, centered. Fade 0.1 s with a 10 px rise.
- **Safe band:** 16:9 bottom 64 px offset, scene content stops 220 px above the bottom. 4:5 bottom 120 px offset
  (clear of platform UI), content stops 300 px above the bottom. No content ever enters the band.
- In HyperFrames, render each caption as its own element with opacity tweens at its times (seek-safe); don't
  swap text with callbacks.

## Formats

| Format | Canvas | Use | Notes |
|---|---|---|---|
| 16:9 | 1920×1080 | site, YouTube, decks | small text is unreadable at phone width; it's the desktop master |
| 4:5 | 1080×1350 | X/LinkedIn/Instagram feeds | **re-lay out**: stacked tiles, single-column cards, stacked tables |
| 1:1 | 1080×1080 | fallback feed | |
| 9:16 | 1080×1920 | Reels/Shorts/Stories | keep 250 px top/bottom clear of UI |

One template, layout by format class on `<html>` (`.f169`, `.f45`); motion code is shared. Sizes that read at a
390-pt phone width on a 1080-wide canvas: display 100–108 px, headings 60–76 px, body 32–36 px, labels ≥ 26 px,
captions 52 px. Secondary text in a dark-enough gray (#3e4a57 on #f8f9fb, ~7.5:1).

**Short cut (15–20 s):** hook → the single most credible proof (dated) → one call to action. Reuse narration lines.
