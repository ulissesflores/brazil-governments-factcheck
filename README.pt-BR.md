<div align="center">

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/brand/banner-pt-BR-dark.svg">
  <img alt="Raio-X do Brasil por Governo: cerca de metade dos números de um infográfico viral não se reproduz com a série pública primária fixada em código, e cerca de um terço dos meses desde 1964 fica de fora." src="assets/brand/banner-pt-BR-light.svg">
</picture>

**57 números de um infográfico viral sobre governos brasileiros, conferidos contra dados públicos sob uma regra fixada em código, e um registro do que o infográfico deixou de fora. Sem nota de mérito.**

[English](README.md) · **Português (Brasil)** · [Español](README.es.md) · [Italiano](README.it.md) · [עברית](README.he.md)

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.23604103.svg)](https://doi.org/10.5281/zenodo.23604103)
![license: Apache-2.0 + CC BY 4.0](https://img.shields.io/badge/license-Apache--2.0%20%2B%20CC%20BY%204.0-blue)
![python](https://img.shields.io/badge/python-3.11%20%7C%203.12-informational)
![tests](https://img.shields.io/badge/tests-137_test_functions-success)
![reproducible](https://img.shields.io/badge/reproducible-SHA--256_chain-success)
[![OpenSSF Best Practices](https://www.bestpractices.dev/projects/18568/badge)](https://www.bestpractices.dev/projects/18568)

</div>

> [!IMPORTANT]
> **Achado.** Dos 57 números do infográfico, 29 não se reproduzem com a série pública primária e a janela fixadas em código para cada um (doze deles ficam dentro da tolerância com outra série, janela ou forma de cálculo que o repositório também testou). 2 se reproduzem na precisão impressa; os demais se aproximam ou não puderam ser conferidos. As especificações foram fixadas depois de uma passagem exploratória: isto é uma descrição, não um teste pré-registrado. O infográfico também deixa de fora cinco governos, cerca de um terço dos meses entre 1964 e 2026.
> Este repositório não atribui nota de mérito a nenhum governo. A intenção não pode ser medida a partir de dados.

> [!NOTE]
> O hebraico é uma tradução automática, sem revisão humana da renderização da direita para a esquerda.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/brand/cards-pt-BR-dark.svg">
  <img alt="Quatro cartões de achados: os números impressos que não se reproduzem, os que se reproduzem na precisão impressa, a parcela dos meses dos mandatos que o infográfico deixa de fora e os episódios de política sem estudo do quartil superior." src="assets/brand/cards-pt-BR-light.svg">
</picture>

**Artigo e registro.** O método completo está em [`docs/pt-BR/METHODOLOGY.md`](docs/pt-BR/METHODOLOGY.md), também em inglês, espanhol, italiano e hebraico (`docs/<lang>/METHODOLOGY.md`); o registro citável é o [depósito no Zenodo](https://doi.org/10.5281/zenodo.23604103). Não há PDF de artigo separado neste repositório.

## O que isto contribui

1. **Uma regra de veredito fixada em código** (`code/govfc/verdict.py`), aplicada a cada número do infográfico, com a especificação primária declarada por indicador e toda alternativa testada informada como sensibilidade.
2. **Dados com cadeia de hash (hash chain).** Cada arquivo é registrado em um `manifest.jsonl` somente de acréscimo (append-only), em que cada linha traz o hash da anterior (muitas entradas foram registradas depois do download, com a data do arquivo); o código, os testes, os dados, a documentação e os resultados listados em `output/provenance.json` são então selados com um único `chain_hash` SHA-256.
3. **Um catálogo de quebras de método e de regra** (229 entradas), com o motivo que cada fonte apresenta (ou um aviso explícito onde ela não dá nenhum), o efeito medido onde dois métodos se sobrepõem e quais células do infográfico atravessam cada quebra; mais uma camada curada de 279 indicadores cujas séries nacionais somam 26.490 observações em `data/curated/observations.csv` (as linhas de educação por estado ficam em um segundo arquivo), com a edição da fonte (vintage) em cada linha.

## Em resumo

| Item | Valor |
|---|---|
| Números impressos no infográfico | 57 |
| Reproduzem / aproximam / não reproduzem / não verificados | 2 / 19 / 29 / 7 |
| Meses de 1964-2026 que o infográfico omite | 257,6 de 750,1 (34,3%) |
| Observações em `observations.csv` / indicadores / quebras de método | 26.490 / 279 / 229 |
| Itens do índice / indicadores do terminal / estudos Q1 na camada de literatura | 39 / 103 / 43 |
| Emendas datadas ao pré-registro | 15 |
| Episódios de política: sem estudo Q1 / só com estudos que não medem a política / com algum que mede | 10 / 10 / 7 |
| Dependências em tempo de execução | nenhuma (biblioteca padrão do Python, 3.11+); o passo de testes precisa de pytest e Pillow |

Os meses são dias divididos pelo mês médio; a curta Junta Militar conta dentro da coluna dos dois presidentes ao redor dela.

## Início rápido

O passo de testes do `run_all.py` precisa de pytest e Pillow: rode antes `pip install -r requirements.txt`, em um ambiente virtual. Sem eles a execução termina com `run_all: FAILED` no passo de testes. Substitua `<repository-url>` por `https://github.com/ulissesflores/brazil-governments-factcheck` e `<repository>` por `brazil-governments-factcheck`.

```bash
git clone <repository-url> && cd <repository>
python3 run_all.py
```

A saída esperada termina com:

```text
run_all: OK [Track 1 (sealed series, no network)]
```

A Trilha 1 não precisa de rede: reconstrói a camada curada e os resultados a partir das séries seladas, executa os testes e verifica o selo e as cadeias de aquisição. A Trilha 2 (`python3 run_all.py --full`) começa baixando de novo os arquivos grandes de terceiros das coleções de primeiro nível, mantidos apenas como hash mais URL, e reexecuta os scripts de derivação das coleções de economia e social (as coleções aninhadas são conferidas só por hash). Nove manifests registram caminhos da máquina que fez os downloads: para esses arquivos, a verificação cobre a cadeia de registros, não os arquivos, e a trilha completa não os restaura no clone. Ver `REPRODUCIBILITY.md`.

<p align="center">
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/demo/verify-dark.gif">
  <img alt="Gravação do terminal: a verificação de proveniência recalcula o selo do repositório e as cadeias de aquisição; em seguida passam os testes do README." src="assets/demo/verify-light.gif">
</picture>
</p>

## Resultados

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/brand/chart-pt-BR-dark.svg">
  <img alt="Gráfico de barras dos números impressos por veredito: a barra maior são os que não se reproduzem, a menor os que se reproduzem na precisão impressa." src="assets/brand/chart-pt-BR-light.svg">
</picture>

Dos demais números, 19 se aproximam e 7 não têm série nem observação para a janela ou o ano impresso. Os cinco governos deixados de fora somam 34,3% dos meses (257,6 de 750,1). O raio-X descrito abaixo tem 103 indicadores.

O infográfico refeito (cada número é lido de `output/results.json`; `tests/test_figures.py` confere os rótulos da figura redesenhada pelo código):

![Placar dos vereditos: os números impressos e os reproduzidos, célula por célula](output/figures/placar.pt-BR.svg)

Cada célula mostra o número impresso acima e o número reproduzido abaixo, com uma marca de veredito que nunca depende apenas da cor; um traço indica onde não foi possível reproduzir.

## Além do infográfico: as camadas acrescentadas

As regras das camadas abaixo estão nos arquivos de pré-registro de `data/raw/preregistro/`: o índice no pré-registro da fase dois, as camadas e mudanças posteriores em 15 emendas datadas, nunca reescritas. A camada de dívida externa não tem emenda. Os próprios arquivos registram os pontos em que uma escolha veio depois de olhar os dados. As regras das quatro primeiras camadas estão também em `docs/pt-BR/METHODOLOGY.md`, seções 11 a 16; as da camada de evidência causal estão nas suas emendas.

1. **Um índice composto de condições de vida** (39 itens em 13 áreas, `output/indice.json`): cada item entra com direção de leitura estabelecida em artigo de quartil 1, exceto quatro premissas econômicas declaradas pelo autor (mais indústria, menos consumo do governo, mais abertura comercial, menos propriedade estatal), pontuado contra balizas congeladas 1995-2024, com pesos iguais declarados, cenários publicados e 10.000 sorteios de pesos. Descreve as condições durante cada mandato que cobre, e tendências de longo prazo, como a expectativa de vida, empurram para cima os mandatos mais recentes; não ranqueia mérito.
2. **Um terminal de 103 indicadores em 19 domínios** (`output/terminal.json`, página `output/raio-x.html`), uma base homogênea por célula, duas bases desenhadas como duas linhas e nunca emendadas (as linhas derivadas de renda usam a pesquisa comparável mais recente de cada ano), e uma leitura por mandato em três camadas separadas: o índice, Brasil menos América Latina na mesma fonte e a grade "início -> fim".
3. **Uma camada de literatura** (27 episódios, 5 rodadas publicadas, 43 estudos, `output/literatura.json`): estudos de quartil 1 ligados aos episódios, cujo próprio resumo nomeia um desenho de identificação (dez dos episódios não têm nenhum, e nem todo estudo mede a política do episódio, ver a camada de evidência causal), achados por um protocolo de busca selado antes de buscar, toda obra devolvida listada com o motivo da exclusão, sem nota e sem veredito.
4. **Dívida externa e o custo da dívida pública** (`data/raw/externo-fase3/`): os dois conceitos de dívida externa bruta do Banco Central mostrados separados, a sua razão de dívida líquida descontinuada mostrada como publicada e nunca prolongada, e os juros nominais e o resultado nominal do setor público; nenhum valor de 2026 da razão de dívida líquida descontinuada é extrapolado (os níveis de dívida líquida que o Banco Central ainda publica ficam à parte).
5. **Uma camada de evidência causal** (`output/pesquisa-causal.json`, emendas 14 e 15): para cada um dos 27 episódios de política, o que a literatura mediu de forma causal, com que força de identificação (quatro níveis), se o estudo mede a política do episódio e em que direção. Três camadas, nunca somadas: periódicos Q1 revisados por pares (43 estudos), documentos de trabalho (24) e busca exploratória pós-hoc (11). Um mapa de quem tinha o poder de decidir, pela norma (124 linhas de ato ou norma, cada uma com fonte primária ou marcada como sem fonte), e o peso de cartões e viagens na despesa primária por mandato. Na camada de periódicos, 10 episódios não têm estudo elegível encontrado, 10 têm só estudos que não medem a política e 7 têm ao menos um que mede (4 sem ressalva). Dois modelos de IA (Grok e Gemini) codificaram cada estudo; na camada de periódicos, a concordância entre eles além do acaso (kappa de Cohen) é de nove décimos na força de identificação e de metade na questão de saber se o estudo mede a política. Não mede competência e não ranqueia governo.

## O que se afirma e o que não se afirma

| Afirmado | Não afirmado | Congelado (não pode ser refeito) |
|---|---|---|
| Cada número impresso foi comparado com dados públicos sob uma regra fixada em código | Que algum governo seja melhor ou pior | A imagem original e a captura da publicação no X |
| Fontes, edições e quebras de método são registradas e têm hash | Que o infográfico tenha sido feito para favorecer alguém | Páginas de terceiros que mudaram depois da coleta (registradas por hash) |
| As alternativas testadas são listadas ao lado da especificação primária | Que os vereditos sejam um teste pré-registrado: as especificações foram fixadas depois de uma passada exploratória | URLs ativas que hoje servem uma versão mais nova |

Onde o rótulo impresso e a série pública diferem em geografia ou definição (o desemprego é impresso para regiões metropolitanas, e a série usada depois da troca de pesquisa é nacional), a nota do veredito diz qual série foi usada.

## Integridade

```bash
python3 make_provenance.py --verify
```

recalcula o `chain_hash` e as cadeias de aquisição. A cadeia de hash é definida em `docs/pt-BR/METHODOLOGY.md`; a ideia de encadear registros por hashes, de modo que a história não possa ser reescrita sem detecção, é de Haber e Stornetta (1991). As figuras de `output/figures/` trazem impresso o selo da última versão publicada, não o deste ramo: nenhum dado mudou desde então, por isso não foram redesenhadas. Esse selo está registrado em `timestamps/`; para conferi-lo, abra a tag daquela versão e rode o mesmo comando.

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

Também na árvore: `assets/brand/` (a arte do README, desenhada por `make_brand.py` a partir das saídas seladas), `assets/demo/` (as gravações de terminal) e `tests_readme/` (testes da arte do README, da paridade entre idiomas e dos números principais).

## Como contribuir

Um veredito, uma edição de fonte ou uma quebra de método que pareça errada é bem-vinda como issue; os modelos pedem o arquivo e o valor. As regras e o portão de verificação estão em [`CONTRIBUTING.md`](.github/community/CONTRIBUTING.pt-BR.md) (em português; o original em inglês é [`CONTRIBUTING.md`](CONTRIBUTING.md)), o canal para relatar vulnerabilidades em [`SECURITY.md`](SECURITY.md) e o código de conduta em [`CODE_OF_CONDUCT.md`](.github/community/CODE_OF_CONDUCT.pt-BR.md) (original em inglês: [`CODE_OF_CONDUCT.md`](CODE_OF_CONDUCT.md)).

## Autor

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/brand/lab-lockup-dark.png">
  <img alt="Codex Hash Research Laboratory" src="assets/brand/lab-lockup-light.png">
</picture>

Carlos Ulisses Flores. ORCID [0000-0002-6034-7765](https://orcid.org/0000-0002-6034-7765) · [ulissesflores.com](https://ulissesflores.com) · [Lattes](http://lattes.cnpq.br/6905246706890561)

[Página do projeto](https://ulissesflores.com/repositorios/brazil-governments-factcheck)

## Citação

Cite o concept DOI 10.5281/zenodo.23604103 (resolve sempre para a versão mais recente); uma execução específica é citada pelo DOI de versão, mostrado no registro do Zenodo de cada release. Versões: 1.1.0 (camada de evidência causal, emendas 14 e 15) DOI de versão https://doi.org/10.5281/zenodo.23935141 (versão candidata: 10.5281/zenodo.23874109); 1.0.1 (errata da dívida externa, etapa 11, emendas 12 e 13) DOI de versão 10.5281/zenodo.23748065; 1.0.0 DOI de versão 10.5281/zenodo.23604137. Metadados: `CITATION.cff`, `codemeta.json`.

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

Código: Apache-2.0. Documentação, dados derivados e figuras: CC BY 4.0 (`LICENSES/`, `NOTICE`). Arquivos brutos de terceiros são redistribuídos onde a licença deles permite; documentos grandes (PDF, ZIP, planilhas, notícias) não são, e ficam registrados por hash e URL. A marca do Codex Hash Research Laboratory (`assets/brand/lab-lockup-*.png`) fica fora das duas licenças; a arte do README desenhada por código segue a licença da documentação.

## Referências-âncora

Haber e Stornetta (1991) DOI 10.1007/bf00196791 · Peng (2011) DOI 10.1126/science.1213847 · Wilkinson et al. (2016) DOI 10.1038/sdata.2016.18 · Cysne e Coimbra-Lisboa (2004) DOI 10.1590/0101-35172004-1602. Lista completa em `docs/pt-BR/METHODOLOGY.md`.
