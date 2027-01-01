# Troubleshooting

| Problem | Likely cause and fix |
|---|---|
| `No matching distribution` for numpy or Pillow | Your Python is older than 3.12. Install a current one, then recreate `.venv` |
| Nothing renders, empty output | In zsh `$CMD args` does not split words. Use `scripts/hf.sh` |
| "multiple root compositions" | Two HTML files in the project root. Keep templates in `src/` |
| Headline never appears | Its cue word is missing from the timings. Fail the build on missing cues |
| Headline wraps only in the final render | Too tight. Leave 5 % width or set `white-space: nowrap` |
| Clip freezes on its last frame | Footage ends before the shot. Re-cut with a longer `--after` |
| Lips drift | Every time must come from one master clock. Do not add up rounded durations |
| Silent video | `<audio>` needs an `id`, and the file must exist before rendering |
| Voice muddy | Under 10 dB above the music. Lower `--music-gain` |
| Peaks fail only after export | AAC adds about 1 dB. Mix to -2.5 dBTP |
| ElevenLabs rejects the format | Your plan may not include it. Use `mp3_44100_128` |
| ElevenLabs re-bills a line you did not change | The previous line is part of its context. Settle the script before generating |
| Transcription has wrong jargon | Use `--prompt` with the right terms, and check the meaning |
| Everything prints as one clip | A transcription tool wrote every result to one file name. Use `scripts/clip_words.py` |
| Cut-out edge flickers | Keep the original footage underneath the cut-out, same position |
| Parallax tears around objects | Too much camera movement. Stay under about 8 %, and blur the depth map |
| Plays on a computer but not a phone | H.264, `yuv420p`, AAC, `+faststart`. `scripts/export.py phone` does this |
| Disk fills up | `build/`, `.hyperframes/` and old exports. Keep the finals and the sources |
