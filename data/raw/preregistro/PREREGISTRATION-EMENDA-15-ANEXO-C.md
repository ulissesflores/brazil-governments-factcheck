# EMENDA-15, ANEXO C: busca exploratória PÓS-HOC para Pix, autonomia do Banco Central e custeio

Data: 2026-10-29. Selado na cadeia `preregistro/manifest.jsonl` ANTES de rodar a busca. Não altera o Anexo B nem a camada Q1.

## A. O fato e a ordem dos acontecimentos (declarados)
1. A segunda camada (Anexo B) rodou conforme o protocolo selado e devolveu ZERO documentos para os episódios 18 (Pix), 24 (autonomia do Banco Central) e 28 (custeio).
2. A redação verificou a causa: muitos documentos de trabalho têm `authorships.institutions` vazio no OpenAlex, e o filtro por instituição os exclui. Ao verificar, viu os 5 primeiros títulos de uma consulta "Pix" sem filtro de instituição (por exemplo "The Impact of Pix on Consumer Spending in Brazil", 2026; "Pix raises competition and regulatory issues in Brazil", 2020; "Contribuições Fórum Pix: Pix Automático", 2023).
3. O editor (Ulisses) mandou rodar a busca sem o filtro de instituição ("sim", 2026-10-29). Portanto esta busca é pós-hoc: o filtro foi retirado depois de ver o resultado do Anexo B e depois de ver cinco títulos.

## B. Protocolo (por código, bruto hasheado)
1. Episódios: 18, 24 e 28 apenas.
2. Consultas: as mesmas do Anexo B para esses episódios (`consulta_en`, `consulta_pt` do `episodios.csv` e as quatro do episódio 28).
3. Filtros: `type:preprint|report`; Brasil no título ou no resumo; resumo disponível no OpenAlex. SEM filtro de instituição. Nenhuma palavra de desenho exigida.
4. Seleção: os 5 de maior `relevance_score` por episódio (empate: mais citações; depois id).
5. Codificação: mesmos campos, escala, prompt (sha256 `385f09aa2ed78312e11f99a4694390fff250e280662772633fa9bd9408f3221a`), leitores e desempate da EMENDA-14.

## C. Rótulo e separação
Cada linha leva `camada = exploratoria_pos_hoc`. NUNCA é somada à camada Q1 nem à camada 2 (`nao_revisada_por_pares`), nem aparece no mesmo número ou gráfico sem rótulo. O texto declara que o filtro foi retirado depois de ver o resultado.

## D. O que NÃO será afirmado
Que Pix, autonomia do Banco Central ou a disciplina de despesa "funcionaram" ou "são boas"; nenhum ranking; nada de causa atribuída a governo. Os documentos de trabalho não foram revisados por pares.
