# Music videos: timing, sync and effects

Learned on a 30 s sample and a full 3:20 song: real lip sync where performance footage exists, kinetic typography
everywhere else.

## Get timing from the files before paying for anything
- **Some AI music exports carry timed lyrics** (Suno does) as a `mov_text` subtitle stream and a `lyrics` tag:
  `ffmpeg -i song.m4a -map 0:s:0 lyrics.srt`. Line starts are reliable anchors (the chorus line landed exactly
  on the bar downbeat). End times are not: the last line of a section can run 10 s past the vocal.
- **Locate a performance clip in the song** by cross-correlating its audio with the song (mono, 4 kHz, FFT
  correlation normalised by local energy). A score ≥ 0.99 means the clip's mouth movement is already in sync
  at that offset. Then mute the clip and use the song as the soundtrack.
- **Tempo:** spectral-flux onsets; hi-hat inter-onset intervals reveal the subdivision (0.1875 s eighths →
  160 BPM drum and bass, 80 BPM half-time, 3.0 s bars that matched the lyric lines). Fit period + phase by
  maximising onset energy on the grid; find the downbeat from where the chorus line starts.
- **Drum hits for effects:** take kick (30–120 Hz) and snare-body (180–400 Hz) flux peaks directly (top 2.5 %,
  ≥ 0.3 s apart) rather than assuming a pattern; breakbeats don't sit on a simple grid.
- **Word timing** without a vocal stem is unreliable from onsets in a dense mix. Use line anchors and spread words
  by syllable count over ≤ ~one bar (`0.82 × min(line, next line, 3.3 s)`). For exact word timing, a speech-to-text
  pass with word timestamps is the upgrade (costs credits; ask first).

## Lip sync, honestly
- Real lip sync only exists where you have performance footage aligned to the song. Don't fake a mouth on a
  still. Outside the footage, the vocal drives typography (words pop as sung, karaoke lighting).
- **Verify the engine's footage timing** with a throwaway composition: the same `<video data-start>` with no
  transforms, snapshot a few times, correlate against source frames at ±4 frames. Expect a best match within 1
  frame (≤ 42 ms at 24 fps) with a score of ~0.9999. Transformed frames (sway, zoom) correlate too flatly to judge.
- Put the `<video>` in an untimed wrapper and animate the wrapper (scale ≥ 1.08 so a ±1–2° sway never shows edges).

## Structure that worked for 30 s
build (pre-chorus, kinetic type on a blurred still from the footage) → white-flash drop on the downbeat into
the performer → spin-out on the lyric that says so ("round and round") → typography vortex (SVG `textPath`
rings rotating, decelerating with `power3.out`) → final line shown slightly ahead of the voice so it completes
before the window ends, small title, audio fade over the last 1.2 s.

## Effects (all seek-safe)
- Kick → camera pulse `scale +0.025` in 0.06 s, back in 0.3 s. Snare → RGB split via a CSS variable in
  `text-shadow` (`--rgb` 9 → 0 over 0.28 s, `immediateRender: false` on repeats).
- Loose sway: rotation ±1.2–3° `sine.inOut` yoyo over one bar, finite repeats; words entering with random tilt
  (seeded PRNG), falling with `power2.in` when the next line arrives.
- Film grain: SVG `feTurbulence` data-URI layer moved with `ease: 'steps(240)'`. Bokeh: seeded radial-gradient
  circles drifting on `sine.inOut`.
- Mark decorative text (outline marquees, ring lettering) with `data-layout-ignore aria-hidden="true"` so
  layout/contrast checks audit only real lyrics. Don't tween `letterSpacing` (lint error: it stutters).
- Centre stacked lyric lines with a grid parent (`display:grid; place-items:center; .line{grid-area:1/1}`):
  absolutely positioned children of a centred flex box start at the centre and run off-frame.

## Full-length build (3:20)
- Structure the arrangement first: bass dropouts mark the drops and chorus entries; a half-time chorus or a quiet
  bridge half changes the graphic language. Give every section its own idea and let one parameter (an intensity
  curve) escalate sway, colour split and particle density across the song, then calm down for the outro.
- Recurring motif with variations: the wordmark is neon (chorus 1), assembled from confetti particles (chorus 2),
  chrome with a light sweep (final chorus), and a dimming neon sign at dawn (outro). Spins on every "round and round"
  grow each time (−160° → +170° → −240° with zoom).
- Particle text: sample glyph pixels from an offscreen canvas (`fillText` → `getImageData`), then assemble / hold /
  burst as pure functions of time. Works for wordmarks and for dissolving a lyric into glitter.
- Lip sync measured without face tracking (frame-difference or mouth darkness vs vocal envelope) was too noisy to act
  on; verify placement against the source edit frame-by-frame instead and never slip a lip-sync shot on a guess.
