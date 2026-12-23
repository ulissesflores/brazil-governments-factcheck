# 0001. The order between the verdict rule and the results is not claimed

Date: 2026-12-23. Status: accepted.

## Context

The methodology, `REPRODUCIBILITY.md` and the docstring of `code/govfc/verdict.py` said that the
verdict rule was fixed before the results were read. The evidence in the repository does not show it:

* `data/raw/preregistro/PREREGISTRATION.md` does not state the rule or its tolerances.
* `data/raw/economia-real/RESULTADO.md`, an exploratory report with results, already uses 0.3
  percentage points and 5% for "approximates", with 0.05 percentage points for "reproduces" (0.1 for
  the minimum wage).
* `data/raw/social/RESULTADO.md` uses another scale (up to about 1 point for "approximates").
* `verdict.py` enters the git history in the first commit, together with the results.

## Decision

The documentation states only what can be checked: one rule, in code, applied identically to every
row, with its constants pinned by a test. `verdict.py` is not edited; the first sentence of its
docstring is superseded by this record. The seal is recomputed because the methodology is sealed.

## Consequences

The verdicts describe how the printed numbers relate to public data, as the methodology already
said of the specifications. No number, verdict or data file changes. The seal of release 1.1.0
(`c23484478cd818e3…`) stays valid for the files of that release and is recorded in
`timestamps/seal-v1.1.0.json`. The scoreboard and area figures, also published elsewhere, print that seal. They are
not redrawn, because no data changed. To check it: `git checkout v1.1.0` and `python3 make_provenance.py --verify`.
