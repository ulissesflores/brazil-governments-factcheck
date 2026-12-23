<div align="center">

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/brand/banner-es-dark.svg">
  <img alt="Radiografía de Brasil por Gobierno: cerca de la mitad de los números de un infográfico viral no se reproduce con la serie pública primaria fijada en código, y cerca de un tercio de los meses desde 1964 queda fuera." src="assets/brand/banner-es-light.svg">
</picture>

**57 números de un infográfico viral sobre gobiernos brasileños, comprobados contra datos públicos bajo una regla fijada en código, y un registro de lo que el infográfico dejó fuera. Sin nota de mérito.**

[English](README.md) · [Português (Brasil)](README.pt-BR.md) · **Español** · [Italiano](README.it.md) · [עברית](README.he.md)

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.23604103.svg)](https://doi.org/10.5281/zenodo.23604103)
![license: Apache-2.0 + CC BY 4.0](https://img.shields.io/badge/license-Apache--2.0%20%2B%20CC%20BY%204.0-blue)
![python](https://img.shields.io/badge/python-3.11%20%7C%203.12-informational)
![tests](https://img.shields.io/badge/tests-137_test_functions-success)
![reproducible](https://img.shields.io/badge/reproducible-SHA--256_chain-success)
[![OpenSSF Best Practices](https://www.bestpractices.dev/projects/18568/badge)](https://www.bestpractices.dev/projects/18568)

</div>

> [!IMPORTANT]
> **Hallazgo.** De los 57 números del infográfico, 29 no se reproducen con la serie pública primaria y la ventana fijadas en código para cada uno (doce de ellos quedan dentro de la tolerancia con otra serie, ventana o forma de cálculo que el repositorio también probó). 2 se reproducen con la precisión impresa; los demás se aproximan o no pudieron comprobarse. Las especificaciones se fijaron después de una pasada exploratoria: esto es una descripción, no una prueba prerregistrada. El infográfico también deja fuera cinco gobiernos, cerca de un tercio de los meses entre 1964 y 2026.
> Este repositorio no otorga nota de mérito a ningún gobierno. La intención no puede medirse a partir de datos.

> [!NOTE]
> El hebreo es una traducción automática, sin revisión humana de la presentación de derecha a izquierda.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/brand/cards-es-dark.svg">
  <img alt="Cuatro tarjetas de hallazgos: los números impresos que no se reproducen, los que se reproducen con la precisión impresa, la parte de los meses de los mandatos que el infográfico deja fuera y los episodios de política sin ningún estudio del cuartil superior." src="assets/brand/cards-es-light.svg">
</picture>

**Artículo y registro.** El método completo está en [`docs/es/METHODOLOGY.md`](docs/es/METHODOLOGY.md), también en inglés, portugués, italiano y hebreo (`docs/<lang>/METHODOLOGY.md`); el registro citable es el [depósito en Zenodo](https://doi.org/10.5281/zenodo.23604103). No hay un PDF de artículo aparte en este repositorio.

## Qué aporta

1. **Una regla de veredicto fijada en código** (`code/govfc/verdict.py`), aplicada a cada número del infográfico, con la especificación primaria declarada por indicador y cada alternativa probada informada como sensibilidad.
2. **Datos con una cadena de hash (hash chain).** Cada archivo se registra en un `manifest.jsonl` de solo adición (append-only), en el que cada línea lleva el hash de la anterior (muchas entradas se registraron después de la descarga, con la fecha del archivo); después, el código, las pruebas, los datos, la documentación y los resultados listados en `output/provenance.json` se sellan con un único `chain_hash` SHA-256.
3. **Un catálogo de quiebres de método y de regla** (229 entradas), con el motivo que da cada fuente (o un aviso explícito donde no da ninguno), el efecto medido donde dos métodos se solapan y qué celdas del infográfico cruzan cada quiebre; más una capa curada de 279 indicadores cuyas series nacionales suman 26.490 observaciones en `data/curated/observations.csv` (las filas de educación por estado van en un segundo archivo), con la edición de la fuente (vintage) en cada fila.

## De un vistazo

| Elemento | Valor |
|---|---|
| Números impresos en el infográfico | 57 |
| Se reproducen / se aproximan / no se reproducen / no verificados | 2 / 19 / 29 / 7 |
| Meses de 1964-2026 que el infográfico omite | 257,6 de 750,1 (34,3%) |
| Observaciones en `observations.csv` / indicadores / quiebres de método | 26.490 / 279 / 229 |
| Ítems del índice / indicadores del terminal / estudios Q1 en la capa de literatura | 39 / 103 / 43 |
| Enmiendas fechadas al prerregistro | 15 |
| Episodios de política: sin estudio Q1 / solo con estudios que no miden la política / con alguno que la mide | 10 / 10 / 7 |
| Dependencias en tiempo de ejecución | ninguna (biblioteca estándar de Python, 3.11+); el paso de pruebas necesita pytest y Pillow |

Los meses son días divididos por el mes medio; la breve Junta Militar cuenta dentro de la columna de los dos presidentes que la rodean.

## Inicio rápido

El paso de pruebas de `run_all.py` necesita pytest y Pillow: ejecute antes `pip install -r requirements.txt`, en un entorno virtual. Sin ellos la ejecución termina con `run_all: FAILED` en el paso de pruebas. Sustituya `<repository-url>` por `https://github.com/ulissesflores/brazil-governments-factcheck` y `<repository>` por `brazil-governments-factcheck`.

```bash
git clone <repository-url> && cd <repository>
python3 run_all.py
```

La salida esperada termina con:

```text
run_all: OK [Track 1 (sealed series, no network)]
```

La Vía 1 no necesita red: reconstruye la capa curada y los resultados a partir de las series selladas, ejecuta las pruebas y verifica el sello y las cadenas de adquisición. La Vía 2 (`python3 run_all.py --full`) empieza descargando de nuevo los archivos grandes de terceros de las colecciones de primer nivel que se conservan solo como hash más URL, y vuelve a ejecutar los scripts de derivación de las colecciones de economía y social (las colecciones anidadas se comprueban solo por hash). Nueve manifests registran rutas de la máquina que hizo las descargas: para esos archivos, la verificación cubre la cadena de registros, no los archivos, y la vía completa no los restaura en el clon. Véase `REPRODUCIBILITY.md`.

<p align="center">
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/demo/verify-dark.gif">
  <img alt="Grabación de la terminal: la verificación de procedencia recalcula el sello del repositorio y las cadenas de adquisición; después pasan las pruebas del README." src="assets/demo/verify-light.gif">
</picture>
</p>

## Resultados

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/brand/chart-es-dark.svg">
  <img alt="Gráfico de barras de los números impresos por veredicto: la barra mayor son los que no se reproducen y la menor los que se reproducen con la precisión impresa." src="assets/brand/chart-es-light.svg">
</picture>

De los demás números, 19 se aproximan y 7 no tienen serie ni observación para la ventana o el año impreso. Los cinco gobiernos omitidos suman el 34,3% de los meses (257,6 de 750,1). La radiografía descrita abajo tiene 103 indicadores.

El infográfico rehecho (cada número se lee de `output/results.json`; `tests/test_figures.py` comprueba las etiquetas de la figura redibujada por el código):

![Marcador de veredictos: los números impresos y los reproducidos, celda por celda](output/figures/placar.es.svg)

Cada celda muestra arriba el número impreso y abajo el número reproducido, con una marca de veredicto que nunca depende solo del color; un guion indica dónde no fue posible reproducir.

## Más allá de la infografía: las capas añadidas

Las reglas de las capas siguientes están en los archivos de prerregistro de `data/raw/preregistro/`: el índice en el prerregistro de la fase dos, las capas y cambios posteriores en 15 enmiendas fechadas, nunca reescritas. La capa de deuda externa no tiene enmienda. Los propios archivos registran los puntos en que una decisión vino después de mirar los datos. Las reglas de las cuatro primeras capas están también en `docs/es/METHODOLOGY.md`, secciones 11 a 16; las de la capa de evidencia causal están en sus enmiendas.

1. **Un índice compuesto de condiciones de vida** (39 ítems en 13 áreas, `output/indice.json`): cada ítem entra con una dirección de lectura establecida en un artículo de cuartil 1, salvo cuatro premisas económicas declaradas por el autor (más industria, menos consumo del gobierno, más apertura comercial, menos propiedad estatal), puntuado contra límites de referencia congelados 1995-2024, con pesos iguales declarados, escenarios publicados y 10.000 sorteos de pesos. Describe las condiciones durante cada mandato que cubre, y tendencias de largo plazo, como la esperanza de vida, empujan hacia arriba los mandatos más recientes; no clasifica méritos.
2. **Un terminal de 103 indicadores en 19 dominios** (`output/terminal.json`, página `output/raio-x.html`), una base homogénea por celda, dos bases dibujadas como dos líneas y nunca empalmadas (las líneas derivadas de ingreso usan la encuesta comparable más reciente de cada año), y una lectura por mandato en tres capas separadas: el índice, Brasil menos América Latina en la misma fuente y la cuadrícula "inicio -> fin".
3. **Una capa de literatura** (27 episodios, 5 rondas publicadas, 43 estudios, `output/literatura.json`): estudios de cuartil 1 vinculados a los episodios, cuyo propio resumen nombra un diseño de identificación (diez de los episodios no tienen ninguno, y no todo estudio mide la política del episodio, ver la capa de evidencia causal), hallados por un protocolo de búsqueda sellado antes de buscar, toda obra devuelta listada con su motivo de exclusión, sin nota y sin veredicto.
4. **Deuda externa y el costo de la deuda pública** (`data/raw/externo-fase3/`): los dos conceptos de deuda externa bruta del Banco Central mostrados por separado, su razón de deuda neta discontinuada mostrada tal como se publicó y nunca prolongada, y los intereses nominales y el resultado nominal del sector público; no se extrapola ningún valor de 2026 de la razón de deuda neta discontinuada (los niveles de deuda neta que el Banco Central aún publica quedan aparte).
5. **Una capa de evidencia causal** (`output/pesquisa-causal.json`, enmiendas 14 y 15): para cada uno de los 27 episodios de política, qué midió la literatura de forma causal, con qué fuerza de identificación (cuatro niveles), si el estudio mide la política del episodio y en qué dirección. Tres capas, nunca sumadas: revistas Q1 revisadas por pares (43 estudios), documentos de trabajo (24) y una búsqueda exploratoria posterior (11). Un mapa de quién tenía el poder de decidir, según la norma (124 líneas de acto o norma, cada una con fuente primaria o marcada como sin fuente), y el peso de tarjetas y viajes en el gasto primario por mandato. En la capa de revistas, 10 episodios no tienen estudio elegible encontrado, 10 tienen solo estudios que no miden la política y 7 tienen al menos uno que la mide (4 sin reserva). Dos modelos de IA (Grok y Gemini) codificaron cada estudio; en la capa de revistas, su concordancia más allá del azar (kappa de Cohen) es de nueve décimos en la fuerza de identificación y de la mitad en si el estudio mide la política. No mide competencia ni clasifica gobiernos.

## Qué se afirma y qué no

| Afirmado | No afirmado | Congelado (no puede volver a ejecutarse) |
|---|---|---|
| Cada número impreso se comparó con datos públicos bajo una regla fijada en código | Que algún gobierno sea mejor o peor | La imagen original y la captura de la publicación en X |
| Las fuentes, las ediciones y los quiebres de método se registran y llevan hash | Que el infográfico se hiciera para favorecer a alguien | Páginas de terceros que cambiaron después de la recolección (registradas por hash) |
| Las alternativas probadas se listan junto a la especificación primaria | Que los veredictos sean una prueba prerregistrada: las especificaciones se fijaron después de una pasada exploratoria | URL activas que ahora sirven una versión más reciente |

Donde la etiqueta impresa y la serie pública difieren en geografía o definición (el desempleo se imprime para regiones metropolitanas, y la serie usada tras el cambio de encuesta es nacional), la nota del veredicto dice qué serie se usó.

## Integridad

```bash
python3 make_provenance.py --verify
```

recalcula el `chain_hash` y las cadenas de adquisición. La cadena de hash se define en `docs/es/METHODOLOGY.md`; la idea de enlazar registros mediante hashes para que la historia no pueda reescribirse sin ser detectada es de Haber y Stornetta (1991). Las figuras de `output/figures/` llevan impreso el sello de la última versión publicada, no el de esta rama: ningún dato cambió desde entonces, por eso no se redibujaron. Ese sello está registrado en `timestamps/`; para comprobarlo, abra la etiqueta de esa versión y ejecute el mismo comando.

## Estructura

```text
code/govfc/        verdict rule, hash chain, results, curated layer, figures
data/raw/          downloaded files, derivation scripts, manifest.jsonl per folder
data/curated/      observations, indicators, method breaks, terms of office
data/infographic/  the image (hash) and its transcription
output/            results.json, series.json, provenance.json, figures
docs/<lang>/       methodology in five languages
tests/             published numbers are test assertions
```

También en el árbol: `assets/brand/` (el arte del README, dibujado por `make_brand.py` a partir de las salidas selladas), `assets/demo/` (las grabaciones de la terminal) y `tests_readme/` (pruebas del arte del README, de la paridad entre idiomas y de los números principales).

## Cómo contribuir

Un veredicto, una edición de fuente o un quiebre de método que parezca erróneo es bienvenido como issue; las plantillas piden el archivo y el valor. Las reglas y la puerta de verificación están en [`CONTRIBUTING.md`](.github/community/CONTRIBUTING.es.md) (en español; el original en inglés es [`CONTRIBUTING.md`](CONTRIBUTING.md)), el canal para reportar vulnerabilidades en [`SECURITY.md`](SECURITY.md) y el código de conducta en [`CODE_OF_CONDUCT.md`](.github/community/CODE_OF_CONDUCT.es.md) (original en inglés: [`CODE_OF_CONDUCT.md`](CODE_OF_CONDUCT.md)).

## Autor

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/brand/lab-lockup-dark.png">
  <img alt="Codex Hash Research Laboratory" src="assets/brand/lab-lockup-light.png">
</picture>

Carlos Ulisses Flores. ORCID [0000-0002-6034-7765](https://orcid.org/0000-0002-6034-7765) · [ulissesflores.com](https://ulissesflores.com) · [Lattes](http://lattes.cnpq.br/6905246706890561)

[Página del proyecto](https://ulissesflores.com/es/repositorios/brazil-governments-factcheck)

## Cita

Cite el concept DOI 10.5281/zenodo.23604103 (resuelve siempre a la versión más reciente); una ejecución concreta se cita por su DOI de versión, mostrado en el registro de Zenodo de cada release. Versiones: 1.1.0 (capa de evidencia causal, enmiendas 14 y 15) DOI de versión https://doi.org/10.5281/zenodo.23935141 (versión candidata: 10.5281/zenodo.23874109); 1.0.1 (fe de erratas de la deuda externa, ronda 11, enmiendas 12 y 13) DOI de versión 10.5281/zenodo.23748065; 1.0.0 DOI de versión 10.5281/zenodo.23604137. Metadatos: `CITATION.cff`, `codemeta.json`.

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

## Licencia

Código: Apache-2.0. Documentación, datos derivados y figuras: CC BY 4.0 (`LICENSES/`, `NOTICE`). Los archivos brutos de terceros se redistribuyen donde su licencia lo permite; los documentos grandes (PDF, ZIP, hojas de cálculo, noticias) no, y quedan registrados por hash y URL. La marca del Codex Hash Research Laboratory (`assets/brand/lab-lockup-*.png`) queda fuera de las dos licencias; el arte del README dibujado por código sigue la licencia de la documentación.

## Referencias ancla

Haber y Stornetta (1991) DOI 10.1007/bf00196791 · Peng (2011) DOI 10.1126/science.1213847 · Wilkinson et al. (2016) DOI 10.1038/sdata.2016.18 · Cysne y Coimbra-Lisboa (2004) DOI 10.1590/0101-35172004-1602. Lista completa en `docs/es/METHODOLOGY.md`.
