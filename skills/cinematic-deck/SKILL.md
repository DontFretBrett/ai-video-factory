---
name: cinematic-deck
description: Build presentations that feel like short films. One full-window WebGL canvas with scenes, shader transitions and synthesised sound, shipped as a single HTML file or exported to video. Use for keynote-style decks, launch presentations, interactive explainers and code-only films.
---

# Cinematic deck

The engine, a four-scene demo, the audit tools and fifteen chapters of lessons live in
[kits/cinematic-deck](../../kits/cinematic-deck/README.md). Copy that folder into a new project; do not build inside the kit.

```bash
cp -R kits/cinematic-deck ~/decks/my-talk && cd ~/decks/my-talk
npm ci && npx playwright install chromium && npm run check     # proves the demo works on this machine before you change it
```

## Process

1. Read the kit's [CLAUDE.md](../../kits/cinematic-deck/CLAUDE.md) (rules for scene code) and
   [docs/11](../../kits/cinematic-deck/docs/11-workflow-with-claude.md) (the process).
2. **Beat sheet first:** 6-9 scenes, 2-4 beats each. What is said, the headline in ten words or fewer, what changes in the picture.
3. **One object per scene, where the shape is the claim.** 26 blades for 26 %. See [docs/08](../../kits/cinematic-deck/docs/08-narrative-craft.md).
4. **Skeleton deck** with plain backgrounds, so pacing is fixed before pictures exist.
5. **Hardest scene first.** After each change: `npm run build && npm run shoot -- --scene <id>`, then open the PNGs.
6. `npm run motion` and read the film strips. Every jump is either intended or a bug.
7. `npm run check`, then `npm run film` if they also want a video (it is silent; add sound with
   [narration-and-sound](../narration-and-sound/SKILL.md)).

## Rules that matter most

- A scene is a pure function of its beat progress and time. No timers, no unseeded randomness. That gives you Back,
  jump-to-scene, screenshots and video export for free.
- Nothing switches on in a single frame, and no hold is ever completely still.
- Shade in linear light, then one finishing pass. Dither the output to remove banding.
- Everything stays in one file with no network requests, so it opens from an e-mail or a USB stick.
- Respect reduced motion, give every beat a caption for screen readers, and check a phone-sized window.
