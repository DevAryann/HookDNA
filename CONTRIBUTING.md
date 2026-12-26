# Help HookDNA

The easiest and most useful gift is a **channel pack**. It needs no code.

## Add a channel pack

1. Copy `src/hookdna/packs/how.json` and give it a short new name, like `gardens.json`.
2. Change the words. Every field is explained below.
3. Try it: `python src/hookdna`, then **Controls**, **Channel pack**.
4. Check it: `python tests/test_packs.py`. It tells you in plain words what is missing.
5. Add one line to the table in `README.md`, and open a pull request.

To try a pack without changing the project, put the file in `.hookdna/packs` in your home folder.

| Field | What to write |
| --- | --- |
| `name`, `for` | The name on the button, and one line on what the channel is |
| `niche`, `tone`, `seconds` | Starting settings. People can change them |
| `topics` | 3 to 12 topics. They replace `{t}` in the titles |
| `factors` | 1 to 5 hooks this kind of video uses, and how to use each. HookDNA measures them |
| `ideas` | 5 to 20 title shapes with `{t}`, the first 2 seconds, the steps, and in `uses` the numbers of the factors, counted from 0 |
| `make` | Look, picture sources, voice, sound and ending |
| `check` | What to check before posting |

A good pack:

- can be made without showing a face,
- is written in your own words, not copied from a channel or a video,
- reads well with every topic in it, for one thing and for many,
- names picture sources that people may really use, and says when a licence must be checked,
- promises nothing about views or money, and has no fake engagement.

## Change the code

- Plain Python 3.9 and plain JavaScript. Please add no dependencies.
- `python -m unittest discover tests` must pass. `page/engine.js` repeats `engine.py` for the one-page version, and a test compares the two, so change both.
- Never add scraping, automatic comments or follows, or anything a platform forbids.
- Never commit keys, exports or real channel numbers. Turn on the check once with `git config core.hooksPath .githooks`.

## Found a problem?

Open an issue. Remove your channel name, keys and numbers from pictures and files first.
