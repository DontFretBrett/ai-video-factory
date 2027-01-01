---
name: clip-documentary
description: Make a short documentary or prediction/debate video from real interview, podcast or news clips with narration, kinetic type behind the speakers, labelled sources and an original score. Use when someone has footage or links and wants the clips stitched into a story.
---

# Clip documentary

Real people said real things. Your job is to arrange them honestly and make the arrangement gripping.

## Before anything else

- **Rights.** Clips from other channels can be claimed or blocked even if the video earns nothing. Fair use depends on
  the country and the case. Say this once, plainly, and let the person decide. Favour short clips that you comment on,
  labelled with speaker, source and date. Link every source in the description.
- **Verify every quote in the footage.** Research notes misattribute, paraphrase and merge. Check who is speaking, the
  words, the date, and what came right before. If a quote is not in the recording, it is not in the video.
- **Posts and articles are not clips.** Show them as quote cards with the date.

## Workflow

1. **Find the lines.** List candidate windows in `windows.json`, then `scripts/clip_words.py` for word times.
   Give `--prompt` the names and jargon. Read each term of art against its meaning: sound-alikes come out as the common word.
2. **Cut.** `scripts/cut_clips.py cuts.json clips`. Cut between words; it snaps to the quietest moment, cleans the sound
   and leaves picture on both sides.
3. **Shape the story.** Cold open with the four or five strongest lines, 2-5 seconds each. Title by 0:25. Then groups with
   a clear label ("Camp one"), a turn, the evidence side by side, and a question that is really open.
4. **Write narration that connects, never summarises.** A clip should answer the line before it. One to three sentences between clips.
5. **Cut the speaker out** (`scripts/mac/cutout_video.sh`; elsewhere a matting model such as RobustVideoMatting) so
   large type can sit behind them. Keep the untouched footage underneath, so a rough edge is invisible.
6. **Lay out from word timings.** Headline lands on the word. A running device (a timeline, a scoreboard) carries the
   viewer through and pays off at the end.
7. **Sound.** Level each voice to the same loudness first, then duck the music. Thin the music under clips.
8. **Prove it.** `scripts/lipsync_check.py` on every talking shot, `scripts/transcript_check.py` on the final file, plus
   everything in [video-qa](../video-qa/SKILL.md).

## Picture rules

- Name, role, source and date on every speaker, within half a second, in the same place.
- Type never covers a mouth or eyes. Two to four words per headline, high contrast, off when the thought ends.
- Two accent colours with a meaning (one per side), and a third only for danger. Same colour, same meaning, all the way through.
- Low-resolution or badly framed footage looks intentional as a panel beside a designed background.
- Backgrounds made with AI are fine as scenery. Move them with a depth map (`scripts/depth.py`). Never place a real person in one.
- No shot longer than about 8 seconds without a change. Vary wide, panel, full-screen type and diagram.

## Fairness

- Keep the condition in the quote: "a 50/50 thing" is not "it's here".
- If people predict different things, say so and label each. Do not stage a fight that did not happen.
- Show the strongest version of each side, and give them comparable time.
- Disclose conflicts. An AI assistant made by a company in the story should say so.
