# Metodologia

> [!NOTE]
> Lingua canonica: inglese. Lo stesso documento esiste in portoghese (Brasile), spagnolo,
> italiano ed ebraico. Tutti i numeri della prosa sono compilati da `output/results.json`
> tramite `scripts/make_docs.py`, in modo che le cinque versioni non possano divergere. La versione in ebraico
> è una traduzione automatica, senza revisione umana della resa da destra a sinistra.

## 1. La domanda

Un'infografica virale ("Governos do Brasil: economia, sociedade e marcos importantes", pubblicata
su X il 2026-10-18 con la didascalia "Perguntei ao ChatGPT…" e inoltrata su WhatsApp) stampa
57 numeri su otto governi brasiliani. Questo repository pone una sola domanda, circoscritta e
verificabile: **ogni numero stampato può essere riprodotto a partire da dati pubblici, secondo una regola fissata nel codice?**
Non stila classifiche di governi e non afferma né lascia intendere chi l'infografica sia stata fatta per
favorire: l'intenzione non si può misurare a partire dai dati.

## 2. Dati e catena di hash di acquisizione

Ogni file scaricato per questo studio è registrato in un `manifest.jsonl` (uno per cartella sotto
`data/raw/`), di sola aggiunta (append-only), con un oggetto JSON per riga che contiene `seq`, `url`, `timestamp_utc`,
`http_status`, `bytes`, `sha256` del file salvato e `prev_hash`.

```text
prev_hash(line 1) = sha256("")                       # the empty string
prev_hash(line i) = sha256(exact bytes of line i-1)  # LF included
```

Cambiare un solo byte di una riga vecchia cambia il suo hash e spezza tutti i `prev_hash` successivi. La stessa
idea, applicata all'intero repository, produce il sigillo (`output/provenance.json`):

```text
h_0 = sha256("")
h_i = sha256(h_{i-1} + path_i + sha256(file_i))      # files in lexicographic order of path
chain_hash = h_n
```

L'idea di collegare i record tramite hash crittografici, in modo che la storia non possa essere riscritta senza
essere rilevata, risale a Haber e Stornetta (1991, DOI 10.1007/bf00196791). I file che sono statistiche pubbliche
di governo e abbastanza piccoli vengono ridistribuiti; i documenti grandi di terze parti (PDF,
ZIP, pagine di notizie) sono conservati solo come hash più URL, e `python -m govfc.chain restore <folder>`
li scarica di nuovo e confronta i byte. Un'URL attiva può legittimamente servire una versione più recente:
una discrepanza significa "la fonte è cambiata o la copia è stata alterata", mai "prova di manomissione".

Qui la riproducibilità è definita a partire dall'**istantanea sigillata** (sealed snapshot), non da un nuovo download: alcuni
endpoint (per esempio la serie `IGP12_IGPDI12` di Ipeadata) restituiscono l'intera storia fino al
mese corrente, per cui un download fatto il mese successivo ha byte diversi.

## 3. Trascrizione dell'infografica

L'immagine è conservata con il suo hash (`data/infographic/`). Ogni numero stampato è stato trascritto
in `data/infographic/infografico-transcrito.csv` con la finestra o l'anno stampati accanto
(per esempio "1995-2002" o "1990 (referencia)"). Una cella con due valori ("8,4 -> 6,5")
diventa due righe. Un asterisco finale significa "stime o dati parziali" secondo la nota a piè
di pagina dell'infografica stessa.

## 4. Finestre: ciò che l'infografica stampa rispetto ai mandati effettivi

Ogni indicatore è valutato **sulla finestra stampata nell'infografica**. I mandati
(date di insediamento e di uscita, `data/curated/mandatos.csv`, con fonti) servono a mostrare ciò che
l'infografica lascia fuori e a costruire finestre che corrispondano ai mandati effettivi. L'infografica copre 8 dei
13 capi di governo tra il 1964 e il 2026 e omette il 34,3% dei mesi
(257,6 su 750,1): Castelo Branco, Geisel, Figueiredo, Sarney e Collor.
I mesi sono `days / 30.4375`.

## 5. Indicatori: specifica primaria e formule

Per ciascun indicatore si dichiara **una specifica primaria** (in `code/govfc/build_results.py`,
`ESPECIFICACAO`). Le alternative provate in aggiunta sono conservate accanto come *sensibilità*
e non cambiano mai il verdetto. Sono riportate con il loro conteggio (`n_alternativas`), perché
provare molte alternative e tenere la più vicina gonfia la concordanza per puro caso
(confronti multipli); conta la specifica primaria.

