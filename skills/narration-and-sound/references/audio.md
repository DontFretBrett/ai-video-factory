# Audio: score, narration, mix

## Original score in code ([../../../scripts/score.py](../../../scripts/score.py))

No licensing, and it can be cut to the picture exactly.

- **Tempo grid first.** 120 BPM → 0.5 s beats, 2 s bars. Put every scene cut on a beat (ideally a bar).
  96 BPM → 2.5 s bars also works. Pick the tempo after you know the scene lengths.
- **Palette that worked:** detuned additive pad (3 voices × 8 harmonics, rolled off), quarter-note arpeggio
  of chord tones (eighths compete with narration), dotted-eighth ping-pong delay, sub bass on bar downbeats,
  half-time soft kick, quiet offbeat shaker, noise swells into cuts, low impacts on the big moments, a bell
  (inharmonic partials 1, 2, 2.76, 5.4, 8.93) on the logo moment, convolution reverb from a decaying noise tail.
- **Arrangement tells the story:** soft pad under the hook (Am → F asks a question), lift where the product
  answers, pull back for the sincere beat (independence, mission), resolve on the tonic for the end card.
- **Every accent is a chord tone.** Choose one-shot pitches from the chord sounding at that moment and assert it:

  ```python
  tones = {k: {n % 12 for n in v[1]} for k, v in CHORDS.items()}
  bad = [(t, m) for t, m in played if m % 12 not in tones[chord_at(t)]]
  assert not bad, bad
  ```
  A hand-picked B♭ over a G chord was the "wrong note" a listener caught.
- **Check balance by measurement.** Per-section RMS and band energy: < 120 Hz should be roughly 20–30 % of
  energy, not 75 % (boomy, and vanishes on phones). The lift into the main section should be 3–5 dB.

## Narration ([../../../scripts/narrate.py](../../../scripts/narrate.py))

- **Voice choice:** sample 3–5 candidates reading the *same* line, stitched into one clip with pauses, and let
  the person choose by number.
- **Model/settings:** `eleven_multilingual_v2`, stability 0.6, similarity 0.75, style 0.05, speed 0.95
  (speed 1.05 for one line that must fit).
- **Use `/v1/text-to-speech/{voice}/with-timestamps`.** Character alignment → word start/end times → exact
  caption timing and motion cues. Same cost as plain TTS.
- **Cache by `sha1(voice + text + settings + context)`.** Moving a line in time must not re-bill it; rewording must.
- **Trim every take to its last real word.** Speech segments via `silencedetect=n=-45dB:d=0.2`, ignore islands
  shorter than 0.25 s, cut 40 ms before the first word and 120 ms after the last, 20 ms fade in, 100 ms fade out.
  With `previous_text/next_text` context the model may start the next line's first sound at the end of the take.
- **Fit check:** measure where speech actually ends (not file length) against each line's window; fix overruns
  by tightening wording, moving the start, or a small per-line speed change.
- **Reuse recorded takes** when wording survives a revision; split a take at its natural pauses to reuse half of it.
- **Cost:** tell the person the character count before generating; check plan quota with `/v1/user/subscription`
  (free) and whether overage is possible.

## Mix ([../../../scripts/mix.py](../../../scripts/mix.py))

```
[voice] highpass=f=80, equalizer=f=3500:t=q:w=1:g=2, acompressor=threshold=-20dB:ratio=3:attack=5:release=120, volume=2.0 → split
[music] volume=0.5 → sidechaincompress(threshold=0.05, ratio=3, attack=30, release=600) keyed by voice
amix(normalize=0) → loudnorm=I=-14:TP=-2.5:LRA=9
```

Target **voice 10–14 dB above the ducked music** per line (measure it); 1–6 dB is muddy, 17–24 dB makes the
music vanish and pump. Integrated −14 LUFS for YouTube (−16 for quieter web video). Leave about 1 dB of extra peak room in the mix: the AAC encoder adds it back. Music-only cut: `loudnorm=I=-16:TP=-1.5:LRA=7`.
