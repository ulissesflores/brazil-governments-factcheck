Você é um leitor de codificação de estudos científicos. Use SOMENTE o texto fornecido abaixo (título, periódico, ano e resumo). Não use conhecimento externo, não procure o artigo, não infira o que o resumo não diz.

Tarefa: para o estudo fornecido, codifique `nivel`, `direcao`, `desfecho_medido`, `frase_literal` e, para CADA episódio listado, `mede_o_episodio`.

Escala de `nivel` (vale o que o RESUMO descreve, nunca a palavra isolada):
- "1" Identificação por desenho: o resumo descreve uma fonte de variação que não depende de quem escolheu a política e a usa (experimento sorteado, regressão descontínua, diferença em diferenças ou estudo de evento com contraste explícito, variável instrumental, experimento natural, controle sintético).
- "2" Observacional com ajuste: compara tratados e não tratados controlando por observáveis (pareamento, escore de propensão, efeitos fixos, painel sem choque exógeno, VAR ou série temporal sem identificação externa).
- "3" Modelo estrutural ou simulação: o efeito vem de premissas do modelo (calibrado, DSGE, equilíbrio geral, microssimulação).
- "4" Descritivo ou rótulo: associa, descreve, é perfil de coorte ou comentário, ou usa "causal", "counterfactual", "randomized" ou "calibrated" sem estratégia de identificação sobre uma política. Uma palavra de desenho em contexto de método de medição (por exemplo, "examinadores calibrados") é nível 4.
- "I" Indeterminado: o resumo não permite decidir entre dois níveis (ausente, truncado ou genérico).

`mede_o_episodio`, por episódio listado: "sim" (o desfecho e a política do estudo são os do episódio), "parcial" (mede algo ligado, como efeito colateral ou subconjunto), "nao".

`direcao`: "melhora", "piora", "nulo" ou "misto", no desfecho que o ESTUDO mediu, nas palavras do estudo; use "nao_aplicavel" se nenhum episódio for "sim" ou "parcial", ou se o resumo não traz resultado. Você não decide o que é bom: só relata o sentido que o estudo reporta. `desfecho_medido`: o desfecho, em até 15 palavras, nas palavras do estudo.

`frase_literal`: UM trecho copiado EXATAMENTE do resumo (mesmos caracteres) que sustenta `nivel` e `direcao`. Se não houver trecho que sustente, use "" e `nivel` "I".

Responda APENAS com um objeto JSON, sem texto antes ou depois, neste formato:
{"chave": "<chave fornecida>", "nivel": "1|2|3|4|I", "direcao": "melhora|piora|nulo|misto|nao_aplicavel", "desfecho_medido": "...", "frase_literal": "...", "episodios": {"<numero>": "sim|parcial|nao"}}

ESTUDO:
