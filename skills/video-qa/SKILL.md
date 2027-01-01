---
name: video-qa
description: Check a finished video before anyone posts it. Measures size, length, loudness, sync, black gaps, freezes, captions and lip sync, compares the spoken words with the script, and reviews contact sheets. Use before delivering any render, after any fix, or when someone says a video looks or sounds wrong.
---

# Video QA

Check the **encoded file**, not the preview. If a check did not run, say so.

Full list: [references/qa-checklist.md](references/qa-checklist.md). What went wrong before and the rule it left behind:
[references/lessons.md](references/lessons.md).

## Run these, in parallel where you can

```bash
python3 scripts/qa.py final.mp4 --size 1920x1080 --duration 315.9 --soundtrack mix.wav
python3 scripts/lipsync_check.py final.mp4 checks.json
uvx --python 3.12 --with numpy --from mlx-whisper python scripts/transcript_check.py final.mp4 script.txt
ffmpeg -v error -i final.mp4 -vf "fps=1/2,scale=384:-2,tile=8x5" -frames:v 1 build/sheet.jpg      # then LOOK at it
```

For a longer video make several sheets. Also look at the first frame, both sides of every cut, and a phone-width frame.

## Reading the results

- **A failed check is a question.** Look at the moment before you change anything. A "freeze" can be a designed hold.
- **Transcript differences are leads.** Names and numbers are often just spelled differently. Listen to the rest.
- **Lip sync:** within 2 frames is good. A low match strength means "could not tell".
- **Speech-to-text is not a witness for spelling.** For jargon and names, check the meaning and an outside source.

## After a fix

1. Change only the broken thing. Diff the generated page or project file to prove it.
2. Render to a new file name.
3. `python3 scripts/frame_diff.py before.mp4 after.mp4`: only the intended moment should differ.
4. Re-run the checks, then swap the files. Keep the old one until the person is happy.

## What you cannot judge

Tone, pronunciation, humour, whether the music fits. Ask for one full listen with headphones, and name the two or three
moments most worth attention.
