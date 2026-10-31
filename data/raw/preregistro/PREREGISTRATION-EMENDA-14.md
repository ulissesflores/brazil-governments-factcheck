# EMENDA-14: força da evidência causal por estudo, mede-ou-não-mede o episódio, direção do efeito e mapa de alavancas

Data: 2026-10-29. Selada na cadeia `preregistro/manifest.jsonl` ANTES de qualquer resumo ser aberto para codificação. Modifica a camada de literatura (EMENDAS 07 a 12) acrescentando uma codificação; não muda o filtro de entrada, o índice, as balizas, os pesos nem os sorteios.

## A. O fato e a ordem dos acontecimentos (declarados)

1. O filtro da camada de literatura (EMENDA-07 §B3) exige Q1 do SJR 2024, DOI, Brasil no título ou no resumo e UMA PALAVRA de desenho no resumo. Não exige que o estudo meça a política do episódio. O artigo publicado já diz que "quem só menciona o desenho passa".
2. Em 2026-10-28 a redação leu os TÍTULOS e a coluna `desenho` (palavra-chave) dos 43 incluídos da rodada 11 e viu estudos que não tratam da política do episódio (por exemplo, perfis de coorte de nascimento e odontologia no episódio do salário mínimo). Os RESUMOS não foram lidos, com uma exceção declarada: ao listar as colunas do CSV, a redação viu de passagem o começo da frase de resultado do primeiro registro (Bolsa Família e tuberculose, 2018). Esta emenda é, portanto, pós-hoc no `mede_o_episodio`: a leitura de títulos já informou que o campo é necessário. A escala de força e a direção foram escritas sem ler resumo nenhum.
3. O Ulisses pediu "ver o que pode ou não um governante fazer que melhora ou piora" (2026-10-28). Daí o campo `direcao` e o mapa de alavancas.

## B. Entrada

- `literatura-fase3/series/emenda11/literatura_incluidos.csv` (43 estudos; sha256 `dbe7531c900bc37f8378e241eb9ea87250ba422cc80d85ebabb2154b470a7918`) e `episodios.csv` (27 episódios; sha256 `44cdc0572ade48d0c04c801600adfab200434131c79d203f24d313d9a8609123`).
- Unidade: o ESTUDO (nível e direção, uma vez cada) e o PAR estudo-episódio (`mede_o_episodio`, uma vez por episódio onde o estudo entrou; 47 pares).
- Texto lido por cada leitor: título, periódico, ano e o resumo reconstruído pelo mesmo código do `coletar.py` (`resumo_openalex`, ou `resumo_crossref` quando o OpenAlex não cede). Nada além disso.

## C. Escala de força de identificação (nível)

| Nível | Nome | Critério |
|---|---|---|
| 1 | Identificação por desenho | O resumo descreve uma fonte de variação que não depende de quem escolheu a política E a usa: experimento sorteado, regressão descontínua, diferença em diferenças ou estudo de evento com contraste explícito, variável instrumental, experimento natural, controle sintético |
| 2 | Observacional com ajuste | Compara tratados e não tratados controlando por observáveis: pareamento, escore de propensão, efeitos fixos, painel sem choque exógeno, VAR ou série temporal sem identificação externa |
| 3 | Modelo estrutural ou simulação | O efeito vem de premissas do modelo: calibrado, DSGE, equilíbrio geral, microssimulação |
| 4 | Descritivo ou rótulo | Associa, descreve, é perfil de coorte ou comentário, ou usa "causal"/"counterfactual"/"randomized"/"calibrated" sem estratégia de identificação sobre uma política |
| I | Indeterminado | O resumo não permite decidir entre dois níveis (resumo ausente, truncado ou genérico) |

Regra: vale o que o RESUMO descreve, nunca a palavra isolada. Uma palavra de desenho em contexto de método de medição (por exemplo, "examinadores calibrados") é nível 4.

## D. Campos por estudo e por par

1. `nivel`: 1, 2, 3, 4 ou I.
2. `mede_o_episodio` (por par): `sim` (o desfecho e a política são os do episódio), `parcial` (mede algo ligado, como um efeito colateral ou um subconjunto), `nao`.
3. `direcao`: `melhora`, `piora`, `nulo`, `misto` ou `nao_aplicavel` (quando `mede_o_episodio` é `nao` ou o resumo não dá resultado), mais `desfecho_medido` em palavras do estudo.
4. `frase_literal`: trecho do resumo que sustenta `nivel` e `direcao`. Gate por código: a frase tem de ser SUBSTRING do resumo fornecido; sem isso a linha é inválida e o leitor é chamado de novo uma vez.
5. `melhora` e `piora` são sempre relativos ao desfecho que o estudo mediu, em palavras do estudo. A redação não decide o que é bom.

## E. Leitores e concordância

1. Dois leitores independentes, cada um pela assinatura do próprio fornecedor: Grok (`grok -p`) e Gemini (`agy --model gemini-4-argon-high -p`). O texto de cada chamada é o do arquivo `PROMPT-CODIFICADOR-EMENDA-14.md` (selado com esta emenda) mais UM estudo. Nenhum vê a saída do outro. Um estudo por chamada.
2. Concordância reportada: percentual simples e kappa de Cohen (ponderado linear para `nivel`; simples para `mede_o_episodio` e `direcao`), com o número de linhas.
3. Desempate, escrito antes: `nivel` -> vale o MENOR em força (o de número maior, 4 sobre 3 sobre 2 sobre 1; I só se ambos disserem I); `mede_o_episodio` -> vale o mais conservador (`nao` sobre `parcial` sobre `sim`); `direcao` -> se divergem, fica `discordante` e é reportada como tal, sem resolver. Os desacordos entram na lista do paper.
4. Nenhuma linha é editada à mão. Correção só por nova chamada do leitor, registrada.

## F. Mapa de alavancas (descrição de fato, sem opinião)

Para cada episódio, a tabela diz QUEM tinha o poder de decidir (Executivo federal, Congresso, Banco Central, Judiciário, estados e municípios, ou ninguém: choque do mundo) e a BASE LEGAL citada (artigo da Constituição, lei, resolução), com link para o texto primário em planalto.gov.br ou no órgão. Gate por código: o link responde 200 e a citação é substring do texto baixado. Célula sem fonte primária fica `sem base verificada`. O mapa descreve quem decidia; não atribui crédito nem culpa.

## G. O que NÃO será afirmado

Nada sobre competência, mérito ou ranking de governo ou de governante. Nenhuma contagem de estudos por mandato. Nenhuma soma de níveis entre episódios. Nenhuma frase do tipo "o governo X melhorou Y": só "o estudo Z mediu que a política P teve efeito E sobre D, com o desenho N".

## H. O que a página e o artigo dizem

Tabela por episódio com número de estudos por nível e quantos medem o episódio; o `nao` aparece escrito. Correção de legenda na figura de estudos do artigo já publicado: entrar no filtro não é medir a política. A tabela de desacordos entre os leitores é publicada inteira.
