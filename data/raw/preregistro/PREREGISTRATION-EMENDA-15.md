# EMENDA-15: episódio 28 (disciplina da despesa de custeio), hipóteses do editor e segunda camada de fontes

Data: 2026-10-29. Selada na cadeia `preregistro/manifest.jsonl` ANTES de qualquer consulta ou download desta emenda. Acrescenta um episódio e uma camada de fontes; não muda o filtro Q1 selado, o índice, as balizas nem os pesos.

## A. O fato e a ordem dos acontecimentos (declarados)

1. Em 2026-10-28 o editor (Ulisses) disse que a autonomia do Banco Central e o Pix entram na análise ("pix foi revolucionario", "autonomia ... ajuda a controlar emissao desenfreada") e que o aperto ou o esbanjamento da despesa do governo (cartões, viagens e semelhantes) também deve entrar.
2. Pix (episódio 18) e autonomia do Banco Central (episódio 24) já existem no pré-registro. Os estudos Q1 que o filtro achou para eles não os medem (a redação leu os títulos em 2026-10-28; resumos não lidos). O buraco é da busca, não do episódio.
3. As páginas "Cpgf" e "Viagens" do Portal da Transparência responderam HTTP 200 em 2026-10-28. Os arquivos NÃO foram baixados e a cobertura de anos NÃO foi conferida.

## B. Hipóteses do editor (registradas antes de buscar; no modelo da EMENDA-12)

H1. O Pix é uma boa política pública. H2. A autonomia do Banco Central é uma boa política pública (reafirma a EMENDA-12). H3. A disciplina da despesa de custeio do governo (cartões, viagens, diárias) importa para o resultado do país.

O artigo e a página NÃO afirmam nem testam nenhuma das três. Relatam o que foi medido por estudo ou documento, na camada correspondente, ou dizem que não acharam.

## C. Episódio 28: disciplina da despesa de custeio (cartões, viagens, diárias)

1. Nome: "Disciplina da despesa de custeio do governo federal (cartões, viagens e diárias, 2008-)". Mandatos: todos de 2008 em diante, conforme a cobertura dos dados.
2. Dados: Portal da Transparência, conjuntos "Cartão de Pagamento do Governo Federal (CPGF)" e "Viagens a serviço". Download com hash na cadeia, um arquivo por mês ou por ano conforme a fonte. A cobertura de anos é registrada na coleta, não prometida aqui.
3. Primeira medida, sem ligar a nenhum resultado: o PESO anual do total (CPGF mais viagens) sobre a despesa primária total do Governo Central, usando a série do Resultado do Tesouro Nacional; o identificador da série é fixado na coleta e registrado ANTES do cálculo. Se o peso for pequeno, o texto diz isso e não sugere que o item explica prosperidade.
4. Literatura: consultas em inglês e português rodadas pelo mesmo `coletar.py` (filtro Q1 igual ao selado), mais a segunda camada abaixo. Consultas fixadas ao abrir a rodada, antes de ler resultado: "Brazil government credit card spending", "Brazil public sector travel expenses", "cartão corporativo governo federal gastos", "despesa de custeio governo federal Brasil".

## D. Segunda camada de fontes (rotulada "não revisada por pares")

1. Fontes: documentos de trabalho e relatórios do Banco Central do Brasil, do BIS, do FMI e do Ipea (textos para discussão). Busca por consulta nas páginas oficiais de cada fonte, com busca e bruto hasheados. Fonte que não puder ser coletada por código é registrada como "não coletada", sem substituir por memória.
2. Aplica-se a TODOS os 28 episódios, com as mesmas consultas da camada Q1. Não depende do resultado da EMENDA-14.
3. Critério de entrada: Brasil no título ou no resumo; texto completo disponível publicamente; sem exigência de palavra de desenho. A codificação usa a mesma escala, os mesmos campos e os mesmos leitores da EMENDA-14.
4. Rótulo e separação: esta camada NUNCA é somada ao número da camada Q1, nem contada no mesmo gráfico sem rótulo. Cada linha traz `camada = nao_revisada_por_pares`.

## E. O que NÃO será afirmado

Que Pix, autonomia do Banco Central ou disciplina de despesa "funcionaram" ou "são boas" por afirmação do autor. Que cartão e viagem expliquem prosperidade antes de medido o peso. Nenhum ranking, nenhuma nota, nenhuma atribuição de causa a governo.

## F. Consequência

Se uma camada devolver zero estudo que meça o episódio, o artigo e a página escrevem o zero. Zero na camada não é zero na literatura.
