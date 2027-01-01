# QA checklist

Run all of it on the **encoded files**, not on source previews. [../../../scripts/qa.py](../../../scripts/qa.py) automates the measurable parts.

## Content and claims
- [ ] Every number on screen comes from the data step; list all digits rendered on screen and match them.
- [ ] Banned phrases absent (keep a per-project list: overclaims, rankings, "fastest", stale stats).
- [ ] Measurement dates visible where results are shown; scope stated (what was and wasn't measured).
- [ ] Mock UI labelled "Example"; examples obviously fictional where they could be mistaken for real records.
- [ ] No count-ups showing wrong values; no status shown before it's true (a "Run complete" pill before its 10/10).
- [ ] Call to action promises only what exists.

## Picture
- [ ] Frame 1 reads with no motion (thumbnail, muted autoplay).
- [ ] Last frame is the end card, not blank (measure: share of dark "ink" pixels > ~1 %).
- [ ] A frame from every scene, plus mid-transition frames, reviewed at a 390-pt phone width.
- [ ] Nothing collides with the header or the caption band; no clipped glyphs at rest; no single-word orphans.
- [ ] Engine check: 0 lint errors, 0 layout errors, all text WCAG AA.

## Sound (measured; you cannot hear)
- [ ] One stereo AAC stream, 48 kHz; duration matches the cut.
- [ ] Integrated loudness on target (−14 LUFS for YouTube) ±0.7, true peak ≤ −1 dBTP.
- [ ] Export audio aligned with the source mix (cross-correlate; expect 0 ms offset).
- [ ] Voice 10–14 dB over ducked music for every line.
- [ ] No short stray sound islands in the narration track (< 0.25 s, isolated by silence).
- [ ] Every one-shot music note is a tone of its chord (assertion in the score script).
- [ ] Every spoken second captioned; no caption without speech under it.

## Hand-over
- [ ] Temp frames and background processes gone (warm browsers, render workers).
- [ ] Say what was measured, and that tone/pronunciation/mix taste need a human listen.
- [ ] Never claim done on a step you skipped.
