# EMENDA-15, ANEXO B: protocolo da segunda camada de fontes (não revisada por pares), fixado antes de consultar

Data: 2026-10-29. Selado na cadeia `preregistro/manifest.jsonl` ANTES de qualquer consulta da segunda camada. Cumpre EMENDA-15 §D. Não muda a camada Q1, o filtro selado, o índice nem os pesos.

## A. Fonte e filtros (todos por código, via OpenAlex, com bruto hasheado)
1. Instituições (identificadores OpenAlex, obtidos em 2026-10-29): Banco Central do Brasil `I1342477950`; Bank for International Settlements `I52989892`; International Monetary Fund `I1310145890`; Ipea `I3131024195`. A obra entra se QUALQUER autoria tiver afiliação a uma delas.
2. Tipo da obra: `preprint` ou `report` (é como o OpenAlex classifica documentos de trabalho em repositórios como SSRN). Artigo de periódico fica fora desta camada (é da camada Q1).
3. Brasil no título ou no resumo; resumo disponível no OpenAlex. Nenhuma palavra de desenho é exigida.
4. Consultas: as MESMAS consultas em inglês e português dos 27 episódios (`series/emenda11/episodios.csv`, colunas `consulta_en` e `consulta_pt`) mais as quatro do episódio 28 (EMENDA-15 §C.4). Busca por relevância do OpenAlex, até 200 resultados por consulta, filtros acima aplicados na própria consulta.
5. Teto: dos aprovados em cada episódio, entram na codificação os 5 de maior `relevance_score` do OpenAlex (empate: o de maior número de citações; novo empate: ordem alfabética do id). O teto existe por custo de codificação e é declarado; o total dos que passaram os filtros é reportado por episódio.
6. Uma obra pode valer em mais de um episódio (como na camada Q1).

## B. Codificação
Mesmos campos, mesma escala, mesmo prompt (`PROMPT-CODIFICADOR-EMENDA-14.md`, sha256 `385f09aa2ed78312e11f99a4694390fff250e280662772633fa9bd9408f3221a`), mesmos dois leitores e mesmo desempate da EMENDA-14. Cada linha leva `camada = nao_revisada_por_pares`.

## C. Rótulo e separação
Esta camada NUNCA é somada ao número da camada Q1 nem aparece no mesmo gráfico sem rótulo. Zero na camada não é zero na literatura.

## D. O que NÃO será afirmado
Nada sobre competência ou mérito; nenhuma afirmação de que uma política "funcionou" por conta de um documento de trabalho; nenhum ranking.
