# Contributing

Thank you. Good contributions here are usually small: a fix, a clearer sentence, or a lesson you learned the hard way.

## Before you start

- **Small fix?** Open a pull request.
- **New skill, script or dependency?** Open an issue first, so nobody builds something that will not be merged.

## Set up

```bash
git clone https://github.com/<you>/ai-video-factory.git && cd ai-video-factory
python3 -m venv .venv && . .venv/bin/activate
python3 -m pip install -r requirements.txt -r requirements-dev.txt
python3 -m pytest -q && python3 scripts/check_repo.py
```

If you touch the deck kit: `cd kits/cinematic-deck && npm ci && npm run build`, and `npm run check` for visual changes.

## Rules

1. **Nothing personal or owned by someone else.** No footage, photos of people, music, fonts, client work, names of private
   projects, keys or home-folder paths. `check_repo.py` catches many of these; you are responsible for the rest.
2. **Say what you tested.** "Not tested on Windows" is a fine sentence.
3. **Lessons need evidence:** what went wrong, how it was caught, the rule that prevents it.
4. **Anything that can spend money** must show the cost and require a limit.
5. **AI-assisted changes are welcome.** You must have read, run and understood them.
6. Plain words, short sentences, no hype.

## Review

Every pull request needs passing checks and the maintainer's approval. Only the maintainer merges. New commits after an
approval need a new review. This is a spare-time project, so allow a week or two.

By contributing you agree that your work is released under the [MIT licence](LICENSE), and that you have the right to offer it.
Please follow the [code of conduct](CODE_OF_CONDUCT.md).
