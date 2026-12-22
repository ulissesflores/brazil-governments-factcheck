<!--
SPDX-License-Identifier: CC-BY-4.0
SPDX-FileCopyrightText: 2026 Carlos Ulisses Flores (Codex Hash Ltda.)
-->

# Como contribuir

[English](../../CONTRIBUTING.md) · **Português (Brasil)** · [Español](CONTRIBUTING.es.md) · [Italiano](CONTRIBUTING.it.md) · [עברית](CONTRIBUTING.he.md)

Obrigado pelo interesse. Este é um repositório de pesquisa cujos números publicados são selados, então algumas regras diferem das de um projeto comum.

## Preparação

```bash
pip install -r requirements.txt   # Python 3.11 or 3.12
pip install ruff interrogate   # only for the lint step of the gate
```

## Verificações obrigatórias

Após cada alteração, todas as verificações a seguir devem passar (são as mesmas que o CI executa):

```bash
python make_provenance.py --verify && \
python run_all.py && \
ruff format --check . && ruff check . && \
interrogate -f 100 code scripts make_provenance.py run_all.py
```

**Limite conhecido da verificação.** A verificação completa é a que roda no Linux, no CI. No macOS, `python run_all.py` pode falhar nos testes de figura da infografia refeita (`output/figures/pesquisa-causal/pt-br/fig-6.png` sai com 1252 px de altura em vez de 1220), e falha do mesmo modo no `main`; a causa provável, não provada, é uma versão do Pillow sem o layout de texto raqm. Se falhar só ali, diga isso no pull request e confie no resultado do CI.

## Regras

1. **Todo número publicado é verificado por um teste.** Se um número mudar, mude o teste e explique o motivo no pull request.
2. **Nunca edite um arquivo congelado.** Congelados: `data/`, `docs/**/*.md`, `docs/**/*.bib`, `code/`, `scripts/*.py`, `tests/`, `run_all.py`, `make_provenance.py`, `REPRODUCIBILITY.md`, `output/*.json`. Publique qualquer correção em uma errata datada ou em uma nova versão, sem alterar o original.
3. **Confira o selo antes e depois da sua mudança** com `python make_provenance.py --verify`. Arquivos sob o selo: 2551, registrados em `output/provenance.json`. Sob o selo: `data/`, `docs/**/*.md`, `docs/**/*.bib`, `code/`, `tests/`, `run_all.py`, `make_provenance.py`, `REPRODUCIBILITY.md`. Congelados só por esta regra, então uma alteração ali não faria a verificação falhar: `scripts/*.py` (arquivos selados: 5 de 10), `output/*.json` (arquivos selados: 9 de 15); `.github/` e os arquivos da comunidade ficam fora dele; se um arquivo selado precisar mudar, diga isso no pull request, pois isso exige um selo novo e uma versão nova.
4. **Nenhum dado privado.** Nenhum caminho pessoal, token ou e-mail privado; a exceção são só os metadados públicos do autor.

## Contribuições bem-vindas

Um comando da documentação que falha; uma verificação de integridade que falha numa cópia sem alterações; um número publicado que não confere com a saída; um problema de dependência; uma divergência científica ou editorial, como issue pública.

## Pull requests

Descreva o que mudou e por quê em poucas linhas. Mantenha os commits pequenos; as mensagens de commit são em inglês, no imperativo, com título de no máximo 50 caracteres. As mudanças chegam ao `main` só por um pull request que passe nas verificações do CI.

Ao contribuir, você concorda que sua contribuição é licenciada sob Apache-2.0 para o código e CC-BY-4.0 para texto e dados, como indicado em `NOTICE`.

## Segurança

Relate vulnerabilidades em particular; veja `SECURITY.md`.

A participação segue o [Código de Conduta](../../CODE_OF_CONDUCT.md).
