# AI Video Factory

**Skills, scripts and hard-won lessons that turn an AI coding assistant into a small video studio.**

Ask in plain English. Your assistant plans, writes, scores, animates, renders and checks the video. You approve the idea,
the spending and the result.

[![CI](https://github.com/DontFretBrett/ai-video-factory/actions/workflows/ci.yml/badge.svg)](https://github.com/DontFretBrett/ai-video-factory/actions/workflows/ci.yml)
[![Licence: MIT](https://img.shields.io/badge/licence-MIT-blue.svg)](LICENSE)

![The 16-second example video: No camera. No editor. Just a sentence.](docs/img/hello-video.webp)

*The example video, rendered by this repo: one HTML file, music written in code, no API keys. Yours to copy from [examples/hello-video](examples/hello-video/README.md).*

![Scenes from the cinematic deck kit](kits/cinematic-deck/docs/img/starter-contact.png)

*The cinematic deck kit: a presentation that behaves like a film.*

## What you can make

| Kind | Example request | Paid services |
|---|---|---|
| [Motion graphic](skills/motion-graphics/SKILL.md) | "A 60-second promo for my app, from its real website" | None |
| [Cinematic deck](skills/cinematic-deck/SKILL.md) | "A talk about coral reefs that feels like a short film" | None |
| [Clip documentary](skills/clip-documentary/SKILL.md) | "Five minutes from these interviews about the future of work" | Narration |
| [Fact video](skills/collage-facts/SKILL.md) | "Six facts about the Moon landing that sound fake" | Narration |
| [AI-generated scenes](skills/generative-video/SKILL.md) | "A sketch where two robots do a performance review" | Per second of video |
| [Music video](skills/music-video/SKILL.md) | "A lyric video for this song" | Only generated shots |

Supporting skills: [narration and sound](skills/narration-and-sound/SKILL.md), [thumbnails and titles](skills/thumbnails/SKILL.md),
[video QA](skills/video-qa/SKILL.md). The [video-factory](skills/video-factory/SKILL.md) skill picks the right one.

## Get started

**You need** [Node 22+](https://nodejs.org), Python 3.12+, [FFmpeg](https://ffmpeg.org) and an AI coding assistant that can run commands.

```bash
git clone https://github.com/DontFretBrett/ai-video-factory.git
cd ai-video-factory
python3 -m venv .venv && . .venv/bin/activate   # needs Python 3.12 or newer: check with python3 --version
python3 -m pip install -r requirements.txt
python3 scripts/doctor.py                      # says what is ready and what is missing
bash examples/hello-video/make.sh              # renders a 16-second video to prove it all works
```

The Python that comes with macOS is too old. `brew install python` gets a current one. Activate `.venv` in each new terminal
before you run a script.

### Connect your assistant

**Claude Code**, as a plugin:

```text
/plugin marketplace add DontFretBrett/ai-video-factory
/plugin install ai-video-factory@ai-video-factory
```

Or open Claude Code inside the cloned folder; it reads `CLAUDE.md` by itself.

**Codex, Cursor, Gemini CLI and others:** open the folder. `AGENTS.md` tells them where everything is. The skills follow the
open [Agent Skills](https://agentskills.io) format.

**A chat assistant without a computer** can still use `skills/*/SKILL.md` for scripts, plans and prompts. It cannot render.

### Make your first video

```text
Follow the video-factory skill. I want a 60-second video about [topic] for [audience], posted on [place].
I have [footage / photos / a website / nothing]. Budget: $0.
Show me the plan, the first five seconds and the cost before you build anything.
```

## Get the best results

1. **Say who it is for and what they should feel.** That one sentence changes everything after it.
2. **Put the strangest true thing first.** You have about three seconds.
3. **Approve the script before the voice, and the style frames before the animation.** Changes get more expensive at each step.
4. **Be blunt, and point at times.** "At 2:47 that word is wrong" gets a precise fix.
5. **Trust measurements for sync and loudness, and your own ears for everything else.** Listen once with headphones.
6. **Check the jargon.** Speech-to-text swaps unfamiliar terms for common words and looks confident doing it.
7. **Judge the thumbnail at 2 cm wide.** That is where people meet it.
8. **Make the next one in the same style.** A series beats a masterpiece.

More: [docs/best-results.md](docs/best-results.md).

## What it costs

Rendering, music, effects, decks, cut-outs and checks run on your own computer for free. Optional services, list prices in December 2026:

| | Typical cost |
|---|---|
| Narration for a 2-minute video | about 1,700 characters, roughly $0.15, often covered by a subscription |
| 30-second sketch with generated footage | $4-6 |
| 3-minute music video with generated footage | $20-30 |

Scripts that spend money refuse to run without an approved limit, and never submit the same job twice.
Current details: [models and costs](skills/generative-video/references/models-and-costs.md).

**Keys** go in your environment (`ELEVENLABS_API_KEY`, `FAL_KEY`), never in a chat or a file here. See [.env.example](.env.example).

## What's inside

```text
skills/       one folder per kind of video, plus sound, thumbnails and QA. Start with video-factory
scripts/      shared tools: narration, music, mixing, cutting, lip-sync proof, QA, thumbnails, exports
kits/         cinematic-deck: a complete WebGL presentation engine with its own docs
examples/     hello-video: a small finished project to copy
templates/    brief, project settings, sources and review notes
docs/         best results, rights and safety, troubleshooting, what was tested
```

| Script | What it does |
|---|---|
| `doctor.py`, `new_project.py` | Check your computer; start a project folder |
| `voices.py`, `narrate.py` | Compare narrators; generate lines with word timings and captions |
| `score.py`, `mix.py` | Original music in key; ducking and loudness |
| `clip_words.py`, `cut_clips.py` | Find exact words in long footage; cut clean quotes |
| `commons_photos.py`, `sticker.py` | Free-licence photos with credits; paper-sticker look |
| `depth.py`, `smooth_move.py`, `mac/` | Move a still in 3D; shake-free pans; cut people out of video |
| `fal_job.py` | AI video jobs with a budget and receipts |
| `hf.sh`, `snap.sh` | Render with HyperFrames; contact sheets of exact moments |
| `qa.py`, `lipsync_check.py`, `transcript_check.py`, `frame_diff.py` | Prove the finished file is right, and that a fix changed only what it should |
| `thumbnail.py`, `export.py` | Thumbnails with a phone-size preview; phone, YouTube and vertical copies |

Every script explains itself with `--help` or at the top of the file.

## Principles

- **Accurate beats clever.** Headlines may be shorter than the source, never stronger.
- **Real people stay real.** No invented words, places or faces.
- **Measure, look, then ask a human to listen.**
- **The person decides** what is spent and what is published.

[Rights, consent and safety](docs/rights-and-safety.md) · [Troubleshooting](docs/troubleshooting.md) · [What was tested](docs/how-it-was-tested.md) · [Lessons from real defects](skills/video-qa/references/lessons.md)

## Contributing

Ideas, fixes and new lessons are welcome. Read [CONTRIBUTING.md](CONTRIBUTING.md) first. Every change goes through a pull
request that the maintainer reviews and merges. Found a security problem? See [SECURITY.md](SECURITY.md).

## Licence and credits

[MIT](LICENSE) for everything original here. Videos you make with it are yours. Tools it uses keep their own licences:
[THIRD_PARTY.md](THIRD_PARTY.md).