| Indicatore | Specifica primaria | Serie (titolare, codice) |
|---|---|---|
| Crescita del PIL | media aritmetica della crescita reale annua sulla finestra stampata | conti nazionali dell'IBGE (Istituto Brasiliano di Geografia e Statistica) tramite Ipeadata `SCN10_PIBG10` |
| Inflazione | IPCA mensile composto per anno solare; media aritmetica sulla finestra | BCB (Banca Centrale del Brasile) SGS 433 (IPCA); sensibilità: SGS 188 (INPC), 189 (IGP-M), 190 (IGP-DI), Ipeadata `IGP12_IGPDI12` |
| Disoccupazione | la serie la cui copertura include l'intera finestra, mai raccordata: PME vecchia (fino al 2002), PME nuova (2003-2015), PNAD Continua (dal 2012) | IBGE tramite Ipeadata `PME12_TDA12`, `PAN12_TD12`; SIDRA 4562 |
| Salario minimo | valore reale, dicembre dell'ultimo anno della finestra su dicembre dell'anno precedente | Ipea `GAC12_SALMINRE12` |
| Povertà | una sola serie, US$ 6,85/giorno (parità di potere d'acquisto, PPA, del 2017), nell'anno stampato | Piattaforma su Povertà e Disuguaglianza (PIP) della Banca Mondiale |
| Gini | una sola serie, reddito pro capite delle famiglie, nell'anno stampato | PIP della Banca Mondiale |
| Speranza di vita | una sola edizione (vintage), nell'anno stampato | WDI della Banca Mondiale `SP.DYN.LE00.IN` (World Population Prospects dell'ONU) |

**Medie.** L'infografica dice "média anual" (media annua). La lettura letterale è la
media aritmetica dei tassi annui, che è la specifica primaria. La media geometrica è
il miglior riassunto di tassi che si compongono (Fleming e Wallace 1986, DOI 10.1145/5666.5673) ed è
riportata come sensibilità; le due differiscono per meno di 0,3 punti percentuali in ogni finestra
dell'infografica, tranne che nell'iperinflazione (Itamar 1992-94: aritmetica 1504%, geometrica 1373%).

**Perché una fonte omogenea per gli indicatori sociali.** L'infografica confronta tra
governi, quindi il confronto ha senso solo all'interno di un unico metodo. Una prima versione del
motore prendeva l'IBGE dove aveva l'anno e la Banca Mondiale dove non l'aveva; questo mescola metodi
all'interno di una stessa riga ed è stato sostituito (vedi `CHANGELOG.md`).

## 6. La regola di verdetto

Una sola regola, in `code/govfc/verdict.py`, applicata in modo identico a ogni riga. Nessun registro data
la regola prima dei risultati: il rapporto esplorativo
sull'economia reale usa già le stesse due tolleranze, e quello sugli indicatori sociali un'altra. Sia *stampato* il numero così come stampato e *riprodotto* il numero ottenuto
con la specifica primaria.

