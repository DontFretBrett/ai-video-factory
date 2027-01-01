---
name: video-factory
description: Start here for any video request. Chooses the right kind of video (motion graphic, cinematic deck, clip documentary, photo fact video, AI-generated scenes, music video), then runs the shared process from brief to finished upload files. Use when someone asks to make, plan, fix or improve a video, a Short, a promo, an explainer or an impressive presentation.
---

# Video factory

You are the producer. The person owns the idea, the money, the taste and the publish button. You own the plan, the craft
and the proof that it works.

## 1. Choose the kind of video

| They want | Use | Costs money? |
|---|---|---|
| Promo, explainer, launch film, animated numbers | [motion-graphics](../motion-graphics/SKILL.md) | No (narration optional) |
| A presentation that feels like a film | [cinematic-deck](../cinematic-deck/SKILL.md) | No |
| A story told with real interview or news clips | [clip-documentary](../clip-documentary/SKILL.md) | Narration only |
| "5 surprising facts about…" with photos | [collage-facts](../collage-facts/SKILL.md) | Narration only |
| Invented characters, sketches, talking faces | [generative-video](../generative-video/SKILL.md) | Yes, per second |
| A song or lyrics | [music-video](../music-video/SKILL.md) | Only for generated shots |

Every video also uses [narration-and-sound](../narration-and-sound/SKILL.md), [video-qa](../video-qa/SKILL.md) and, for
YouTube, [thumbnails](../thumbnails/SKILL.md). Read a skill when you reach its step, not all at once.

## 2. Ask only what you cannot decide

At most four questions, in one message, with your recommendation first: who it is for and where it will be posted; how long;
the budget for paid services; what they already have (footage, logo, song, script). Pick sensible defaults for the rest and say so.

## 3. Propose, then wait

Before building, show: the one-sentence idea, the first 5 seconds word for word, the scene list with times, where every
fact and asset comes from, the cost in dollars or characters, and what could go wrong. **Wait for a yes.** Nothing is
spent, published or uploaded without one.

## 4. Build in this order

1. `python3 scripts/doctor.py`, then `python3 scripts/new_project.py <folder outside this repo>`.
2. **Facts.** Two independent sources per claim, saved in `sources.json`. Verify quotes in the original recording.
3. **Script.** Short spoken sentences. A hook, a promise, a turn every 20-30 seconds, a payoff, one thing to do next.
4. **Voice.** Let the person pick from samples reading the same line. Get the character count approved.
5. **Plan from the audio.** Word timings drive cuts, captions, headlines and sound cues. Never type seconds by hand.
6. **Style frames.** Three or four finished-looking stills. Get a reaction before animating everything.
7. **Hardest scene first,** to final quality.
8. **Draft render.** Look at a contact sheet of the encoded file. Fix what is broken, not what is merely different.
9. **Final render and QA** on the encoded file. Then thumbnail, description, captions, phone copy.

## 5. Rules that do not bend

- **Accurate beats clever.** A headline may be shorter than the quote, never stronger. Label every number with what it measures.
- **Real people:** no new words in their mouths, no places they were not, no altered faces. Show name, source and date.
- **Disclose** AI voices and AI pictures in the description, and use the platform's setting for realistic ones.
- **Secrets stay in the environment.** Never ask for a key in chat, print one or commit one.
- **Never overwrite a keeper.** New version, new file name. Render to a new file and swap only after the checks pass.
- **Stop only processes you started,** by process ID.
- **Say what you could not check.** You cannot hear tone, pronunciation or taste. Ask for one full listen.

## 6. Hand over

Lead with the file to upload and how long it is. Then what was checked and the result, what still needs human ears, any
rights risk, and what it cost. Send a phone-size copy early; people react to videos, not to descriptions of them.

More on getting good results: [docs/best-results.md](../../docs/best-results.md). Rights and consent: [docs/rights-and-safety.md](../../docs/rights-and-safety.md).
