# For AI assistants

This repo is a toolkit for making videos. Two different jobs happen here; know which one you are doing.

## Making a video for someone

1. Read [skills/video-factory/SKILL.md](skills/video-factory/SKILL.md) and follow it. It routes to the other skills.
2. Create the project **outside** this repo with `scripts/new_project.py`. Never save footage, voices or drafts here.
3. Call the scripts in `scripts/` by their full path instead of rewriting them. Each explains itself at the top.
4. Get a yes before spending, uploading or publishing anything. Never ask for an API key in chat.
5. Run the [video-qa](skills/video-qa/SKILL.md) checks on the encoded file before calling it finished.

## Changing this repo

- Run `python3 scripts/check_repo.py` and `python3 -m pytest -q` before you commit.
- Work on a branch and open a pull request. `main` is protected.
- This repo is public. No personal names, paths, e-mail addresses, client work, keys, footage, fonts or audio.
- A new lesson needs three things: what went wrong, how it was caught, and the rule that prevents it.
- Skills: folder name equals `name`, a description that says what it does and when to use it, under 500 lines, detail in `references/`.
- Scripts: Python 3.12+, standard library plus numpy and Pillow unless documented, no telemetry, a docstring with an example.
- Anything that can cost money must show the amount and require an explicit limit.
- Say in `docs/how-it-was-tested.md` what you ran and what you did not.
- `kits/cinematic-deck` has its own rules in its `CLAUDE.md`.
