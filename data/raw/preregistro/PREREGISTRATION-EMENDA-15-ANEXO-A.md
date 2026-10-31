# EMENDA-15, ANEXO A: a conta do peso da despesa de custeio (episódio 28), fixada antes de calcular

Data: 2026-10-29. Selado na cadeia `preregistro/manifest.jsonl` ANTES de qualquer soma ou razão ser calculada. Cumpre EMENDA-15 §C.3 ("o identificador da série é fixado na coleta e registrado ANTES do cálculo"). Não muda nada da EMENDA-15.

## A. O que já foi adquirido (hasheado em `custeio-fase3/manifest.jsonl`)
- 70 arquivos mensais do CPGF, 2013-01 a 2018-10. O portal passou a responder HTTP 405 a este IP; o restante e as Viagens seguem por baixar (script `baixar.py`, idempotente).
- Resultado do Tesouro Nacional, série histórica mensal (`seriehistoricajul26.xlsx`), 1997-01 a 2026-07.
- Só foram lidos: o cabeçalho de um arquivo CPGF (nomes de colunas) e os rótulos e datas da aba `1.1` do RTN. Nenhum valor de CPGF foi somado.

## B. A conta
1. **Denominador:** aba `1.1` ("Tabela 1.1. Resultado do Tesouro Nacional" na unidade R$ milhões, valores correntes), linha `4. DESPESA TOTAL`, coluna do mês. Governo Central. Valores correntes (nominais).
2. **Numerador, cartões:** soma líquida (estornos entram com o sinal do arquivo) da coluna `VALOR TRANSAÇÃO` dos arquivos CPGF do mês de extrato (`ANO EXTRATO`, `MÊS EXTRATO`). Número com vírgula decimal. Transações sob sigilo entram com o valor quando o arquivo traz valor; a contagem de linhas sem valor numérico é reportada, não imputada.
3. **Numerador, viagens:** será fixado em anexo próprio, depois de ler SÓ o cabeçalho do arquivo de viagens e antes de somar qualquer valor.
4. **Razão:** soma anual do numerador dividida pela soma anual do denominador, ambos nominais, só nos meses em que os dois existem. Meses sem dado de numerador são listados e ficam fora dos dois lados.
5. **Ano -> governo:** o ano-calendário pertence ao governo que o ocupa por MAIS dias, pela tabela `data/curated/mandatos.csv` do repositório (mesma regra do bloco "Mundo"). Ano com cobertura parcial é marcado.
6. **O que sai:** razão por ano e por governo, com o número de meses cobertos. NÃO liga a nenhum desfecho, NÃO compara governos entre si como mérito e NÃO afirma causa. Se a razão for pequena, o texto diz que é pequena.
