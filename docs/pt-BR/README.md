<div align="center">

# Raio-X do Brasil por Governo

**57 números de um infográfico viral sobre oito governos brasileiros, conferidos um a um contra dados públicos sob uma regra fixada em código; depois, o raio-X do que ele deixou de fora: 103 séries com cadeia de hash desde 1964, um índice pré-registrado de condições de vida e a literatura revisada por pares sobre cada episódio. Sem nota de mérito.**

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.23604103.svg)](https://doi.org/10.5281/zenodo.23604103)
![license: Apache-2.0 + CC BY 4.0](https://img.shields.io/badge/license-Apache--2.0%20%2B%20CC%20BY%204.0-blue)
![python](https://img.shields.io/badge/python-3.11%20%7C%203.12-informational)
![tests](https://img.shields.io/badge/tests-137_passing-success)
![reproducible](https://img.shields.io/badge/reproducible-SHA--256_chain-success)

[English](../../README.md) · [Português](../pt-BR/README.md) · [Español](../es/README.md) · [Italiano](../it/README.md) · [עברית](../he/README.md)

</div>

> [!IMPORTANT]
> **Achado.** O infográfico imprime 57 números. Sob uma única regra de veredito fixada em código, 2 se reproduzem exatamente a partir de dados públicos, 19 se aproximam, 29 não se reproduzem e 7 não têm série oficial para conferir. Ele também deixa de fora 34,3% dos meses entre 1964 e 2026 (257,6 de 750,1): cinco governos.
> Este repositório não ranqueia governos e não diz a quem as omissões favorecem. A intenção não pode ser medida a partir de dados.

> [!NOTE]
> O hebraico é uma tradução automática, sem revisão humana da renderização da direita para a esquerda.

## O que isto contribui

1. **Uma regra de veredito fixada em código** (`code/govfc/verdict.py`), aplicada a cada número do infográfico, com a especificação primária declarada por indicador e toda alternativa testada informada como sensibilidade.
2. **Dados com cadeia de hash (hash chain) desde o momento do download.** Cada arquivo é registrado em um `manifest.jsonl` somente de acréscimo (append-only), em que cada linha traz o hash da anterior; o repositório inteiro é então selado com um único `chain_hash` SHA-256.
3. **Um catálogo de quebras de método e de regra** (229 entradas), com o motivo que cada fonte apresenta, o efeito medido onde dois métodos se sobrepõem e quais células do infográfico atravessam cada quebra; mais uma camada curada de 26.490 observações em 279 indicadores, com a edição da fonte (vintage) em cada linha.

## Em resumo

| Item | Valor |
|---|---|
| Números impressos no infográfico | 57 |
| Reproduzem / aproximam / não reproduzem / não verificados | 2 / 19 / 29 / 7 |
| Meses de 1964-2026 que o infográfico omite | 257,6 de 750,1 (34,3%) |
| Observações curadas / indicadores / quebras de método | 26.490 / 279 / 229 |
| Itens do índice / indicadores do terminal / estudos Q1 na camada de literatura | 39 / 103 / 43 |
| Emendas datadas ao pré-registro | 15 |
| Episódios de política: sem estudo Q1 / com estudo que não mede a política / com algum que mede | 10 / 10 / 7 |
| Dependências em tempo de execução | nenhuma (biblioteca padrão do Python, 3.11+) |

## Início rápido

```bash
git clone <repository-url> && cd <repository>
python3 run_all.py
```

A saída esperada termina com:

```text
run_all: OK [Track 1 (sealed series, no network)]
```

A Trilha 1 não precisa de rede: reconstrói a camada curada e os resultados a partir das séries seladas, executa os testes e verifica o selo e cada cadeia de aquisição. A Trilha 2 (`python3 run_all.py --full`) começa baixando de novo os arquivos grandes de terceiros, mantidos apenas como hash mais URL, e reexecuta os scripts de derivação. Ver `REPRODUCIBILITY.md`.

## Resultados

O infográfico refeito (cada número é lido de `output/results.json` e fixado por um teste):

![Placar](../../output/figures/placar.pt-BR.svg)

Cada célula mostra o número impresso acima e o número reproduzido abaixo, com uma marca de veredito que nunca depende apenas da cor.

## Além do infográfico: as camadas acrescentadas

Tudo abaixo foi pré-registrado e selado na cadeia de hash antes de ser calculado (15 emendas datadas, nunca reescritas, em `data/raw/preregistro/`); as regras estão em `docs/pt-BR/METHODOLOGY.md`, seções 11 a 16.

1. **Um índice composto de condições de vida** (39 itens em 13 áreas, `output/indice.json`): cada item entra só com direção de leitura estabelecida em artigo de quartil 1, pontuado contra balizas congeladas 1995-2024, com pesos iguais declarados, cenários publicados e 10.000 sorteios de pesos. Descreve as condições durante cada mandato; não ranqueia mérito.
2. **Um terminal de 103 indicadores em 19 domínios** (`output/terminal.json`, página `output/raio-x.html`), uma base homogênea por célula, duas bases desenhadas como duas linhas e nunca emendadas, e uma leitura por mandato em três camadas separadas: o índice, Brasil menos América Latina na mesma fonte e a grade "início -> fim".
3. **Uma camada de literatura** (27 episódios, 5 rodadas publicadas, 43 estudos, `output/literatura.json`): o que estudos revisados por pares de quartil 1 com desenho de identificação nomeado mediram sobre cada episódio, achados por um protocolo de busca selado antes de buscar, toda obra devolvida listada com o motivo da exclusão, sem nota e sem veredito.
4. **Dívida externa e o custo da dívida pública** (`data/raw/externo-fase3/`): os dois conceitos de dívida externa bruta do Banco Central mostrados separados, a sua razão de dívida líquida descontinuada mostrada como publicada e nunca prolongada, e os juros nominais e o resultado nominal do setor público; nenhum valor líquido de 2026 é calculado porque o indicador oficial deixou de existir.
5. **Uma camada de evidência causal** (`output/pesquisa-causal.json`, emendas 14 e 15): para cada um dos 27 episódios de política, o que a literatura mediu de forma causal, com que força de identificação (quatro níveis), se o estudo mede a política do episódio e em que direção. Três camadas, nunca somadas: periódicos Q1 revisados por pares (43 estudos), documentos de trabalho (24) e busca exploratória pós-hoc (11). Um mapa de quem tinha o poder de decidir, pela norma (124 linhas de ato ou norma, cada uma com fonte primária), e o peso de cartões e viagens na despesa primária por mandato. Na camada de periódicos, 10 episódios não têm estudo, 10 têm estudo que não mede a política e 7 têm ao menos um que mede (4 sem ressalva). Dois leitores (Grok e Gemini) codificaram cada estudo e a concordância sai com o kappa de Cohen. Não mede competência e não ranqueia governo.

## O que se afirma e o que não se afirma

| Afirmado | Não afirmado | Congelado (não pode ser refeito) |
|---|---|---|
| Cada número impresso foi comparado com dados públicos sob uma regra fixada em código | Que algum governo seja melhor ou pior | A imagem original e a captura da publicação no X |
| Fontes, edições e quebras de método são registradas e têm hash | Que o infográfico tenha sido feito para favorecer alguém | Páginas de terceiros que mudaram depois da coleta (registradas por hash) |
| As alternativas testadas são listadas ao lado da especificação primária | Que os vereditos sejam um teste pré-registrado: as especificações foram fixadas depois de uma passada exploratória | URLs ativas que hoje servem uma versão mais nova |

## Integridade

```bash
python3 make_provenance.py --verify
```

recalcula o `chain_hash` e cada cadeia de aquisição. A cadeia de hash é definida em `docs/pt-BR/METHODOLOGY.md`; a ideia de encadear registros por hashes, de modo que a história não possa ser reescrita sem detecção, é de Haber e Stornetta (1991).

## Estrutura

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

## Citação

Cite o concept DOI 10.5281/zenodo.23604103 (resolve sempre para a versão mais recente); uma execução específica é citada pelo DOI de versão, mostrado no registro do Zenodo de cada release. Versões: 1.1.0 (camada de evidência causal, emendas 14 e 15) DOI de versão 10.5281/zenodo.23874109; 1.0.1 (errata da dívida externa líquida, rodada 11, emendas 12 e 13) DOI de versão 10.5281/zenodo.23748065; 1.0.0 DOI de versão 10.5281/zenodo.23604137. Metadados: `CITATION.cff`, `codemeta.json`.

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

## Licença

Código: Apache-2.0. Documentação, dados derivados e figuras: CC BY 4.0 (`LICENSES/`, `NOTICE`). Documentos de terceiros não são redistribuídos; cada um é registrado por hash e URL.

## Referências-âncora

Haber e Stornetta (1991) DOI 10.1007/bf00196791 · Peng (2011) DOI 10.1126/science.1213847 · Wilkinson et al. (2016) DOI 10.1038/sdata.2016.18 · Cysne e Coimbra-Lisboa (2004) DOI 10.1590/0101-35172004-1602. Lista completa em `docs/pt-BR/METHODOLOGY.md`.