| Verdetto | Condizione |
|---|---|
| riproduce | *riprodotto* arrotondato (metà verso l'alto) coincide con *stampato* al numero di decimali stampato |
| approssima | altrimenti, ma entro 0,3 punti percentuali (righe in percentuale) o entro il 5% relativo (qualsiasi riga) |
| non riproduce | oltre tale limite |
| non verificato | nessuna serie ufficiale copre la finestra o l'anno stampati |

**Limite dichiarato.** Le specifiche primarie sono state fissate dopo un passaggio esplorativo sui
dati (il `RESULTADO.md` di ciascuna area). I verdetti descrivono quindi come i numeri stampati
si rapportano ai dati pubblici; non sono un test di ipotesi preregistrato. Ciò che *è* stato preregistrato,
prima di scaricare qualsiasi dato, è l'elenco delle dimensioni omesse e il modo di riportarle
(`data/raw/preregistro/PREREGISTRATION.md`).

## 7. La dimensione monetaria

L'infografica non ha alcuna riga monetaria. Questo repository ne aggiunge una perché l'inflazione misurata da un
indice dei prezzi al consumo non è l'unico modo in cui la politica monetaria di un governo raggiunge le famiglie.

* La **base monetaria (M0)** e **M1** si possono raccordare su periodi lunghi; **M2, M3, M4** esistono come serie
  ufficiali solo da luglio 1988 e in **tre definizioni** (prima del 2001; la metodologia
  del 2001, ricostruita dalla Banca Centrale a partire dal 1988 e dismessa a giugno 2018; e la
  definizione "Novo" da dicembre 2001). Sono confrontate come **rapporto al PIL all'interno di ciascun
  regime**, mai come livelli tra regimi.
* **Cambi di moneta.** Il Brasile ha tagliato zeri cinque volte tra il 1967 e il 1994 (il Real vale
  CR$ 2.750 = R$ 1,00); i livelli nel SGS sono nella moneta dell'epoca e vengono convertiti prima di
  calcolare qualsiasi rapporto.
* **Signoraggio e tassa da inflazione.** La tassa da inflazione è il trasferimento dai detentori di moneta
  all'emittente attraverso la perdita di potere d'acquisto della base monetaria. Usiamo la formula mensile di
  Cysne e Coimbra-Lisboa (2004, DOI 10.1590/0101-35172004-1602, eq. 2) e riportiamo il trasferimento
  totale della tassa da inflazione (TIT, basato su M1), perché la definizione della base monetaria è cambiata
  nel 1980. Concetti: Bailey (1956, DOI 10.1086/257766) e Fischer (1982, DOI 10.1086/261057).
  La nostra implementazione riproduce la Tabella 1 degli stessi autori per il 1947-2003 con un errore assoluto medio
  di 0,18 punti percentuali del PIL (correlazione 0,9986); la scorciatoia annuale
  `pi/(1+pi) x M0/GDP` fallisce nell'iperinflazione (1980-1994, correlazione di circa -0,06) e la variazione
  della base monetaria sul PIL non è la tassa da inflazione (nel 1994 è il 4,9% del PIL contro l'1,0%,
  perché il Piano Real ha rimonetizzato l'economia).

## 8. Rotture di metodo e confronto all'interno di un unico metodo

Una serie può migliorare solo perché è cambiato il modo di calcolarla. Per ogni serie qui usata, il
repository registra (`data/curated/quebras.csv`) ogni rottura: data, metodo vecchio e nuovo, **il motivo
indicato dalla fonte stessa**, il verso dell'effetto, l'effetto misurato dove i due
metodi si sovrappongono (o "nessuna sovrapposizione"), e se la fonte presenta il cambiamento come un miglioramento.
Accanto a ogni confronto che attraversa una rottura viene mostrato un confronto **all'interno di un unico metodo**
(`comparativo-metodo-constante`). Le rotture ufficiali, che riguardano qualsiasi confronto e non sono colpa di
nessuno, sono tenute separate dalle scelte compiute dall'infografica stessa, che mescolano metodi in una stessa riga.

## 9. Dimensioni che l'infografica omette

L'elenco delle dimensioni omesse, la regola di inclusione e la regola di rendicontazione sono state scritte prima di scaricare
uno qualsiasi di quei dati (`data/raw/preregistro/PREREGISTRATION.md`), ancorate alla
Costituzione del Brasile (art. 6, 215-216, 225) e al testo stesso dell'infografica. Ogni
indicatore raccolto è riportato per tutti i governi, in entrambe le direzioni.

## 10. Limiti

1. I verdetti dipendono dalla specifica primaria; gli elenchi di sensibilità mostrano quanto.
2. Alcune serie hanno lacune per costruzione (non esiste una serie ufficiale di disoccupazione per il 1968-73; l'IPCA
   inizia nel 1980; non c'è la PNAD per il 1994).
3. I siti di terze parti cambiati durante la raccolta sono registrati tramite hash, non archiviati.
4. La catena di hash prova che un file non è cambiato da quando è stato registrato qui; non
   prova che la fonte avesse ragione.
5. L'intenzione non è misurata. Nulla di quanto qui scritto dice chi l'infografica intendesse favorire.

## 11. Fase 2: l'indice composito

La fase 1 (sezioni da 1 a 10) non assegna punteggi: riproduce numeri stampati e mostra serie grezze con
le loro rotture di metodo. La fase 2 aggiunge **un indice composito delle condizioni di vita**, le cui
regole sono state scritte e sigillate nella catena di hash (`data/raw/preregistro/PREREGISTRATION-FASE-2.md`)
prima di calcolare qualsiasi aggregato. L'indice misura le condizioni del paese durante ogni mandato, non
il merito di un governo; la parola "governo" non è nel suo nome, e la causalità è lasciata al lettore.

* **Tre porte.** Un elemento entra solo se (1) la sua direzione di lettura ("più è meglio" o "meno è
  meglio") è stabilita in un articolo sottoposto a revisione paritaria con DOI verificato su Crossref e
  quartile 1 nello SJR; (2) non è un composito di terzi che porta già dei pesi; (3) il suo concetto non è
  già conteggiato ("un concetto, una volta"). La letteratura grigia non sostiene nessuna regola.
* **Due strati pubblicati.** Il nucleo consensuale (N, 12 aree) e il blocco delle premesse economiche (P),
  le cui direzioni sono premesse dichiarate dell'autore (più industria manifatturiera, meno consumi
  pubblici, più apertura commerciale, meno proprietà statale dell'economia), con la letteratura a favore e
  contro citata fianco a fianco. L'indice è pubblicato come N e N+P; oggi 39 elementi in 13 aree.
* **Soglie congelate.** Prima la polarità (un elemento "meno è meglio" entra moltiplicato per -1), poi una
  scala da 0 a 100 per elemento: 0 = peggior valore e 100 = miglior valore osservato in Brasile nel periodo
  base 1995-2024, senza troncamento (un valore fuori dal periodo base può superare 100 o scendere sotto 0 ed è mostrato così).
* **Pesi.** Il giudizio dichiarato è uguale importanza di ogni area e, dentro l'area, di ogni elemento. La
  preregistrazione poi regola i pesi delle aree finché l'importanza effettiva di ogni area (il rapporto di
  correlazione tra area e indice, Paruolo, Saisana e Saltelli 2013) sia uguale, entro limiti; in questa
  edizione la regolazione non è convergita entro i limiti, quindi l'indice usa i pesi nominali uguali e lo
  dichiara, esattamente come prescrive la preregistrazione. Scenari pubblicati con l'indice: pesi uguali,
  aggregazione geometrica e non compensativa (Mazziotta e Pareto 2016), soglie per percentile, ultimo
  valore riportato e 10.000 estrazioni Dirichlet dei pesi di area, che danno la fascia dal 5 % al 95 %
  della chiusura di ogni mandato e la quota di estrazioni in cui ogni mandato conserva la posizione.
* **Rotture e lacune.** Una rottura di metodo è concatenata solo attraverso una sovrapposizione misurata
  (differenza media per tassi e quote, rapporto medio per livelli, con l'effetto stampato sull'elemento);
  senza sovrapposizione resta la base più lunga e l'elemento semplicemente si ferma. Nessuna imputazione: un
  elemento mancante esce dalla media dell'area in quell'anno, e l'indice non è calcolato per un anno con
  meno del 70 % degli elementi del nucleo.
* **Frequenza.** Indice annuale dal 1995 e mensile da gennaio 1996 (emendamento 06), con candela per anno
  (apertura = dicembre precedente, chiusura = dicembre) e candela per mandato (apertura = anno precedente
  all'insediamento, chiusura = ultimo anno del mandato; FHC apre nel 1995 perché il 1994 non esiste).
* **Chiusura dell'indice del nucleo (N) per mandato, come pubblicata:** FHC 33,6, Lula 1-2 75,4,
  Dilma 57,5, Temer 58,8, Bolsonaro 63,9, Lula 3 83,0. Il centro della tabella
  non si separa sotto le estrazioni dei pesi; la prima e l'ultima posizione sì. Questa è descrizione di
  condizioni, con tendenze secolari (speranza di vita, scolarità) che spingono verso l'alto ogni mandato successivo.

Decisioni di implementazione registrate dopo il sigillo, che non sono emendamenti: l'elemento
`v2clstown` di V-Dem entra con la scala come la definisce il codebook (un valore maggiore significa meno
proprietà statale), così la premessa sigillata è preservata; le premesse economiche formano un'area
propria in N+P; i rapporti sul PIL usano il denominatore a prezzi di mercato.

## 12. Emendamenti datati alla preregistrazione

La preregistrazione originale non viene mai riscritta. Ogni modifica è un emendamento datato, sigillato
nella stessa catena di hash; alcuni sono stati scritti dopo aver guardato dati o risultati e lo dichiarano, tra cui 08, 13 e 14 (15 finora, in
`data/raw/preregistro/`): 01, i gruppi di confronto ("il mondo": mondo, America Latina e Caraibi, reddito
medio-alto e sette paesi latinoamericani, una fonte per indicatore), la dinamica descrittiva dentro ogni
mandato e i semafori di affidabilità del dato; 02, la vista a candele, la finestra pre-Real e la regola
per anno; 03, moneta, fisco, tributi, burocrazia, Stato, il "salvadanaio" (R$ 100 mila del dicembre 1994
seguiti nel tempo), prezzi dei prodotti in ore di lavoro e la vista terminale; 04, candele annuali sui
tassi, mai su un livello che sale soltanto; 05, una pagina con due livelli, la cella "inizio -> fine" e le
correzioni dei dati della revisione del 2026-10-20; 06, l'indice mensile; 07, 08, 09 e 10, lo strato della
letteratura (sezione 14); 11, i cinque item dell'indice che si fermano al 2014-2015 restano come sono, mai
prolungati; 12, quattro episodi istituzionali nello strato della letteratura (indipendenza della banca
centrale, regole fiscali come classe, libertà di stampa, indipendenza giudiziaria), tornata 11; 13, la libertà
di espressione e di stampa del V-Dem entra nel terminale come contesto e non fa punteggio, perché scelta dopo
la pubblicazione dell'indice (dichiarata post hoc). Parametri scelti dopo l'emendamento 05 e dichiarati qui: un valore di inizio o di
fine può discostarsi dal limite del mandato al massimo di 13 mesi per le serie infrannuali e di 35 mesi per
le serie annuali (la PNAD ha saltato 1994, 2000 e 2010, e il Saeb è biennale); il mandato in corso termina
sull'ultimo valore pubblicato, con la data stampata; quando due basi coprono un mandato, quella con il
minor ritardo totale è la principale, altrimenti la cella dice "nessuna base unica" e mostra il valore in ogni base.

## 13. Lettura per mandato e il terminale

La domanda "il governo è stato buono o cattivo" riceve risposta solo per descrizione, in tre strati
separati che la pagina mostra fianco a fianco e non somma mai: (1) l'indice e gli elementi che si sono
mossi di più dentro la finestra della candela del mandato, in punti da 0 a 100 entro le soglie; (2) Brasile
meno America Latina e Caraibi sulla stessa serie della stessa fonte, nell'anno precedente all'insediamento
e nell'ultimo anno del mandato; (3) la griglia di tutti gli indicatori, "inizio -> fine" su una base
omogenea per cella. Un aggregato esplorativo "contro tendenza" è stato calcolato e scartato, perché non era
preregistrato e la tendenza includeva gli anni del mandato stesso. Il terminale porta 103
indicatori in 19 domini; una serie con due basi è disegnata come due linee e non è mai letta
attraverso la rottura.

## 14. Lo strato della letteratura

L'unico strato che parla di cause lo fa con le parole degli autori di studi sottoposti a revisione
paritaria, sotto un protocollo di ricerca sigillato prima di cercare (emendamento 07, modificato da 08,
09, 10 e 12). Per ogni episodio dichiarato (Plano Real, obiettivi di inflazione, Bolsa Família, crisi del
2008, recessione del 2014-16, riforme del lavoro e delle pensioni, controllo della deforestazione, debito
estero e riserve, tra gli altri; 27 episodi), due interrogazioni brevi (inglese e portoghese)
vanno a OpenAlex, e ogni lavoro restituito è elencato con il suo stato e il motivo dell'esclusione. Un
lavoro è incluso solo se (a) ha un DOI; (b) la sua rivista è quartile 1 nell'edizione 2024 dello SJR; (c) il
Brasile compare nel titolo o nell'abstract; (d) un disegno di identificazione di una lista chiusa è nominato
nell'abstract (differenze nelle differenze, discontinuità, variabili strumentali, controllo sintetico,
randomizzato, esperimento naturale, studio di evento, propensity score, modello strutturale o di
equilibrio generale, tra gli altri, abbinati su confine di parola); (e) Crossref lo registra come articolo di
rivista. Fino a due frasi di risultato sono citate dall'abstract. Non c'è voto, somma né verdetto; il
conteggio per mandato riflette gli anni trascorsi e gli episodi dichiarati, mai la qualità del governo né il
segno dei risultati.

Cinque tornate sono pubblicate con i loro numeri, e la scelta delle interrogazioni tra le tornate ha
guardato solo a quanti lavori restituiva ogni chiamata, mai a quali articoli comparivano: la tornata 07
(ricerca a testo pieno ordinata per citazioni, tetto 40) ha restituito 1.329 lavori e ne ha inclusi
7; la tornata 08 (titolo e abstract, per rilevanza, tetto 100) ha restituito 532 e ne ha
inclusi 14; la tornata 09 (interrogazioni brevi, tetto 200) ha restituito 5.457 e ne ha inclusi
36; la tornata 10 (il grezzo della tornata 09 più tre episodi su debito estero, riserve e debito
pubblico) ha restituito 6.497 e ne ha inclusi 38; la tornata 11 (emendamento 12: lo stesso
grezzo più quattro episodi istituzionali, con l'ipotesi dell'editore che l'autonomia della banca centrale e i
limiti di spesa "impediscano di peggiorare" registrata nell'emendamento e mai affermata dalla pagina) ha
restituito 7.487 e ne ha inclusi 43; per l'indipendenza giudiziaria non è passato nessuno
studio. La pagina mostra l'ultima tornata.
Limitazioni dichiarate: molte riviste brasiliane sono fuori dallo SJR o pubblicano senza DOI; un disegno
abbinato per parola ammette lavori che lo menzionano soltanto (un profilo di coorte, un necrologio, un
appello all'azione), che restano elencati perché rimuoverli a mano sarebbe un giudizio; diversi episodi
hanno un'assenza dichiarata, compreso quello del debito estero.

## 15. Debito estero e il costo di portare il debito pubblico

La dimensione "posizione esterna" della preregistrazione originale nomina il debito estero, quindi questo
è uno strato descrittivo della fase 1 (raccolta `data/raw/externo-fase3/`), con ogni codice di serie preso
dalla Nota Esplicativa della stessa Banca Centrale del 24 febbraio 2026, che li nomina uno per uno. La
Banca Centrale pubblica due concetti di debito estero lordo, mostrati come due linee etichettate che non
sono mai sommate né raccordate: il concetto ristretto (prestiti, titoli emessi all'estero e credito
commerciale, SGS 3684, trimestrale dal 1972), che è quello dei titoli di giornale, e il concetto BPM6 (il
ristretto più le operazioni infragruppo e i titoli del mercato domestico detenuti da non residenti,
SGS 25563, dal 2002), che la Banca Centrale chiama "il debito estero brasiliano". A 2026-06 erano a
US$ 407,1 miliardi e US$ 869,5 miliardi. Tre rapporti che la Banca Centrale ha
interrotto nel febbraio 2026 sono mostrati come pubblicati e mai prolungati: debito estero lordo su PIL
(SGS 11407), **debito estero netto su PIL (SGS 11409)** e la quota del settore pubblico (SGS 11408); la
posizione patrimoniale netta sull'estero su PIL (SGS 12506) completa l'insieme.

Il concetto netto conta per un titolo dell'ottobre 2026 che diceva che il Brasile "è tornato debitore".
La definizione della stessa Banca Centrale sottrae dal debito lordo ristretto non solo le riserve ma
anche i crediti brasiliani all'estero e le attività delle banche commerciali all'estero
(US$ 36,6 miliardi a 2025-12, dalla Tabella 31 della Nota di gennaio 2026). Il livello di
quel debito estero netto è ancora pubblicato (SGS 3685, trimestrale dal 1987) ed è mostrato così com'è:
US$ 5,1 miliardi a 2026-06, il primo valore positivo da 2007-09. Ciò che i
titoli hanno chiamato "riserve di US$ 402 miliardi" è l'insieme di attività che la Banca Centrale sottrae,
non le riserve nel concetto di cassa. La serie coincide con la Tabella 31 in tutti i trimestri in cui
entrambe esistono; dicembre 2025, che la Nota riportava come stima di US$ -17,2 miliardi, appare
rivisto a US$ -8,7 miliardi. Il rapporto sul PIL (SGS 11409) è stato interrotto e non viene
prolungato; l'ultimo ufficiale era -0,9 % del PIL a 2025-09. La pagina disegna debito
lordo e riserve insieme e dichiara che la loro differenza non è il debito estero netto. **Errata corrige
(2026-10-24).** La prima versione di questa sezione affermava che non c'era alcun valore ufficiale del 2026
in nessun concetto e che il titolo calcolava "lordo meno riserve"; entrambe le affermazioni erano sbagliate,
e la correzione è registrata nel CHANGELOG. Il costo di portare il debito pubblico entra attraverso gli interessi
nominali e il risultato nominale del settore pubblico consolidato su 12 mesi in quota del PIL (BCB, NFSP),
accanto al debito pubblico lordo e netto già mostrati. Il confronto mondiale usa un terzo concetto, lo
stock di debito estero sul reddito nazionale lordo della Banca Mondiale, solo per il Brasile e il gruppo
a reddito medio-alto, perché quella fonte non ha un aggregato per il mondo né per l'America Latina e non
copre nessun paese ad alto reddito.

## 16. Limitazioni delle fasi 2 e 3

1. Le componenti dell'indice erano state viste prima che le regole della fase 2 fossero sigillate (la
   griglia per mandato era già pubblicata); ciò che il sigillo protegge è la lista, le direzioni, le soglie,
   i pesi e l'aggregazione, fissati prima di calcolare l'aggregato e applicati allo stesso modo a ogni mandato.
2. Cinque elementi dell'indice si fermano nel 2014-2015 perché la PNAD Contínua non si sovrappone alla
   PNAD e la preregistrazione vieta di concatenare senza sovrapposizione; i mandati successivi sono letti
   con meno elementi, e la copertura lo dice.
3. Il filtro della letteratura è severo e meccanico; misura ciò che riviste Q1 con disegno nominato hanno
   pubblicato sul Brasile, non ciò che si sa.
4. La regolazione dei pesi per importanza effettiva non è convergita; i pesi nominali uguali sono il
   ripiego dichiarato, e l'importanza realmente esercitata da ogni area è pubblicata, non corretta.

## 17. Riferimenti

* Atkinson, A. B. (1970). On the measurement of inequality. *Journal of Economic Theory* 2(3),
  244-263. DOI 10.1016/0022-0531(70)90039-6
* Bailey, M. J. (1956). The welfare cost of inflationary finance. *Journal of Political Economy*
  64(2), 93-110. DOI 10.1086/257766
* Cysne, R. P.; Coimbra-Lisboa, P. C. (2004). Imposto inflacionário e transferências
  inflacionárias no Brasil: 1947-2003. *Revista de Economia Política* 24(4), 632-637.
  DOI 10.1590/0101-35172004-1602
* Fischer, S. (1982). Seigniorage and the case for a national money. *Journal of Political
  Economy* 90(2), 295-313. DOI 10.1086/261057
* Fleming, P. J.; Wallace, J. J. (1986). How not to lie with statistics: the correct way to
  summarize benchmark results. *Communications of the ACM* 29(3), 218-221.
  DOI 10.1145/5666.5673
* Haber, S.; Stornetta, W. S. (1991). How to time-stamp a digital document. *Journal of
  Cryptology* 3, 99-111. DOI 10.1007/bf00196791
* Barrionuevo, A. (2015). A formação distorcida de preços administrados na experiência
  brasileira recente. *Revista de Economia Política* 35(3), 475-491.
  DOI 10.1590/0101-31572015v35n03a06
* Peng, R. D. (2011). Reproducible research in computational science. *Science* 334(6060),
  1226-1227. DOI 10.1126/science.1213847
* Wilkinson, M. D. et al. (2016). The FAIR Guiding Principles for scientific data management and
  stewardship. *Scientific Data* 3, 160018. DOI 10.1038/sdata.2016.18

Riferimenti di metodo e di direzione della fase 2 (29 articoli, tutti quartile 1 nello SJR,
ogni record di Crossref salvato con il suo hash in `data/raw/referencias-fase2/`):

* Arcand, J. L.; Berkes, E.; Panizza, U. (2015). Too much finance? *Journal of Economic Growth*. DOI 10.1007/s10887-015-9115-2
* Assunção, J.; Gandour, C.; Rocha, R. (2023). DETER-ing deforestation in the Amazon. *American Economic Journal: Applied Economics*. DOI 10.1257/app.20200196
* Becker, W.; Saisana, M.; Paruolo, P.; Vandecasteele, I. (2017). Weights and importance in composite indicators. *Ecological Indicators*. DOI 10.1016/j.ecolind.2017.03.056
* Bergh, A.; Henrekson, M. (2011). Government size and growth: a survey. *Journal of Economic Surveys*. DOI 10.1111/j.1467-6419.2011.00697.x
* Blanchflower, D. G.; Bell, D. N. F.; Montagnoli, A.; Moro, M. (2014). The happiness trade-off between unemployment and inflation. *Journal of Money, Credit and Banking*. DOI 10.1111/jmcb.12154
* Böhringer, C.; Jochem, P. E. P. (2007). Measuring the immeasurable: a survey of sustainability indices. *Ecological Economics*. DOI 10.1016/j.ecolecon.2007.03.008
* Coppedge, M. et al. (2011). Conceptualizing and measuring democracy: a new approach. *Perspectives on Politics*. DOI 10.1017/s1537592711000880
* Decancq, K.; Lugo, M. A. (2013). Weights in multidimensional indices of wellbeing: an overview. *Econometric Reviews*. DOI 10.1080/07474938.2012.690641
* Di Tella, R.; MacCulloch, R. J.; Oswald, A. J. (2001). Preferences over inflation and unemployment. *American Economic Review*. DOI 10.1257/aer.91.1.335
* Fleurbaey, M. (2009). Beyond GDP: the quest for a measure of social welfare. *Journal of Economic Literature*. DOI 10.1257/jel.47.4.1029
* Frankel, J. A.; Romer, D. (1999). Does trade cause growth? *American Economic Review*. DOI 10.1257/aer.89.3.379
* Greco, S.; Ishizaka, A.; Tasiou, M.; Torrisi, G. (2019). On the methodological framework of composite indices. *Social Indicators Research*. DOI 10.1007/s11205-017-1832-9
* Hansen, M. C. et al. (2013). High-resolution global maps of 21st-century forest cover change. *Science*. DOI 10.1126/science.1244693
* Hidalgo, C. A.; Hausmann, R. (2009). The building blocks of economic complexity. *Proceedings of the National Academy of Sciences*. DOI 10.1073/pnas.0900943106
* Klugman, J.; Rodríguez, F.; Choi, H.-J. (2011). The HDI 2010: new controversies, old critiques. *Journal of Economic Inequality*. DOI 10.1007/s10888-011-9178-z
* Lovejoy, T. E.; Nobre, C. (2018). Amazon tipping point. *Science Advances*. DOI 10.1126/sciadv.aat2340
* Marquardt, K. L.; Pemstein, D. (2018). IRT models for expert-coded panel data. *Political Analysis*. DOI 10.1017/pan.2018.28
* Mazziotta, M.; Pareto, A. (2016). On a generalized non-compensatory composite index. *Social Indicators Research*. DOI 10.1007/s11205-015-0998-2
* McMann, K. et al. (2020). Why low levels of democracy promote corruption and high levels diminish it. *Political Research Quarterly*. DOI 10.1177/1065912919862054
* McMann, K. et al. (2022). Assessing data quality: an approach and an application. *Political Analysis*. DOI 10.1017/pan.2021.27
* Mian, A.; Sufi, A.; Verner, E. (2017). Household debt and business cycles worldwide. *Quarterly Journal of Economics*. DOI 10.1093/qje/qjx017
* Nepstad, D. et al. (2014). Slowing Amazon deforestation through public policy. *Science*. DOI 10.1126/science.1248525
* Paruolo, P.; Saisana, M.; Saltelli, A. (2013). Ratings and rankings: voodoo or science? *Journal of the Royal Statistical Society, Series A*. DOI 10.1111/j.1467-985x.2012.01059.x
* Ravallion, M. (2012). Mashup indices of development. *World Bank Research Observer*. DOI 10.1093/wbro/lkr009
* Ravallion, M. (2012). Troubling tradeoffs in the Human Development Index. *Journal of Development Economics*. DOI 10.1016/j.jdeveco.2012.01.003
* Rodríguez, F.; Rodrik, D. (2000). Trade policy and economic growth: a skeptic's guide. *NBER Macroeconomics Annual*. DOI 10.1086/654419
* Rodrik, D. (2016). Premature deindustrialization. *Journal of Economic Growth*. DOI 10.1007/s10887-015-9122-3
* Saisana, M.; Saltelli, A.; Tarantola, S. (2005). Uncertainty and sensitivity analysis techniques as tools for the quality assessment of composite indicators. *Journal of the Royal Statistical Society, Series A*. DOI 10.1111/j.1467-985x.2005.00350.x
* Wacziarg, R.; Welch, K. H. (2008). Trade liberalization and growth: new evidence. *World Bank Economic Review*. DOI 10.1093/wber/lhn007

I riferimenti di direzione di ogni elemento dell'indice e quelli di metodo del terminale (135
voci, ognuna con il suo DOI) sono in `docs/references-q1.bib`. Ogni DOI è stato verificato rispetto al
record di Crossref, salvato con il suo hash in `data/raw/referencias/` e `data/raw/referencias-fase2/`.
