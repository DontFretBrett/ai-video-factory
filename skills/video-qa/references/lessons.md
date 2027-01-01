# Lessons (defects that happened, how they were caught, the rule that prevents them)

| Defect | Caught by | Rule |
|---|---|---|
| A "wrong note" in the score: a B♭ pluck over a G6/9 chord (B natural) | the listener | Draw every accent pitch from the chord under it; assert in code |
| A clipped "S" after "dated pricing": TTS started the next line's first word | the listener | Trim each take after its last real word; detect sub-0.25 s islands |
| Music bass ate ~75 % of the energy | band-energy measurement | Low end ~20–30 %; measure per section |
| Voice only 1–6 dB over music; then 17–24 dB after over-correction | per-line ratio measurement | Aim for 10–14 dB; measure, don't guess |
| Wordmark overflowed the frame on the intro | contact-sheet review | Measure text only while its scene is displayed (or use the engine's layout) |
| "Run complete" pills shown while samples still counted up | encoded-frame review | Status appears only after the thing is true |
| A mock screen showed "32" and "48" while the narration said 40 | reviewer | No hand-typed numbers; data step with assertions; no count-ups |
| "Same conditions / same starting line" overclaimed a benchmark | reviewer | Write claims from the method doc; scope and date them |
| Silent 4-second logo fade at the start; feeds autoplay muted | reviewer | Hook readable on frame 1; logo lockup at the end |
| A mock card read as a real record | own review | Label mock UI "Example record" |
| A dense results scene ran into the header and the captions | contact sheet | Reserve a caption band; split dense scenes into columns |
| Secondary text ~9–10 pt on a phone | phone-width review | 4:5 body ≥ 32 px; labels ≥ 26 px |
| Headline wrapped in the render but not in snapshots ("tools." alone) | phone review of the encoded file | ≥ 5 % headroom or nowrap; check encoded frames |
| Overfull flex column clipped a masked headline's second line | snapshot | `.stage > * { flex-shrink: 0 }` |
| Hidden scenes flagged as overlapping text | engine layout check | Scenes are timed clips; runtime owns visibility |
| A template next to index.html = two root compositions | engine lint | One root per project; templates in `src/` |
| zsh didn't word-split `$HF` so commands silently didn't run | empty output | Use a shell function or `/bin/sh` script; treat empty output as failure |
| Engine left a warm headless browser running | process check after render | Check for it before handing over; stop only process IDs you started |
| Accidentally launched a full render in the background with `&` | process list | Never background with `&` inside compound commands; check `pgrep` |
| Graded footage came out washed magenta | draft vs grade side by side | ffmpeg `blend` in YUV tints chroma; `format=gbrp` before a screen/glow blend |
| Frame tilted 30° in snapshots after a spin transition | per-time probe of the camera transform | A per-frame `onUpdate` driver reads tweened values one seek late; compute camera values as pure functions of time |
| AI cutaway showed a different woman / different dress mid-clip | frame strip across each clip | Check every generated clip for character drift across its whole length; use only on-model spans |
| Draft cuts sat 50–90 ms off the beat | cut times vs a grid fitted on the instrumental stem | Re-cut free (non-lip-sync) sections on the grid; at 24 fps a 160 BPM half-time beat is exactly 18 frames |
| Full-length base silently came out 9.75 s short | frame count after every ffmpeg stage | `split` → per-branch `trim` → `concat` overflows filter buffers and drops frames (hidden at `-loglevel error`); render the edit once, grade ranges as separate passes, join with the concat demuxer |
| `trim=start_frame/end_frame` returned the wrong number of frames | frame counts | Trim by exact timestamps (`start=frame/fps`) instead |
| Tempo looked like 160 BPM but drifted half a beat by the outro | per-25 s phase fits, then least-squares on onsets | Fit the grid over the whole song; AI-generated songs can have fractional tempos (160.42) |
| Camera "tracks" of 500+ px on locked-off shots | checking a static region (window, wall) directly | Phase correlation follows confetti, hair and water; only trust tracks verified on static scenery |
| A reveal only set in `fromTo` from-vars stayed hidden in render workers | HyperFrames lint `gsap_cold_seek_hidden_fromto_missing_reveal` | Make elements visible with an explicit `tl.set` before the tween |
| Character drift (different hair/face) in AI shots that must stay | frame strips | A stylised monochrome "dream" grade (luma → duotone) hides hair-colour drift and reads as art direction |
| Lip-sync clips showed 1 frame late in HyperFrames | a calibration clip whose brightness encodes the frame number | The renderer floors video frame times: write `data-start` truncated to just below the 24 fps frame boundary (37.66666, not 37.66667) |
| A sync check reported −1 frame that wasn't real | re-measuring with `select=between(n,…)` | `ffmpeg -ss` rounds at frame boundaries; measure with exact frame-number selection |
| Prints ghosted through crossfades in a photo montage | snapshots exactly at the cut | Crossfade only the backgrounds; put prints on their own layer that lands at the cut and lifts away just before the next |
| A headline said "obliterated"; the speaker used the field's own term, "abliterated" | a viewer who knew the topic | Speech-to-text picks the common word. Check every term of art against its meaning in the sentence, never against the model's confidence |
| A search for the misspelling missed the animation cues, which looked words up by spelling | comparing the rebuilt page with "old page + word replaced" | After a text fix, prove that only the text changed before you render |
| A swear-word bleep let the first consonant through | transcribing the final mix, then a 20 ms loudness table | Mute the voice bus under the bleep from the consonant, not the vowel; confirm the voice track reads silent there |
| The transcriber still "heard" the bleeped word | transcribing the voice track alone | A language model fills gaps from context; test the isolated track |
| Interview clips ran out before their shots ended | watching the encoded draft | Cut with handles and assert picture length at build time |
| "It's here" overstated a speaker who had said 50/50 | rereading the quote next to the headline | Headlines may be shorter than the quote, never stronger |
| A quote in the research notes belonged to the interviewer | listening to the source | Verify every quote and its speaker in the footage before it enters the script |
| A thumbnail set two forecasts of different things against each other | the owner | Label each number with what it measures; no false "versus" |
| True peak passed in the mix and failed in the export | measuring the encoded file | Leave about 1 dB of room; AAC adds peaks |
| Two takes of a word-level cue list went stale after re-timing | a build-time assertion | Cues come from word timings by name, never typed seconds |

The meta-lesson: the person will notice what you didn't measure. Measure audio you can't hear, look at the
encoded frames you didn't watch, and say plainly which checks a human still has to do.
