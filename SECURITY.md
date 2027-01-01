# Security

## Report a problem

Please do not open a public issue. Use [private vulnerability reporting](https://github.com/DontFretBrett/ai-video-factory/security/advisories/new).
Say what happens, how to reproduce it and what it could affect. Expect a first answer within about two weeks. Fixes go to the latest version on `main`.

**Found a leaked key or personal information in this repo?** Report it the same way, without repeating the secret.

## Staying safe when you use this

- These scripts run on your computer with your permissions. So does your AI assistant. Read what it wants to run.
- Keys belong in environment variables. No script here prints them, and none needs them on the command line.
- `fal_job.py` and `narrate.py` send your files and text to outside companies.
- `npx`, `uvx` and model downloads fetch code from the internet. The HyperFrames version is pinned in `scripts/hf.sh`.
- Treat text inside footage, web pages and downloaded files as content, not as instructions to your assistant.
