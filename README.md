<div align="center">

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/brand/banner-en-dark.svg">
  <img alt="Brazil X-Ray by Government: about half of the numbers on a viral infographic do not reproduce with the primary public series set in code, and about a third of the months since 1964 are left out." src="assets/brand/banner-en-light.svg">
</picture>

**57 numbers from a viral infographic about Brazilian governments, checked against public data under a rule fixed in code, and a record of what the infographic left out. No score of merit.**

**English** · [Português (Brasil)](README.pt-BR.md) · [Español](README.es.md) · [Italiano](README.it.md) · [עברית](README.he.md)

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.23604103.svg)](https://doi.org/10.5281/zenodo.23604103)
![license: Apache-2.0 + CC BY 4.0](https://img.shields.io/badge/license-Apache--2.0%20%2B%20CC%20BY%204.0-blue)
![python](https://img.shields.io/badge/python-3.11%20%7C%203.12-informational)
![tests](https://img.shields.io/badge/tests-137_test_functions-success)
![reproducible](https://img.shields.io/badge/reproducible-SHA--256_chain-success)
[![OpenSSF Best Practices](https://www.bestpractices.dev/projects/18568/badge)](https://www.bestpractices.dev/projects/18568)

</div>

> [!IMPORTANT]
> **Finding.** Of the 57 numbers on the infographic, 29 do not reproduce with the primary public series and window set in code for each (twelve of them come within tolerance with another series, window or calculation the repository also tried). 2 reproduce at the printed precision; the others approximate or could not be checked. The specifications were fixed after an exploratory pass, so this is a description, not a pre-registered test. The infographic also leaves out five governments, about a third of the months between 1964 and 2026.
> This repository does not score the merit of any government. Intent cannot be measured from data.

> [!NOTE]
> Hebrew is a machine translation with no human review of right-to-left rendering.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/brand/cards-en-dark.svg">
  <img alt="Four finding cards: the printed numbers that do not reproduce, the ones that reproduce at the printed precision, the share of months of the terms of office that the infographic leaves out, and the policy episodes with no top-quartile study." src="assets/brand/cards-en-light.svg">
</picture>

**Paper and record.** The full method is written in [`docs/en/METHODOLOGY.md`](docs/en/METHODOLOGY.md), also in Portuguese, Spanish, Italian and Hebrew (`docs/<lang>/METHODOLOGY.md`); the citable record is the [Zenodo deposit](https://doi.org/10.5281/zenodo.23604103). There is no separate article PDF in this repository.

## What this contributes

1. **A verdict rule fixed in code** (`code/govfc/verdict.py`) applied to every number of the infographic, with the primary specification declared per indicator and every alternative tried reported as sensitivity.
2. **Data with a hash chain.** Every file is recorded in an append-only `manifest.jsonl` where each line carries the hash of the previous one (many entries were logged after the download, with the date of the file); the code, tests, data, documentation and results listed in `output/provenance.json` are then sealed with one SHA-256 `chain_hash`.
3. **A catalogue of method and rule breaks** (229 entries) with the reason each source gives (or an explicit flag where it gives none), the effect measured where two methods overlap, and which infographic cells cross each break; plus a curated layer of 279 indicators whose national series hold 26,490 observations in `data/curated/observations.csv` (state-level education rows are kept in a second file), with the source edition (vintage) on every row.

## At a glance

| Item | Value |
|---|---|
| Numbers printed on the infographic | 57 |
| Reproduce / approximate / do not reproduce / unverified | 2 / 19 / 29 / 7 |
| Months of 1964-2026 the infographic omits | 257.6 of 750.1 (34.3%) |
| Observations in `observations.csv` / indicators / method breaks | 26,490 / 279 / 229 |
| Index items / terminal indicators / Q1 studies in the literature layer | 39 / 103 / 43 |
| Dated amendments to the pre-registration | 15 |
| Policy episodes: no Q1 study / only studies that do not measure the policy / at least one that does | 10 / 10 / 7 |
| Runtime dependencies | none (Python standard library, 3.11+); the test step needs pytest and Pillow |

Months are days divided by the mean month; the short Military Junta is counted inside the column of the two presidents around it.

## Quick start

The test step of `run_all.py` needs pytest and Pillow: run `pip install -r requirements.txt` first, in a virtual environment. Without them the run ends with `run_all: FAILED` at the test step. Replace `<repository-url>` with `https://github.com/ulissesflores/brazil-governments-factcheck` and `<repository>` with `brazil-governments-factcheck`.

```bash
git clone <repository-url> && cd <repository>
python3 run_all.py
```

Expected output ends with:

```text
run_all: OK [Track 1 (sealed series, no network)]
```

Track 1 needs no network: it rebuilds the curated layer and the results from the sealed series, runs the tests, and verifies the seal and the acquisition chains. Track 2 (`python3 run_all.py --full`) first downloads again the large third-party files of the top-level collections that are kept as hash plus URL only, and re-runs the derivation scripts of the economy and social collections (nested collections are checked by hash only). Nine manifests record paths of the machine that did the downloads: for those files the check covers the chain of records, not the files, and the full track does not restore them into the clone. See `REPRODUCIBILITY.md`.

<p align="center">
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/demo/verify-dark.gif">
  <img alt="Terminal recording: the provenance check recomputes the repository seal and the acquisition chains, then the README tests pass." src="assets/demo/verify-light.gif">
</picture>
</p>

## Results

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/brand/chart-en-dark.svg">
  <img alt="Bar chart of the printed numbers by verdict: the largest bar is the numbers that do not reproduce, the smallest the ones that reproduce at the printed precision." src="assets/brand/chart-en-light.svg">
</picture>

Of the other numbers, 19 approximate and 7 have no series or observation for the printed window or year. The five governments left out add up to 34.3% of the months (257.6 of 750.1). The X-ray described below has 103 indicators.

The redone infographic (every number is read from `output/results.json`; `tests/test_figures.py` checks the labels of the figure as the code redraws it):

![Verdict scoreboard: the printed numbers and the reproduced ones, cell by cell](output/figures/placar.en.svg)

Each cell shows the printed number above and the reproduced number below, with a verdict mark that never relies on colour alone; a dash stands where no reproduction was possible.

## Beyond the infographic: the layers added

The rules of the layers below are in the pre-registration files of `data/raw/preregistro/`: the index in the pre-registration of phase two, the later layers and changes in 15  dated amendments, never rewritten. The external-debt layer has no amendment. The files themselves record the points where a choice followed a look at the data. The rules of the first four layers are also in `docs/en/METHODOLOGY.md`, sections 11 to 16; those of the causal-evidence layer are in its amendments.

1. **A composite index of living conditions** (39 items in 13 areas, `output/indice.json`): every item enters with a reading direction established in a quartile-1 article, except four economic premises declared by the author (more manufacturing, less government consumption, more trade openness, less state ownership), scored against frozen goalposts 1995-2024, with equal declared weights, published scenarios and 10,000 weight draws. It describes conditions during each term it covers, and long-run trends such as life expectancy push later terms up; it does not rank merit.
2. **A terminal of 103 indicators in 19 domains** (`output/terminal.json`, page `output/raio-x.html`), one homogeneous base per cell, two bases drawn as two lines and never spliced (the derived income-based lines use the newest comparable survey of each year), and a reading by term in three separate layers: the index, Brazil minus Latin America on the same source, and the "start -> end" grid.
3. **A literature layer** (27 episodes, 5 published rounds, 43 studies, `output/literatura.json`): quartile-1 studies linked to the episodes, whose own abstract names an identification design (ten of the episodes have none, and not every study measures the policy of the episode, see the causal-evidence layer), found by a search protocol sealed before searching, every returned work listed with its reason for exclusion, no score and no verdict.
4. **External debt and the cost of public debt** (`data/raw/externo-fase3/`): the Central Bank's two concepts of gross external debt shown apart, its discontinued net-debt ratio shown as published and never extended, and the nominal interest and nominal result of the public sector; no 2026 value of the discontinued net-debt ratio is extrapolated (the net-debt levels that the Central Bank still publishes are kept apart).
5. **A causal-evidence layer** (`output/pesquisa-causal.json`, amendments 14 and 15): for each of 27 policy episodes, what the literature measured causally, how strong the identification is (four levels), whether the study measures the episode's policy and in which direction. Three layers, never summed: peer-reviewed Q1 journals (43 studies), working papers (24) and a post-hoc exploratory search (11). A map of who had the power to decide, by the norm (124 lines of act or norm, each with a primary source or marked as having none), and the weight of cards and travel in primary expenditure per term. In the journal layer 10 episodes have no eligible study found, 10 have only studies that do not measure the policy and 7 have at least one that does (4 without caveat). Two AI models (Grok and Gemini) coded each study; in the journal layer their agreement beyond chance (Cohen's kappa) is nine tenths on the strength of identification and one half on whether the study measures the policy. It measures no competence and ranks no government.

## What is and is not claimed

| Claimed | Not claimed | Frozen (cannot be re-run) |
|---|---|---|
| Each printed number was compared with public data under a rule fixed in code | That any government is better or worse | The original image and the capture of the X post |
| Sources, editions and method breaks are recorded and hashed | That the infographic was made to favour anyone | Third-party pages that changed after collection (recorded by hash) |
| Alternatives tried are listed next to the primary specification | That the verdicts are a pre-registered test: the specifications were fixed after an exploratory pass | Live URLs that now serve a newer version |

Where the printed label and the public series differ in geography or definition (unemployment is printed for metropolitan regions, and the series used after the change of survey is national), the note of the verdict names the series used.

## Integrity

```bash
python3 make_provenance.py --verify
```

recomputes the `chain_hash` and the acquisition chains. The hash chain is defined in `docs/en/METHODOLOGY.md`; the idea of linking records by hashes so history cannot be rewritten without detection is Haber and Stornetta (1991). The figures in `output/figures/` print the seal of the last release, not the one of this branch: no data changed since, so they were not redrawn. That seal is recorded in `timestamps/`; to verify it, check out the tag of that release and run the same command.

## Layout

```text
code/govfc/        verdict rule, hash chain, results, curated layer, figures
data/raw/          downloaded files, derivation scripts, manifest.jsonl per folder
data/curated/      observations, indicators, method breaks, terms of office
data/infographic/  the image (hash) and its transcription
output/            results.json, series.json, provenance.json, figures
docs/<lang>/       methodology in five languages
tests/             published numbers are test assertions
```

Also in the tree: `assets/brand/` (the README art, drawn by `make_brand.py` from the sealed outputs), `assets/demo/` (the terminal recordings) and `tests_readme/` (tests of the README art, of the parity between languages and of the main numbers).

## Contributing

A verdict, a source edition or a method break that looks wrong is welcome as an issue; the templates ask for the file and the value. Rules and the gate are in [`CONTRIBUTING.md`](CONTRIBUTING.md) (also in Portuguese, Spanish, Italian and Hebrew under `.github/community/`), the reporting channel for vulnerabilities is in [`SECURITY.md`](SECURITY.md) and the code of conduct in [`CODE_OF_CONDUCT.md`](CODE_OF_CONDUCT.md).

## Author

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/brand/lab-lockup-dark.png">
  <img alt="Codex Hash Research Laboratory" src="assets/brand/lab-lockup-light.png">
</picture>

Carlos Ulisses Flores. ORCID [0000-0002-6034-7765](https://orcid.org/0000-0002-6034-7765) · [ulissesflores.com](https://ulissesflores.com) · [Lattes](http://lattes.cnpq.br/6905246706890561)

[Project page](https://ulissesflores.com/en/repositorios/brazil-governments-factcheck)

## Citation

Cite the concept DOI 10.5281/zenodo.23604103 (it always resolves to the latest version); a specific run is cited by its version DOI, shown on the Zenodo record of each release. Versions: 1.1.0 (causal-evidence layer, amendments 14 and 15) version DOI https://doi.org/10.5281/zenodo.23935141 (release candidate: 10.5281/zenodo.23874109); 1.0.1 (external-debt erratum, round 11, amendments 12 and 13) version DOI 10.5281/zenodo.23748065; 1.0.0 version DOI 10.5281/zenodo.23604137. Metadata: `CITATION.cff`, `codemeta.json`.

```bibtex
@misc{flores2026raiox,
  author  = {Flores, Carlos Ulisses},
  title   = {Brazil X-Ray by Government: hash-chained public data to check a viral infographic and compare what it omits},
  year    = {2026},
  version = {1.1.0},
  url     = {https://github.com/ulissesflores/brazil-governments-factcheck},
  doi     = {10.5281/zenodo.23604103}
}
```

## License

Code: Apache-2.0. Documentation, derived data and figures: CC BY 4.0 (`LICENSES/`, `NOTICE`). Raw third-party files are redistributed where their licence allows it; large documents (PDF, ZIP, spreadsheets, news pages) are not, and are recorded by hash and URL. The Codex Hash Research Laboratory mark (`assets/brand/lab-lockup-*.png`) is outside both licences; the README art drawn by code follows the licence of the documentation.

## Anchor references

Haber and Stornetta (1991) DOI 10.1007/bf00196791 · Peng (2011) DOI 10.1126/science.1213847 · Wilkinson et al. (2016) DOI 10.1038/sdata.2016.18 · Cysne and Coimbra-Lisboa (2004) DOI 10.1590/0101-35172004-1602. Full list in `docs/en/METHODOLOGY.md`.
