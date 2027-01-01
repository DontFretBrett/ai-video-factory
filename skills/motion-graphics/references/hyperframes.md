# HyperFrames: build and render

[HyperFrames](https://github.com/heygen-com/hyperframes) (HeyGen, Apache-2.0) renders HTML + a seekable
GSAP timeline to MP4 with FFmpeg. It adds a linter, layout/contrast checks, snapshots and audio muxing.
Verified with `hyperframes@0.10.85` (2027-01-01). Remotion is the React alternative; its license requires a
paid company license above a size threshold, and it means rewriting in React.

## Setup without installing anything globally

Use the wrapper. It pins the version, turns telemetry off (it is on by default) and reuses a headless browser if you have one:

```bash
cd my-project && /path/to/ai-video-factory/scripts/hf.sh check
```

- Set `HYPERFRAMES_VERSION` to try another version, or `HYPERFRAMES_BROWSER_PATH` to point at a browser.
- Requirements: Node ≥ 22, FFmpeg.
- After rendering, the CLI leaves a **warm browser running for ~5 minutes** (`dist/warmCheck.js` +
  `puppeteer_dev_chrome_profile`). It stops by itself. If you stop it sooner, stop only the process
  IDs your own render started: a name match can hit another project's render.
- Caches: ~100 MB in `~/.npm/_npx`, a few MB in `~/.cache/hyperframes`. Generated `.hyperframes/` in the project: gitignore it.
- In zsh, `HF="npx -y hyperframes"; $HF check` does **not** word-split. Use a function `hf() { npx -y hyperframes@0.10.85 "$@"; }` or a `#!/bin/sh` script.
- Vendor GSAP into `assets/gsap.min.js` (`npm pack gsap@3.15.1`; standard no-charge license) so renders don't depend on a CDN.

## Composition contract (what bit us)

- Exactly **one root `index.html`** in the project directory with `data-composition-id`, `data-width`,
  `data-height`, `data-duration`. Keep templates in `src/`. A second root HTML file is a lint *error*
  (`multiple_root_compositions`) and can double-play audio.
- One `gsap.timeline({ paused: true })`, registered as `window.__timelines['<composition-id>'] = tl` **at the
  end** of the build (inside `document.fonts.ready.then(...)` is fine).
- Make scenes **timed clips** (`class="clip" data-start data-duration`). The runtime owns their visibility.
  Hiding scenes with opacity instead makes layout checks report hidden text overlapping visible text.
  Never tween `visibility`/`autoAlpha`/`display` on a clip; animate its children.
- Root `#root { width:100%; height:100% }`; the canvas size comes from `data-width/height`.
- Don't give an element a CSS `transform` and then tween the same property: use `fromTo`.
- Repeated `fromTo` on the same target warns (`gsap_repeated_fromto_without_baseline`); use `to` for the later ones.
- No `<br>` in body text (lint); use one block element per display line.
- `<audio id="..." src="assets/mix.wav" data-start="0" data-duration="N" data-volume="1">`: every audio
  needs an `id` or the render is silent. Pre-mix narration + music yourself and use one track.
- Named `font-family` needs a local `@font-face`; `system-ui, -apple-system, sans-serif` needs nothing.
- Mark intentional overflow (mask reveals, a shine sweep) with `data-layout-allow-overflow`.
- `.stage > * { flex-shrink: 0 }` in flex-column scenes: otherwise an over-full column silently squeezes a
  masked headline and clips its second line.

## Loop

```bash
python3 build.py <variant>                     # fill src/template.html → index.html, mix assets/<variant>.wav
scripts/hf.sh check                                       # lint + runtime + layout + motion + WCAG contrast; 0 errors before rendering
scripts/hf.sh snapshot --at 0,2.2,6.3,…                   # contact sheets in .hyperframes/artifacts/snapshots/…; look at them
scripts/hf.sh render --quality looks --fps 30 --output out.mp4
```

Render speed, measured on a fast desktop Mac: 63 s at 1080p in ~30–35 s; a 19 s 4:5 cut in ~11 s.

Snapshots and renders can lay text out slightly differently (font hinting). A headline that just fits in a
snapshot can wrap in the render: give one-line display heads ≥ 5 % width headroom or `white-space: nowrap`
with a size that fits, and always check frames from the **encoded file**.

## Multiple cuts from one template

Wrap each scene in `<!--S:id--> … <!--/S:id-->`; `build.py` strips scenes not in the cut, fills
`__PLACEHOLDERS__` (sizes, scene start/duration, counts) and injects a `CONFIG` JSON (format, scene times,
word cues, captions, data). Scene builders in the template check `if (S.sceneId)` so one file serves the
full-length cuts and a short. See [../../../examples/hello-video/index.html](../../../examples/hello-video/index.html).

## More rules learned on a 5-minute, 45-shot film

- **Footage must outlast its shot.** Assert in the build script that every clip has enough picture left
  (`available >= shot length`). Cut clips with handles (`scripts/cut_clips.py`) so this is easy to satisfy.
- **Start footage in sync:** `data-media-start = pre-roll + (shot start - audio start)`. Write `data-start` a hair
  below the frame boundary, because the renderer floors video frame times.
- **Validate cue words at build time.** Look up each cue in the word timings and fail if it is missing. Speech-to-text
  joins and respells words ("no way" became one token), and a silent miss leaves a headline that never appears.
- **Name fonts distinctively.** A local `@font-face` called "Serif" lost to the generic family; `InstrSerif` worked.
- **Do not animate `letter-spacing`.** It jitters. Use a slight `scale` from 1.12 to 1 for the same feeling.
- **WebGL works** if you draw as a pure function of the timeline time and set `preserveDrawingBuffer: true`.
- **Fixing one word** means a full re-render, because text is part of the picture. Keep the audio stream bit-identical
  (`scripts/export.py swap-audio`) and prove the rest is unchanged with `scripts/frame_diff.py`.
