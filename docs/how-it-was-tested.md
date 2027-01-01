# What has been tested

Honest status, so you know what to trust. Updated 2027-01-01.

| Part | Status |
|---|---|
| `examples/hello-video` | Rendered from a clean copy; passes every check in `qa.py` |
| `kits/cinematic-deck` | Builds in CI; the full browser check is run by hand before releases |
| `score`, `mix`, `qa`, `frame_diff`, `cut_clips`, `lipsync_check`, `export`, `smooth_move`, `thumbnail`, `sticker`, `new_project`, `check_repo` | Automated tests with synthetic pictures and sound |
| `narrate` | Cost limits, caching, captions and timing tested with a stand-in server. The approach has produced several finished videos |
| `voices`, `fal_job` | Spending limits and receipts tested with a stand-in server; **not** run against the paid services in this form |
| `clip_words`, `transcript_check` | Comparison logic tested. Transcription run on Apple silicon; the `faster-whisper` path is not tested |
| `commons_photos` | Licence filter tested; downloads depend on Wikimedia |
| `depth`, `mac/` cut-outs | Used by hand on macOS. Not tested elsewhere |
| Prices and model names | Copied from provider pages in December 2026. Expect them to be out of date |

Windows is not tested. WSL should work.
