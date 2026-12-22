<!--
SPDX-License-Identifier: CC-BY-4.0
SPDX-FileCopyrightText: 2026 Carlos Ulisses Flores (Codex Hash Ltda.)
-->

# Come contribuire

[English](../../CONTRIBUTING.md) · [Português (Brasil)](CONTRIBUTING.pt-BR.md) · [Español](CONTRIBUTING.es.md) · **Italiano** · [עברית](CONTRIBUTING.he.md)

Grazie per aver dato un'occhiata. Questo è un repository di ricerca i cui numeri pubblicati sono sigillati, quindi alcune regole differiscono da quelle di un progetto comune.

## Preparazione

```bash
pip install -r requirements.txt   # Python 3.11 or 3.12
pip install ruff interrogate   # only for the lint step of the gate
```

## Controlli obbligatori

Ogni modifica deve superare tutti i seguenti controlli (gli stessi eseguiti dalla CI):

```bash
python make_provenance.py --verify && \
python run_all.py && \
ruff format --check . && ruff check . && \
interrogate -f 100 code scripts make_provenance.py run_all.py
```

**Limite noto del controllo.** Il controllo completo è quello che gira su Linux, nella CI. Su macOS, `python run_all.py` può fallire nei test delle figure dell'infografica rifatta (`output/figures/pesquisa-causal/pt-br/fig-6.png` esce alta 1252 px invece di 1220) e fallisce allo stesso modo su `main`; la causa probabile, non dimostrata, è una build di Pillow senza il layout di testo raqm. Se fallisce solo lì, scrivilo nella pull request e fidati del risultato della CI.

## Regole

1. **Ogni numero pubblicato è verificato da un test.** Se un numero cambia, cambia il test e spiega il motivo nella pull request.
2. **Non modificare mai un file congelato.** Congelati: `data/`, `docs/**/*.md`, `docs/**/*.bib`, `code/`, `scripts/*.py`, `tests/`, `run_all.py`, `make_provenance.py`, `REPRODUCIBILITY.md`, `output/*.json`. Pubblica ogni correzione in un'errata corrige datata o in una nuova versione, senza modificare l'originale.
3. **Controlla il sigillo prima e dopo la tua modifica** con `python make_provenance.py --verify`. File sotto il sigillo: 2551, registrati in `output/provenance.json`. Sotto il sigillo: `data/`, `docs/**/*.md`, `docs/**/*.bib`, `code/`, `tests/`, `run_all.py`, `make_provenance.py`, `REPRODUCIBILITY.md`. Congelati solo da questa regola, quindi una modifica lì non farebbe fallire il controllo: `scripts/*.py` (file sigillati: 5 su 10), `output/*.json` (file sigillati: 9 su 15); `.github/` e i file della comunità ne restano fuori; se un file sigillato deve cambiare, dillo nella pull request, perché richiede un nuovo sigillo e una nuova versione.
4. **Nessun dato privato.** Nessun percorso personale, token o indirizzo e-mail privato; l'unica eccezione sono i metadati pubblici dell'autore.

## Contributi graditi

Un comando della documentazione che fallisce; un controllo di integrità che fallisce su una copia non modificata; un numero pubblicato che non corrisponde al suo output; un problema di dipendenze; un disaccordo scientifico o editoriale, come issue pubblica.

## Pull request

Descrivi in poche righe che cosa è cambiato e perché. Tieni i commit piccoli; i messaggi di commit sono in inglese, all'imperativo, con un titolo di al massimo 50 caratteri. Le modifiche arrivano su `main` solo tramite una pull request che supera i controlli della CI.

Contribuendo accetti che il tuo contributo sia concesso in licenza Apache-2.0 per il codice e CC-BY-4.0 per testo e dati, come indicato in `NOTICE`.

## Sicurezza

Segnala le vulnerabilità in privato; vedi `SECURITY.md`.

La partecipazione è regolata dal [Codice di Condotta](../../CODE_OF_CONDUCT.md).
