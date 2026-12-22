# Contributing

**English** · [Português (Brasil)](.github/community/CONTRIBUTING.pt-BR.md) · [Español](.github/community/CONTRIBUTING.es.md) · [Italiano](.github/community/CONTRIBUTING.it.md) · [עברית](.github/community/CONTRIBUTING.he.md)

Thank you for looking. This is a research repository whose published numbers are sealed, so a few rules differ from an ordinary project.

## Setup

```bash
pip install -r requirements.txt   # Python 3.11 or 3.12
pip install ruff interrogate   # only for the lint step of the gate
python -m pytest -q   # the tests alone
```

## The gate

Every change must leave all of these green (they are what the CI runs):

```bash
python make_provenance.py --verify && \
python run_all.py && \
ruff format --check . && ruff check . && \
interrogate -f 100 code scripts make_provenance.py run_all.py
```

**Known limit of the gate.** The complete gate is the one that runs on Linux, in the CI. On macOS, `python run_all.py` can fail on the figure tests of the redone infographic (`output/figures/pesquisa-causal/pt-br/fig-6.png` comes out 1252 px high instead of 1220), and it fails the same way on `main`; the likely cause, not proven, is a Pillow build without the raqm text layout. If it fails only there, say so in the pull request and rely on the CI result.

## Rules

1. **Every published number is asserted by a test.** If a number changes, change the test and say why in the pull request. New functionality (a script, a check, an analysis) comes with a test in `tests/`, added in the same pull request; the CI runs the suite on every pull request.
2. **Never edit a frozen file.** Frozen: `data/`, `docs/**/*.md`, `docs/**/*.bib`, `code/`, `scripts/*.py`, `tests/`, `run_all.py`, `make_provenance.py`, `REPRODUCIBILITY.md`, `output/*.json`. A correction goes in a dated erratum or a new version, never in place.
3. **Check the seal before and after your change** with `python make_provenance.py --verify`. Files under the seal: 2551, recorded in `output/provenance.json`. Under the seal: `data/`, `docs/**/*.md`, `docs/**/*.bib`, `code/`, `tests/`, `run_all.py`, `make_provenance.py`, `REPRODUCIBILITY.md`. Frozen by this rule only, so a change there would not make the check fail: `scripts/*.py` (files sealed: 5 of 10), `output/*.json` (files sealed: 9 of 15); `.github/` and the community files are outside it; if a sealed file must change, say so in the pull request, because it needs a new seal and a new version.
4. **No private data.** No personal paths, tokens or private e-mail addresses; the author's public metadata is the only exception.

## Welcome

A command from the documentation that fails; an integrity check that fails on an unmodified copy; a published number that does not match its output; a dependency problem; a scientific or editorial disagreement, as a public issue.

## Pull requests

Describe what changed and why in a few lines. Keep commits small; commit messages are in English, imperative, with a title of at most 50 characters. Changes reach `main` only through a pull request that passes the CI checks.

By contributing you agree that your contribution is licensed under Apache-2.0 for code and CC-BY-4.0 for text and data, as stated in `NOTICE`.

## Security

Report vulnerabilities privately; see `SECURITY.md`.

Participation is governed by the [Code of Conduct](CODE_OF_CONDUCT.md).
