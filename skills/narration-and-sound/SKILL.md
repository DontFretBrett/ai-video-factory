---
name: narration-and-sound
description: Script narration, choose and generate an AI voice, get word-level timings, write original music in code, design sound effects, and mix to platform loudness. Use when a video needs a voice-over, captions timed to speech, a music bed, effects, ducking or loudness fixes.
---

# Narration and sound

Sound decides whether a video feels professional. You cannot hear it, so you measure it and ask a person to listen once.

Details and recipes: [references/audio.md](references/audio.md).

## Voice

1. Write for the ear. Read it out: one breath per sentence. About 150 words a minute; 165 for list videos.
2. `scripts/voices.py sample` with three to five voices reading the **same line from this script**. The person picks by number.
3. `scripts/narrate.py cost narration.json`, get the number approved, then `prepare --max-chars N`. Takes are cached, so re-timing is free.
4. Spell hard names phonetically in `"say"`; captions keep the real spelling.
5. `words.json` now drives everything else: cuts, captions, headlines, effects.

Use stock or designed voices. Clone a voice only with that person's written permission.

## Music

- `scripts/score.py arrangement.json out.wav` writes an original bed: nothing to license, and it fits the cut exactly.
- Choose the tempo after you know the scene lengths, then put cuts on beats.
- Arrange for the story: thin under speech, lift on a turn, drop out before the biggest line. Silence is an effect.
- Every one-shot note must belong to the chord under it. The script refuses to write a wrong one.

## Effects

One per idea, tied to something on screen: a hit for a headline, a whoosh for a cut, a riser into a section. If you remove
one and nothing is lost, leave it out.

## Mix

`scripts/mix.py --voice … --music … --sfx … --out mix.wav`

| Measure | Target |
|---|---|
| Voice above music | 10-14 dB while someone speaks |
| Loudness | -14 LUFS for YouTube and social, -16 for a quiet web page |
| True peak in the finished file | -1 dBTP or lower (so about -2 in the mix) |
| Energy below 120 Hz | 20-30 % |

Clips from different sources: match each voice's loudness first, then treat them as one voice track.

**Bleeping a word:** silence the voice track from the first consonant to the last, put the tone over it, and check that the
isolated voice track really is silent there. Cover the mouth or the caption too if that matters to the person.
