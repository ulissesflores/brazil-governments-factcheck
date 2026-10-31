# Mapa de alavancas (EMENDA-14 §F), briefing para o agente

Objetivo: para CADA um dos 28 episódios de `EPISODIOS.txt` (mesma pasta), dizer QUEM tinha o poder de decidir e QUAL norma dá esse poder. É descrição de fato jurídico. Sem opinião, sem avaliar se a política foi boa, sem atribuir crédito ou culpa.

Vocabulário de `decisor` (use só estes, separados por `;` quando houver mais de um): `Executivo federal`, `Congresso`, `Banco Central`, `Judiciario`, `Estados e municipios`, `Mundo (choque externo)`.

Saída 1: `alavancas.csv` nesta pasta, UMA LINHA por par (episódio, norma) com as colunas, nesta ordem:
`episodio,decisor,ato_ou_norma,base_legal_artigo,link,citacao_literal,arquivo_fonte`
- `ato_ou_norma`: nome completo (ex.: "Lei Complementar nº 179, de 24 de fevereiro de 2021").
- `base_legal_artigo`: o artigo/inciso que dá o poder (ex.: "art. 1º").
- `link`: URL do texto PRIMÁRIO (planalto.gov.br, bcb.gov.br normativos, camara.leg.br, senado.leg.br, in.gov.br). Nada de blog, jornal, Wikipedia ou resumo de terceiro.
- `citacao_literal`: trecho copiado EXATAMENTE do texto baixado (até 300 caracteres) que sustenta o poder. Copie e cole do arquivo; não reescreva nem traduza.
- `arquivo_fonte`: caminho do texto baixado em `fontes/NN-<n>.txt` (UTF-8, sem HTML) onde a citação aparece.
Para episódio cujo determinante é um choque do mundo (boom de commodities; pandemia como choque), crie uma linha com `decisor` = `Mundo (choque externo)`, `ato_ou_norma` = `sem decisor nacional`, demais colunas vazias, e crie OUTRAS linhas para as decisões nacionais de resposta que existiram (com norma).
Se não achar fonte primária, escreva `sem base verificada` em `ato_ou_norma` e deixe link, citação e arquivo vazios. Não invente número de lei, artigo nem data.

Gate que roda depois, por código: o link responde 200, o arquivo existe e a citação é SUBSTRING dele. Linha que falhar é invalidada; seja literal.

Regras: PT-BR. Não escreva em nenhum outro lugar além de `alavancas.csv` e `fontes/` desta pasta. Não use `/tmp`. Devolva, no fim, um resumo de 5 linhas: quantas linhas, quantos "sem base verificada", e quaisquer episódios em que o decisor é disputado.
