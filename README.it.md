<div align="center">

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/brand/banner-it-dark.svg">
  <img alt="Radiografia del Brasile per Governo: circa la metà dei numeri di un'infografica virale non si riproduce con la serie pubblica primaria fissata nel codice, e circa un terzo dei mesi dal 1964 resta fuori." src="assets/brand/banner-it-light.svg">
</picture>

**57 numeri di un'infografica virale sui governi brasiliani, verificati contro dati pubblici con una regola fissata nel codice, e un registro di ciò che l'infografica ha lasciato fuori. Nessun voto di merito.**

[English](README.md) · [Português (Brasil)](README.pt-BR.md) · [Español](README.es.md) · **Italiano** · [עברית](README.he.md)

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.23604103.svg)](https://doi.org/10.5281/zenodo.23604103)
![license: Apache-2.0 + CC BY 4.0](https://img.shields.io/badge/license-Apache--2.0%20%2B%20CC%20BY%204.0-blue)
![python](https://img.shields.io/badge/python-3.11%20%7C%203.12-informational)
![tests](https://img.shields.io/badge/tests-137_test_functions-success)
![reproducible](https://img.shields.io/badge/reproducible-SHA--256_chain-success)
[![OpenSSF Best Practices](https://www.bestpractices.dev/projects/18568/badge)](https://www.bestpractices.dev/projects/18568)

</div>

> [!IMPORTANT]
> **Risultato.** Dei 57 numeri dell'infografica, 29 non si riproducono con la serie pubblica primaria e la finestra fissate nel codice per ciascuno (dodici di essi rientrano nella tolleranza con un'altra serie, finestra o forma di calcolo che il repository ha pure provato). 2 si riproducono alla precisione stampata; gli altri si approssimano o non si sono potuti verificare. Le specifiche sono state fissate dopo un passaggio esplorativo: questa è una descrizione, non un test preregistrato. L'infografica lascia fuori anche cinque governi, circa un terzo dei mesi tra il 1964 e il 2026.
> Questo repository non assegna un voto di merito ad alcun governo. L'intenzione non si può misurare a partire dai dati.

> [!NOTE]
> L'ebraico è una traduzione automatica, senza revisione umana della resa da destra a sinistra.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/brand/cards-it-dark.svg">
  <img alt="Quattro schede dei risultati: i numeri stampati che non si riproducono, quelli che si riproducono alla precisione stampata, la quota dei mesi dei mandati lasciata fuori dall'infografica e gli episodi di politica senza alcuno studio del quartile superiore." src="assets/brand/cards-it-light.svg">
</picture>

**Articolo e registrazione.** Il metodo completo è in [`docs/it/METHODOLOGY.md`](docs/it/METHODOLOGY.md), anche in inglese, portoghese, spagnolo ed ebraico (`docs/<lang>/METHODOLOGY.md`); la registrazione citabile è il [deposito su Zenodo](https://doi.org/10.5281/zenodo.23604103). In questo repository non c'è un PDF dell'articolo a parte.

## Che cosa apporta

1. **Una regola di verdetto fissata nel codice** (`code/govfc/verdict.py`), applicata a ogni numero dell'infografica, con la specifica primaria dichiarata per ciascun indicatore e ogni alternativa provata riportata come sensibilità.
2. **Dati con una catena di hash (hash chain).** Ogni file è registrato in un `manifest.jsonl` di sola aggiunta (append-only), in cui ogni riga reca l'hash della precedente (molte voci sono state registrate dopo il download, con la data del file); il codice, i test, i dati, la documentazione e i risultati elencati in `output/provenance.json` vengono poi sigillati con un unico `chain_hash` SHA-256.
3. **Un catalogo delle rotture di metodo e di regola** (229 voci), con il motivo indicato da ciascuna fonte (o un avviso esplicito dove non ne dà alcuno), l'effetto misurato dove due metodi si sovrappongono e quali celle dell'infografica attraversano ciascuna rottura; più uno strato curato di 279 indicatori le cui serie nazionali contano 26.490 osservazioni in `data/curated/observations.csv` (le righe di istruzione per stato stanno in un secondo file), con l'edizione della fonte (vintage) su ogni riga.

## In sintesi

| Voce | Valore |
|---|---|
| Numeri stampati nell'infografica | 57 |
| Si riproducono / si approssimano / non si riproducono / non verificati | 2 / 19 / 29 / 7 |
| Mesi del 1964-2026 che l'infografica omette | 257,6 su 750,1 (34,3%) |
| Osservazioni in `observations.csv` / indicatori / rotture di metodo | 26.490 / 279 / 229 |
| Elementi dell'indice / indicatori del terminale / studi Q1 nello strato della letteratura | 39 / 103 / 43 |
| Emendamenti datati alla preregistrazione | 15 |
| Episodi di politica: senza studio Q1 / solo con studi che non misurano la politica / con almeno uno che la misura | 10 / 10 / 7 |
| Dipendenze a tempo di esecuzione | nessuna (libreria standard di Python, 3.11+); il passaggio dei test richiede pytest e Pillow |

I mesi sono giorni divisi per il mese medio; la breve Giunta Militare conta dentro la colonna dei due presidenti che la circondano.

## Avvio rapido

Il passaggio dei test di `run_all.py` richiede pytest e Pillow: esegui prima `pip install -r requirements.txt`, in un ambiente virtuale. Senza di essi l'esecuzione termina con `run_all: FAILED` nel passaggio dei test. Sostituisci `<repository-url>` con `https://github.com/ulissesflores/brazil-governments-factcheck` e `<repository>` con `brazil-governments-factcheck`.

```bash
git clone <repository-url> && cd <repository>
python3 run_all.py
```

L'output atteso termina con:

```text
run_all: OK [Track 1 (sealed series, no network)]
```

Il Percorso 1 non richiede rete: ricostruisce lo strato curato e i risultati dalle serie sigillate, esegue i test e verifica il sigillo e le catene di acquisizione. Il Percorso 2 (`python3 run_all.py --full`) comincia scaricando di nuovo i file grandi di terze parti delle raccolte di primo livello conservati solo come hash più URL, e riesegue gli script di derivazione delle raccolte di economia e sociale (le raccolte annidate sono verificate solo per hash). Nove manifest registrano percorsi della macchina che ha fatto i download: per quei file la verifica copre la catena dei registri, non i file, e il percorso completo non li ripristina nel clone. Vedi `REPRODUCIBILITY.md`.

<p align="center">
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/demo/verify-dark.gif">
  <img alt="Registrazione del terminale: la verifica di provenienza ricalcola il sigillo del repository e le catene di acquisizione; poi passano i test del README." src="assets/demo/verify-light.gif">
</picture>
</p>

## Risultati

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/brand/chart-it-dark.svg">
  <img alt="Grafico a barre dei numeri stampati per verdetto: la barra più lunga sono quelli che non si riproducono, la più corta quelli che si riproducono alla precisione stampata." src="assets/brand/chart-it-light.svg">
</picture>

Degli altri numeri, 19 si approssimano e 7 non hanno né serie né osservazione per la finestra o l'anno stampato. I cinque governi lasciati fuori sommano il 34,3% dei mesi (257,6 su 750,1). La radiografia descritta sotto ha 103 indicatori.

L'infografica rifatta (ogni numero è letto da `output/results.json`; `tests/test_figures.py` controlla le etichette della figura ridisegnata dal codice):

![Tabellone dei verdetti: i numeri stampati e quelli riprodotti, cella per cella](output/figures/placar.it.svg)

Ogni cella mostra sopra il numero stampato e sotto il numero riprodotto, con un segno di verdetto che non dipende mai dal solo colore; un trattino indica dove non è stato possibile riprodurre.

## Oltre l'infografica: gli strati aggiunti

Le regole degli strati qui sotto sono nei file di preregistrazione di `data/raw/preregistro/`: l'indice nella preregistrazione della fase due, gli strati e le modifiche successive in 15 emendamenti datati, mai riscritti. Lo strato del debito estero non ha emendamento. I file stessi registrano i punti in cui una scelta è venuta dopo aver guardato i dati. Le regole dei primi quattro strati sono anche in `docs/it/METHODOLOGY.md`, sezioni da 11 a 16; quelle dello strato di evidenza causale sono nei suoi emendamenti.

1. **Un indice composito delle condizioni di vita** (39 elementi in 13 aree, `output/indice.json`): ogni elemento entra con una direzione di lettura stabilita in un articolo di quartile 1, tranne quattro premesse economiche dichiarate dall'autore (più industria, meno consumi del governo, più apertura commerciale, meno proprietà statale), valutato rispetto a soglie congelate 1995-2024, con pesi uguali dichiarati, scenari pubblicati e 10.000 estrazioni di pesi. Descrive le condizioni durante ogni mandato che copre, e tendenze di lungo periodo, come l'aspettativa di vita, spingono verso l'alto i mandati più recenti; non classifica il merito.
2. **Un terminale di 103 indicatori in 19 domini** (`output/terminal.json`, pagina `output/raio-x.html`), una base omogenea per cella, due basi disegnate come due linee e mai raccordate (le linee derivate dal reddito usano l'indagine comparabile più recente di ogni anno), e una lettura per mandato in tre strati separati: l'indice, Brasile meno America Latina sulla stessa fonte e la griglia "inizio -> fine".
3. **Uno strato della letteratura** (27 episodi, 5 tornate pubblicate, 43 studi, `output/literatura.json`): studi di quartile 1 collegati agli episodi, che nominano nel proprio abstract un disegno di identificazione (dieci degli episodi non ne hanno nessuno, e non ogni studio misura la politica dell'episodio, vedi lo strato di evidenza causale), trovati da un protocollo di ricerca sigillato prima di cercare, ogni lavoro restituito elencato con il motivo dell'esclusione, senza voto e senza verdetto.
4. **Debito estero e costo del debito pubblico** (`data/raw/externo-fase3/`): i due concetti di debito estero lordo della Banca Centrale mostrati separati, il suo rapporto di debito netto interrotto mostrato come pubblicato e mai prolungato, e gli interessi nominali e il risultato nominale del settore pubblico; nessun valore del 2026 del rapporto di debito netto interrotto viene estrapolato (i livelli di debito netto che la Banca Centrale ancora pubblica restano a parte).
5. **Uno strato di evidenza causale** (`output/pesquisa-causal.json`, emendamenti 14 e 15): per ciascuno dei 27 episodi di politica, che cosa ha misurato la letteratura in modo causale, con quale forza di identificazione (quattro livelli), se lo studio misura la politica dell'episodio e in quale direzione. Tre strati, mai sommati: riviste Q1 sottoposte a revisione tra pari (43 studi), documenti di lavoro (24) e una ricerca esplorativa a posteriori (11). Una mappa di chi aveva il potere di decidere, secondo la norma (124 righe di atto o norma, ciascuna con fonte primaria o contrassegnata come priva di fonte), e il peso di carte e viaggi nella spesa primaria per mandato. Nello strato delle riviste, 10 episodi non hanno studi idonei trovati, 10 hanno solo studi che non misurano la politica e 7 ne hanno almeno uno che la misura (4 senza riserve). Due modelli di IA (Grok e Gemini) hanno codificato ogni studio; nello strato delle riviste il loro accordo oltre il caso (kappa di Cohen) è di nove decimi sulla forza di identificazione e della metà sulla questione se lo studio misuri la politica. Non misura competenza e non classifica governi.

## Che cosa si afferma e che cosa no

| Affermato | Non affermato | Congelato (non può essere rieseguito) |
|---|---|---|
| Ogni numero stampato è stato confrontato con dati pubblici secondo una regola fissata nel codice | Che un governo sia migliore o peggiore | L'immagine originale e la cattura del post su X |
| Fonti, edizioni e rotture di metodo sono registrate e dotate di hash | Che l'infografica sia stata fatta per favorire qualcuno | Pagine di terze parti cambiate dopo la raccolta (registrate tramite hash) |
| Le alternative provate sono elencate accanto alla specifica primaria | Che i verdetti siano un test preregistrato: le specifiche sono state fissate dopo un passaggio esplorativo | URL attive che ora servono una versione più recente |

Dove l'etichetta stampata e la serie pubblica differiscono per geografia o definizione (la disoccupazione è stampata per le regioni metropolitane, e la serie usata dopo il cambio di indagine è nazionale), la nota del verdetto dice quale serie è stata usata.

## Integrità

```bash
python3 make_provenance.py --verify
```

ricalcola il `chain_hash` e le catene di acquisizione. La catena di hash è definita in `docs/it/METHODOLOGY.md`; l'idea di collegare i record tramite hash, in modo che la storia non possa essere riscritta senza essere rilevata, è di Haber e Stornetta (1991). Le figure di `output/figures/` portano stampato il sigillo dell'ultima versione pubblicata, non quello di questo ramo: nessun dato è cambiato da allora, perciò non sono state ridisegnate. Quel sigillo è registrato in `timestamps/`; per verificarlo, apri il tag di quella versione ed esegui lo stesso comando.

## Struttura

```text
code/govfc/        verdict rule, hash chain, results, curated layer, figures
data/raw/          downloaded files, derivation scripts, manifest.jsonl per folder
data/curated/      observations, indicators, method breaks, terms of office
data/infographic/  the image (hash) and its transcription
output/            results.json, series.json, provenance.json, figures
docs/<lang>/       methodology in five languages
tests/             published numbers are test assertions
```

Nell'albero ci sono anche: `assets/brand/` (la grafica del README, disegnata da `make_brand.py` a partire dagli output sigillati), `assets/demo/` (le registrazioni del terminale) e `tests_readme/` (test della grafica del README, della parità tra le lingue e dei numeri principali).

## Come contribuire

Un verdetto, un'edizione della fonte o una rottura di metodo che sembri sbagliata è benvenuta come issue; i modelli chiedono il file e il valore. Le regole e il cancello di verifica sono in [`CONTRIBUTING.md`](.github/community/CONTRIBUTING.it.md) (in italiano; l'originale in inglese è [`CONTRIBUTING.md`](CONTRIBUTING.md)), il canale per segnalare vulnerabilità in [`SECURITY.md`](SECURITY.md) e il codice di condotta in [`CODE_OF_CONDUCT.md`](.github/community/CODE_OF_CONDUCT.it.md) (originale in inglese: [`CODE_OF_CONDUCT.md`](CODE_OF_CONDUCT.md)).

## Autore

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/brand/lab-lockup-dark.png">
  <img alt="Codex Hash Research Laboratory" src="assets/brand/lab-lockup-light.png">
</picture>

Carlos Ulisses Flores. ORCID [0000-0002-6034-7765](https://orcid.org/0000-0002-6034-7765) · [ulissesflores.com](https://ulissesflores.com) · [Lattes](http://lattes.cnpq.br/6905246706890561)

[Pagina del progetto](https://ulissesflores.com/it/repositorios/brazil-governments-factcheck)

## Citazione

Citare il concept DOI 10.5281/zenodo.23604103 (risolve sempre alla versione più recente); un'esecuzione specifica si cita con il suo DOI di versione, mostrato nel record Zenodo di ogni release. Versioni: 1.1.0 (strato di evidenza causale, emendamenti 14 e 15) DOI di versione https://doi.org/10.5281/zenodo.23935141 (versione candidata: 10.5281/zenodo.23874109); 1.0.1 (errata sul debito estero, tornata 11, emendamenti 12 e 13) DOI di versione 10.5281/zenodo.23748065; 1.0.0 DOI di versione 10.5281/zenodo.23604137. Metadati: `CITATION.cff`, `codemeta.json`.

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

## Licenza

Codice: Apache-2.0. Documentazione, dati derivati e figure: CC BY 4.0 (`LICENSES/`, `NOTICE`). I file grezzi di terze parti vengono ridistribuiti dove la loro licenza lo permette; i documenti di grandi dimensioni (PDF, ZIP, fogli di calcolo, notizie) no, e sono registrati tramite hash e URL. Il marchio del Codex Hash Research Laboratory (`assets/brand/lab-lockup-*.png`) resta fuori dalle due licenze; la grafica del README disegnata dal codice segue la licenza della documentazione.

## Riferimenti di ancoraggio

Haber e Stornetta (1991) DOI 10.1007/bf00196791 · Peng (2011) DOI 10.1126/science.1213847 · Wilkinson et al. (2016) DOI 10.1038/sdata.2016.18 · Cysne e Coimbra-Lisboa (2004) DOI 10.1590/0101-35172004-1602. Elenco completo in `docs/it/METHODOLOGY.md`.
