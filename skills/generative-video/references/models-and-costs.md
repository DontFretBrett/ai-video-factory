# Models and costs

Checked December 2026 from the providers' public pages. **Prices, names and limits change often.** Open the model page before
a paid batch: `https://fal.ai/models/<endpoint>/llms.txt` has current inputs.

## What each step uses

| Step | Endpoint or model | Main inputs | List price |
|---|---|---|---|
| Scene with no fixed face | `minimax/h3-max/text-to-video` | prompt, duration, resolution, aspect_ratio | $0.05/s at 480p, $0.08/s at 768p, $0.16/s at 1080p |
| Animate an approved still | `minimax/h3-max/image-to-video` | prompt, image_url, optional end_image_url, duration, resolution, generate_audio | same |
| Talking or singing from a still | `minimax/h3-max/lip-sync/image-to-video` | image_url, audio_url, resolution, enable_transcription | same; 1.2x above 15 s; 5 s minimum |
| Guided by references | `minimax/h3-max/reference-to-video` | reference image, video and audio URLs | same, plus charges for large sets |
| Lip-sync existing footage | `fal-ai/sync-lipsync/v2` or `/v2/pro` | video_url, audio_url, sync_mode | about $0.05/s or $0.083/s, on top of the footage |
| New scene still from a portrait | `fal-ai/flux-2-pro/edit` | prompt, image_urls, image_size | about $0.03 for the first megapixel, $0.015 for each extra |
| Voices | ElevenLabs `eleven_multilingual_v2` (steady), `eleven_v3` / `eleven_v4` (expressive), Flash (cheap) | text, voice ID, settings | $0.08 per 1,000 characters; $0.04 for Flash |
| Word times, stem separation, editing | Whisper, Demucs, FFmpeg | your files | free |

## Rough totals at 768p

- 30-second sketch: about $2.40 of video, $4-6 with images, voices and some repairs.
- Three-minute music video: about $14 if every second works first time, realistically $20-30.
- Making footage and then lip-syncing it in a second pass can double the video cost.

## Limits worth knowing

- 768p is the sensible default. 480p is for tests. 1080p refines a 768p source and costs twice as much; upscaling a good
  768p edit during export usually looks fine.
- Output can run up to about 0.7 s longer than asked. Measure and trim.
- For singing or noisy audio set `enable_transcription` to `false`.
- The dedicated lip-sync model takes no motion prompt. For richer backgrounds, cut away to image-to-video shots.
- The face should be sharp, lit, mostly front-on, and at least about 12 % of the frame height. Keep hands away from the mouth.
- Direct lip sync from a still gave clearer mouth movement in our tests than adding lip sync to footage afterwards.
- Set `prompt_expansion_mode` to `disabled` when the model must not rewrite a tight prompt.
- Leave the safety checker on.

## Spending safely

- The estimate counts **billed** seconds: minimums, padding, second passes, references.
- A timeout is not a failure and not free. Fetch the saved request; do not submit again. No automatic retry loops.
- Log every take. Compare the log with the provider's usage page at the end.
- Download finished files promptly; result links expire.
- Keys live in `FAL_KEY` and `ELEVENLABS_API_KEY`. Never in prompts, logs or project files.
