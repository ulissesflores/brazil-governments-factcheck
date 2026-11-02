<div align="center">

# Radiografía de Brasil por Gobierno

**57 números de un infográfico viral sobre ocho gobiernos brasileños, comprobados uno a uno contra datos públicos bajo una regla fijada en código; después, la radiografía de lo que dejó fuera: 103 series con cadena de hash desde 1964, un índice prerregistrado de condiciones de vida y la literatura revisada por pares sobre cada episodio. Sin nota de mérito.**

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.23604103.svg)](https://doi.org/10.5281/zenodo.23604103)
![license: Apache-2.0 + CC BY 4.0](https://img.shields.io/badge/license-Apache--2.0%20%2B%20CC%20BY%204.0-blue)
![python](https://img.shields.io/badge/python-3.11%20%7C%203.12-informational)
![tests](https://img.shields.io/badge/tests-137_passing-success)
![reproducible](https://img.shields.io/badge/reproducible-SHA--256_chain-success)

[English](../../README.md) · [Português](../pt-BR/README.md) · [Español](../es/README.md) · [Italiano](../it/README.md) · [עברית](../he/README.md)

</div>

> [!IMPORTANT]
> **Hallazgo.** El infográfico imprime 57 números. Bajo una única regla de veredicto fijada en código, 2 se reproducen exactamente a partir de datos públicos, 19 se aproximan, 29 no se reproducen y 7 no tienen una serie oficial con la que comprobarlos. Además deja fuera el 34,3% de los meses entre 1964 y 2026 (257,6 de 750,1): cinco gobiernos.
> Este repositorio no clasifica gobiernos y no dice a quién favorecen las omisiones. La intención no puede medirse a partir de datos.

> [!NOTE]
> El hebreo es una traducción automática, sin revisión humana de la presentación de derecha a izquierda.

## Qué aporta

1. **Una regla de veredicto fijada en código** (`code/govfc/verdict.py`), aplicada a cada número del infográfico, con la especificación primaria declarada por indicador y cada alternativa probada informada como sensibilidad.
2. **Datos con una cadena de hash (hash chain) desde el momento de la descarga.** Cada archivo se registra en un `manifest.jsonl` de solo adición (append-only), en el que cada línea lleva el hash de la anterior; después, todo el repositorio se sella con un único `chain_hash` SHA-256.
3. **Un catálogo de quiebres de método y de regla** (229 entradas), con el motivo que da cada fuente, el efecto medido donde dos métodos se solapan y qué celdas del infográfico cruzan cada quiebre; más una capa curada de 26.490 observaciones en 279 indicadores, con la edición de la fuente (vintage) en cada fila.

## De un vistazo

| Elemento | Valor |
|---|---|
| Números impresos en el infográfico | 57 |
| Se reproducen / se aproximan / no se reproducen / no verificados | 2 / 19 / 29 / 7 |
| Meses de 1964-2026 que el infográfico omite | 257,6 de 750,1 (34,3%) |
| Observaciones curadas / indicadores / quiebres de método | 26.490 / 279 / 229 |
| Ítems del índice / indicadores del terminal / estudios Q1 en la capa de literatura | 39 / 103 / 43 |
| Enmiendas fechadas al prerregistro | 15 |
| Episodios de política: sin estudio Q1 / con estudio que no mide la política / con alguno que la mide | 10 / 10 / 7 |
| Dependencias en tiempo de ejecución | ninguna (biblioteca estándar de Python, 3.11+) |

## Inicio rápido

```bash
git clone <repository-url> && cd <repository>
python3 run_all.py
```

La salida esperada termina con:

```text
run_all: OK [Track 1 (sealed series, no network)]
```

La Vía 1 no necesita red: reconstruye la capa curada y los resultados a partir de las series selladas, ejecuta las pruebas y verifica el sello y cada cadena de adquisición. La Vía 2 (`python3 run_all.py --full`) empieza descargando de nuevo los archivos grandes de terceros que se conservan solo como hash más URL, y vuelve a ejecutar los scripts de derivación. Véase `REPRODUCIBILITY.md`.

## Resultados

El infográfico rehecho (cada número se lee de `output/results.json` y queda fijado por una prueba):

![Placar](../../output/figures/placar.es.svg)

Cada celda muestra arriba el número impreso y abajo el número reproducido, con una marca de veredicto que nunca depende solo del color.

## Más allá de la infografía: las capas añadidas

Todo lo que sigue fue prerregistrado y sellado en la cadena de hash antes de calcularse (15 enmiendas fechadas, nunca reescritas, en `data/raw/preregistro/`); las reglas están en `docs/es/METHODOLOGY.md`, secciones 11 a 16.

1. **Un índice compuesto de condiciones de vida** (39 ítems en 13 áreas, `output/indice.json`): cada ítem entra solo con una dirección de lectura establecida en un artículo de cuartil 1, puntuado contra metas congeladas 1995-2024, con pesos iguales declarados, escenarios publicados y 10.000 sorteos de pesos. Describe las condiciones durante cada mandato; no clasifica méritos.
2. **Un terminal de 103 indicadores en 19 dominios** (`output/terminal.json`, página `output/raio-x.html`), una base homogénea por celda, dos bases dibujadas como dos líneas y nunca empalmadas, y una lectura por mandato en tres capas separadas: el índice, Brasil menos América Latina en la misma fuente y la cuadrícula "inicio -> fin".
3. **Una capa de literatura** (27 episodios, 5 rondas publicadas, 43 estudios, `output/literatura.json`): lo que estudios revisados por pares de cuartil 1 con diseño de identificación nombrado midieron sobre cada episodio, hallados por un protocolo de búsqueda sellado antes de buscar, toda obra devuelta listada con su motivo de exclusión, sin nota y sin veredicto.
4. **Deuda externa y el costo de la deuda pública** (`data/raw/externo-fase3/`): los dos conceptos de deuda externa bruta del Banco Central mostrados por separado, su razón de deuda neta discontinuada mostrada tal como se publicó y nunca prolongada, y los intereses nominales y el resultado nominal del sector público; no se calcula ningún valor neto de 2026 porque el indicador oficial dejó de existir.
5. **Una capa de evidencia causal** (`output/pesquisa-causal.json`, enmiendas 14 y 15): para cada uno de los 27 episodios de política, qué midió la literatura de forma causal, con qué fuerza de identificación (cuatro niveles), si el estudio mide la política del episodio y en qué dirección. Tres capas, nunca sumadas: revistas Q1 revisadas por pares (43 estudios), documentos de trabajo (24) y una búsqueda exploratoria posterior (11). Un mapa de quién tenía el poder de decidir, según la norma (124 líneas de acto o norma, cada una con fuente primaria), y el peso de tarjetas y viajes en el gasto primario por mandato. En la capa de revistas, 10 episodios no tienen estudio, 10 tienen un estudio que no mide la política y 7 tienen al menos uno que la mide (4 sin reserva). Dos lectores (Grok y Gemini) codificaron cada estudio y la concordancia se informa con el kappa de Cohen. No mide competencia ni clasifica gobiernos.

## Qué se afirma y qué no

| Afirmado | No afirmado | Congelado (no puede volver a ejecutarse) |
|---|---|---|
| Cada número impreso se comparó con datos públicos bajo una regla fijada en código | Que algún gobierno sea mejor o peor | La imagen original y la captura de la publicación en X |
| Las fuentes, las ediciones y los quiebres de método se registran y llevan hash | Que el infográfico se hiciera para favorecer a alguien | Páginas de terceros que cambiaron después de la recolección (registradas por hash) |
| Las alternativas probadas se listan junto a la especificación primaria | Que los veredictos sean una prueba preinscrita: las especificaciones se fijaron después de una pasada exploratoria | URL activas que ahora sirven una versión más reciente |

## Integridad

```bash
python3 make_provenance.py --verify
```

recalcula el `chain_hash` y cada cadena de adquisición. La cadena de hash se define en `docs/es/METHODOLOGY.md`; la idea de enlazar registros mediante hashes para que la historia no pueda reescribirse sin ser detectada es de Haber y Stornetta (1991).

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

## Autor

Carlos Ulisses Flores. ORCID [0000-0002-6034-7765](https://orcid.org/0000-0002-6034-7765) · [ulissesflores.com](https://ulissesflores.com) · [Lattes](http://lattes.cnpq.br/6905246706890561)

## Cita

Cite el concept DOI 10.5281/zenodo.23604103 (resuelve siempre a la versión más reciente); una ejecución concreta se cita por su DOI de versión, mostrado en el registro de Zenodo de cada release. Versiones: 1.1.0 (capa de evidencia causal, enmiendas 14 y 15) DOI de versión 10.5281/zenodo.23874109; 1.0.1 (fe de erratas de la deuda externa neta, ronda 11, enmiendas 12 y 13) DOI de versión 10.5281/zenodo.23748065; 1.0.0 DOI de versión 10.5281/zenodo.23604137. Metadatos: `CITATION.cff`, `codemeta.json`.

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

Código: Apache-2.0. Documentación, datos derivados y figuras: CC BY 4.0 (`LICENSES/`, `NOTICE`). Los documentos de terceros no se redistribuyen; cada uno se registra por hash y URL.

## Referencias ancla

Haber y Stornetta (1991) DOI 10.1007/bf00196791 · Peng (2011) DOI 10.1126/science.1213847 · Wilkinson et al. (2016) DOI 10.1038/sdata.2016.18 · Cysne y Coimbra-Lisboa (2004) DOI 10.1590/0101-35172004-1602. Lista completa en `docs/es/METHODOLOGY.md`.
