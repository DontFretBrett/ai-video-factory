---
name: music-video
description: Make music videos and lyric videos from a finished song, with timed lyrics, cuts on the beat, real lip sync where footage exists and kinetic typography elsewhere. Use when someone has a song, a music track, lyrics or performance footage.
---

# Music video

The finished song is the clock. Every cut, lyric and mouth refers to absolute time on that file.

Timing methods, effects and structure: [references/timing-and-effects.md](references/timing-and-effects.md).
Generated performers: [generative-video](../generative-video/SKILL.md).

## Workflow

1. **Freeze the master.** No edits to the song after this.
2. **Get timing for free first.** Look for embedded lyrics, separate the vocal (Demucs), then word times (Whisper) corrected
   against the real lyrics. Fit the beat grid over the whole song, not just the start.
3. **Map the song:** sections, drops, held notes, gaps. Give each section one visual idea, and let one thing grow across the song.
4. **Shot list** with no gaps: each shot's end frame is the next one's start frame.
5. **Singing shots first.** They carry the video. Then cutaways for held notes and instrumental breaks.
6. **Assemble** picture only over the untouched master.
7. **Check:** words readable on a phone, nothing over the mouth, cuts on phrases, [video-qa](../video-qa/SKILL.md).

## Rules

- The singer is visibly singing, in sync, from the first line. Mostly cutaways means it is not a performance video.
- Cut away on long held notes, where generated lips quiver.
- Cut between phrases or on bars with no word in them. Never mid-word.
- Never slide a singing clip to hide a glitch without checking sync again.
- No instrument close-ups. Loose strumming in a wider shot looks fine.
- No more than three full-screen flashes in any second.
- If you have real footage of the person playing or singing, use it. It is the part nobody else can generate.
