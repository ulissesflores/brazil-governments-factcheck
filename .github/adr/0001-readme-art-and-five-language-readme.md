# 0001. README art and five-language README drawn from the data; numbers locked by tests

- Status: accepted
- Date: 2026-12-22

## Context

The README is the first page a reader sees. It needs a banner, finding cards, a chart, a
terminal recording and one file per language (English, Portuguese, Spanish, Italian, Hebrew),
and every number on those pages has to be one the repository can prove.

Three constraints shape where the pieces live:

1. `README.md` is not written by hand. `scripts/make_docs.py` renders it from
   `scripts/docs-src/en/README.md.tmpl`, and `tests/test_docs.py` fails if the file differs from
   that render. The same test requires the English template and the four translated templates
   to keep the same tokens, the same fenced code blocks and the same numbers outside code.
2. The seal covers `tests/*.py`, `scripts/*.py`, `docs/**/*.md` and `data/**`. The translated
   `docs/<lang>/README.md` files are rendered from their templates and are sealed; a new file
   under `docs/` would change the sealed set, and any edit to a sealed file changes the
   `chain_hash`. The seal and the results do not change in this record.
3. A number that a README prints has to be asserted by a test, not typed.

## Decision

- The pictures are drawn by `assets/brand/make_brand.py`. It reads `output/results.json`,
  `output/pesquisa-causal.json`, `output/literatura.json` and `data/curated/mandatos.csv`, writes
  `assets/brand/facts.json` and the banner, the four finding cards and the chart in five
  languages and two themes (Hebrew mirrored). It does not import `govfc`, so it runs from a
  plain checkout.
- The English `README.md` stays the render of its template. The template was edited so that it
  keeps the token list, the code blocks and the digit sequence of the translated templates:
  the new alt texts and sections carry words, not digits, and the new wordings reuse the
  existing tokens.
- `README.pt-BR.md`, `README.es.md`, `README.it.md` and `README.he.md` sit at the root, as plain
  files next to `README.md`, so that the language selector and the community checks find them.
  The sealed `docs/<lang>/README.md` files are left as they are.
- The test of the numbers lives in `tests_readme/test_brand_numbers.py`, outside the seal and
  outside `tests/`. It checks that `facts.json` and every picture equal what the generator
  draws today, that the headline numbers agree with a second count from the data files, that
  each of the five READMEs prints them with the marks of its language, and that the five files
  are structurally equal. The CI runs it as a separate step after `run_all.py`.
- The test badge counts test functions (`def test_` in `tests/test_*.py`), and says so; pytest
  also counts the parametrised cases, which is a larger number.
- The recording in `assets/demo/` shows the seal hash, so it stays outside the seal and is made
  last.

## Alternatives considered

- Hand-edit `README.md`: fails `tests/test_docs.py`.
- Put the test in `tests/`, or this record in `docs/adr/`: both are under the seal; the change
  would need a new seal and a new `chain_hash` for a presentation-only change.
- Change `scripts/make_docs.py` to emit the five root READMEs: it is sealed, for the same reason.
- Type the numbers in the art: no, every figure is read from the data files.

## Consequences

- The seal printed by `python3 make_provenance.py --verify` is the same before and after.
- `docs/<lang>/README.md` still carries the older wording and the "137 passing" badge; they are
  sealed and are not linked from the new READMEs. Retiring them is a decision that needs a new
  seal.
- Changing a number in `output/` changes the pictures: `python3 assets/brand/make_brand.py`
  regenerates them, and `python3 -m unittest discover -s tests_readme` says what to update.
- The generator needs Pillow only for the dark laboratory mark, which is already a requirement
  of the repository.
