# EMENDA-15, ANEXO A2: numerador das viagens e regra de cobertura, fixados antes de somar

Data: 2026-10-30. Selado na cadeia `preregistro/manifest.jsonl` ANTES de qualquer valor de viagens ou de CPGF ser somado. Cumpre o Anexo A §B.3. Não altera o Anexo A.

## A. O que foi lido para fixar isto
Só: os nomes e tamanhos dos arquivos dentro de cada zip de viagens (2011 a 2026) e a LINHA DE CABEÇALHO de cada CSV de 2024. Nenhum valor numérico de viagens ou de CPGF foi lido ou somado.

## B. Cobertura (declarada antes de somar)
1. Os zips de viagens de 2011, 2012 e 2013 trazem arquivos de poucos KB (o `Viagem.csv` de cada um tem menos de 0,1 MB, contra 180 a 570 MB nos anos de 2014 a 2026). Esses três anos têm COBERTURA INSUFICIENTE e ficam fora do numerador das viagens; a razão de cada um deles é reportada só com os cartões, rotulada "só cartões".
2. Viagens entram de 2014 a 2026. CPGF entra de 2013-01 a 2026-08 (164 meses, todos baixados).
3. Ano parcial: 2026 vai até o último mês com dado nos DOIS numeradores e no denominador (RTN até 2026-07).

## C. Numerador das viagens
1. Arquivo: `<ano>_Viagem.csv` (uma linha por proposta de viagem).
2. Valor de uma linha = `Valor diárias` + `Valor passagens` + `Valor outros gastos` − `Valor devolução` (número com vírgula decimal). Todas as linhas como publicadas, sem filtrar por `Situação`; a devolução já abate o que foi devolvido.
3. Mês de uma linha = mês de `Período - Data de início`.
4. Linhas sem valor numérico legível contam em separado e não são imputadas.
5. Os arquivos `Pagamento`, `Passagem` e `Trecho` NÃO entram (evita contar o mesmo gasto duas vezes).

## D. Resultado esperado de forma de relato
Razão (cartões + viagens) / despesa total do Governo Central (RTN, aba 1.1, linha 4), por ano e por governo (regra do Anexo A §B.5), com meses cobertos, e as duas parcelas também em separado. Sem ligar a desfecho.
