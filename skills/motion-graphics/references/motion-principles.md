# Motion principles

Distilled from the LottieFiles motion-design skill (timing, easing, choreography, Disney principles) and what
held up in production. GSAP names are used; any engine with seekable timelines works.

## Pick one personality

| Archetype | Duration | Easing | Overshoot | Use for |
|---|---|---|---|---|
| Premium | 350–700 ms | `power3.out` in, `power2.in` out | 0 % | brands, products, data |
| Corporate | 200–400 ms | `power2.out` | 0–3 % | dashboards, UI walkthroughs |
| Playful | 150–300 ms | `back.out(1.7)` | 10–20 % | consumer, illustration |
| Energetic | 100–250 ms | `expo.out` | 15–30 % | sizzle reels, sports |

Define three constants and use them for ~80 % of moves: a signature entrance ease, a duration palette
(quick 0.35 / standard 0.6 / slow 1.0), and one entrance pattern.

```js
const IN = 'power3.out', OUT = 'power2.in', SOFT = 'sine.inOut';
const Q = .35, STD = .6;
```

## Rules that keep it from looking cheap

- **Never linear for spatial movement.** Linear only for continuous ambient drift.
- **Entrance decelerates, exit accelerates,** and exits are 30–50 % shorter than entrances.
- **Never opacity-only for things that matter.** Pair opacity with 16–40 px of travel or a scale from 0.9–0.96.
- **Three layers per scene:** primary (headline), secondary (cards, icons, chart marks), ambient (background).
  A flat scene is missing a layer.
- **1/3 rules:** no move travels more than a third of the frame without a keyframe; with 3+ elements, no more
  than a third moving at once.
- **Stagger budget:** 50–120 ms per item, under 500 ms total. Data grids: use a wave (`stagger: {grid, from:0, amount:.45}`).
- **Lead with the hero.** The thing the viewer should read first moves first.

## Patterns that worked

**Line-mask headline reveal.** Each line in an `overflow:hidden` wrapper; the line slides up from
`yPercent: 108`. Stagger lines by 0.1–0.12 s. Exit by lifting to `yPercent: -108` with `OUT`. Give the mask
`padding-bottom: .12em; margin-bottom: -.12em` so descenders aren't clipped at rest.

```js
tl.fromTo('.lineA', { yPercent: 108 }, { yPercent: 0, duration: .7, ease: IN, stagger: .1 }, t);
```

**Card grows from its icon.** Reveal a card with `clipPath: inset(0 100% 0 0 round R)` → `inset(0 0% 0 0 round R)`
over 0.75 s while its title slides 20 px in from the left 0.25 s later (follow-through).

**Cue to the word.** With word timestamps, start the element ~0.3–0.5 s before the word lands
(`cue - .35`). The eye arrives as the ear does.

**Stamp.** Status pills: `scale 1.35 → 1`, `back.out(1.6)`, with a brief background flash on the row (`opacity .9 → 0` over 0.8 s).

**Draw-on check.** SVG circle then tick via `strokeDasharray/strokeDashoffset` (`getTotalLength()`), circle 0.6 s, tick 0.35 s after.

**Continuity transition.** Measure a source element and a destination slot with `getBoundingClientRect()`
(layout is available while a clip is hidden by visibility), fly a duplicate with `power3.inOut` over ~0.9 s,
then hand over to the slot's own element once its container has opened. Good for "five options → the two
that matter".

**Logo assembly.** Mark scales in from 0.6; its parts arrive from four directions (±40 px) with 60 ms stagger;
the accent part lands last with a small overshoot, on a music hit; the wordmark reveals with a left-to-right
`clipPath` wipe.

**Camera push-in.** Scale each scene's children `1 → 1.015–1.035` over the scene with `SOFT`, origin ~`40% 45%`.
Skip it on scenes where an element must align pixel-perfectly with something outside the scene.

**Ambient.** Background dot grid drifting ~48 px over the piece (linear is fine here), a soft radial glow moving
on `SOFT`. Subtle: if you notice it, it's too much.

**Highlight as narration names things.** Lift the named tile 10–12 px (or nudge sideways in a list), tint its
border toward the accent, pop its icon `scale 1.08` with `back.out(2)`, then settle after ~1 s.

## What to avoid

- Fading the hook up from a blank frame. Autoplay is muted; frame 1 is the thumbnail. It must read.
- Count-ups from 0 that display wrong totals for a second.
- Everything entering at once, or the same move on every element.
- Tweening an element's CSS-set `transform` (use `fromTo` with the start state in the tween).
- Exits on the final scene. The end card holds to the last frame.
