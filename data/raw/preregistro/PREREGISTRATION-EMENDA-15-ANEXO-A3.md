# EMENDA-15, ANEXO A3: valores em reais de hoje (IPCA) e extensão a governos anteriores a 2013, fixados antes de calcular

Data: 2026-10-30. Selado na cadeia `preregistro/manifest.jsonl` ANTES de qualquer valor real ser calculado. Pedido do editor (2026-10-30): "os valores tem que ser ajustados pra data atual". Não altera os Anexos A e A2 nem a razão já calculada.

## A. Ajuste para reais de hoje
1. Deflator: IPCA mensal, BCB SGS 433, baixado em 2026-10-30 (`custeio-fase3/bruto/ipca/ipca-sgs433-ate-2026.json`, hasheado), 1995-01 a 2026-09.
2. Índice acumulado `I(m)` = produto de (1 + variação mensal/100) de 1995-01 até o mês m. Preço-base: o último mês publicado, 2026-09.
3. Valor real do mês m = valor nominal do mês m × `I(2026-09)` / `I(m)`. Isso vale para as parcelas (cartões, viagens) e para a despesa total, mês a mês, antes de somar o ano.
4. A razão (cartões + viagens) / despesa total NÃO muda com o deflator (mesmo deflator no numerador e no denominador no mesmo mês); a razão nominal do Anexo A continua sendo a razão. O ajuste vale para os VALORES ABSOLUTOS em reais de setembro de 2026.
5. Cada governo reporta: total real do período coberto, média real por ano de cobertura e média real por mês. Sem comparar governos como mérito.

## B. Extensão a Lula 1-2 (2003-2010) e FHC (1995-2002)
1. Os arquivos em massa do Portal da Transparência para CPGF começam em 2013-01 (testados 2004-12, 2005-12, 2008-12, 2010-12 e 2012-12: HTTP 403) e os de Viagens, em 2014 com cobertura útil (2011 a 2013 vazios).
2. Portanto NÃO há cálculo desta razão para FHC nem para Lula 1-2 a partir dos arquivos em massa. O texto escreve isso. Qualquer fonte nova para esses anos (por exemplo totais anuais da página de consulta do portal) entra por anexo próprio, rotulada por fonte, e nunca é misturada com a série dos arquivos em massa.
3. O denominador (RTN, aba 1.1) existe desde 1997; ele sozinho, em reais de hoje, será reportado por governo para dar a ordem de grandeza da despesa total.
