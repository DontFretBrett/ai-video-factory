---
name: generative-video
description: Make videos from AI-generated shots with consistent characters and voices, including sketches, talking heads, singing and lip sync, using paid services such as fal.ai and ElevenLabs within a fixed budget. Use when someone wants invented scenes or characters, a comedy sketch, an AI actor, or asks about image-to-video and lip-sync models.
---

# Generative video

Generated seconds cost money and most mistakes are made before the first one. Lock everything, then render.

- Models, inputs, limits and prices: [references/models-and-costs.md](references/models-and-costs.md) (check them again before paying)
- Prompt patterns: [references/prompts.md](references/prompts.md)
- Joining, trimming and exporting: [references/ffmpeg-recipes.md](references/ffmpeg-recipes.md)

## Order of work

1. **Lock** faces, clothes, props, room layout, exact dialogue and which voice belongs to whom, in `project.json`.
2. **Reference stills.** Approve one portrait per character, then make every scene still from that portrait. Fixing a
   still costs cents; fixing a clip costs dollars. Never use an edited generation as the new identity source.
3. **Voices first.** Generate every line with one voice ID per character and listen for doubled or skipped words.
   Writing "same voice" in a prompt does not lock a voice.
4. **Estimate and get approval:** billed seconds, minimum lengths, second passes, images, plus 20 % for repairs.
5. **One test shot** before the batch. Look at it with the person.
6. **Render** with `scripts/fal_job.py`. It checks the budget, saves a receipt first and never submits twice.
7. **Lip sync** from the real audio with a dedicated lip-sync model. A supplied soundtrack is not the same as lip sync.
8. **Assemble** picture only, then lay one continuous audio track underneath.
9. **Review** every second. Repair only broken shots, within the reserve.

## Quality rules

- **One mouth at a time.** Only the speaker moves their lips, including in split screens, phone calls and reactions.
  Prefer alternating single shots. In a two-shot, lip-sync a crop of the speaker and composite it back.
- **Takes of about 15 seconds or less,** cut between phrases, never mid-word.
- **Say exactly who is in frame, and that nobody else is.** Models add strangers, reflections and extra couples.
- **Objects:** cups stay put, laptop screens face their user, documents face the reader, hands stay out of close-ups.
- **No generated lettering.** Add signs, screens and captions in the edit.
- **Camera moves are slow and smooth.** Energy comes from cuts, places and light, not shake. Use `scripts/smooth_move.py` for stills.
- **Restart from a sharp still** for each shot. Chaining last frames softens faces.
- **Check the whole length of every clip** for a face, dress or hairstyle that drifts.

## Sketches

Start from a situation people recognise. Escalate quickly, and let everyone react as if it were normal. Put the exact
pause in the audio, because generated clips rush. Do not explain the joke, and do not cut off the last reaction.

## People

Original fictional adults are the safest cast. Use a real person's face or voice only with their permission. Keep children out.
Turn on the platform's altered-content label for realistic footage.
