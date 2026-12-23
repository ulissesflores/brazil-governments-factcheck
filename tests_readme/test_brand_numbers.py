# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 Carlos Ulisses Flores (Codex Hash Ltda.)
"""The README art and the five README files carry the published numbers, and only those.

Purpose
-------
Locks three things: (1) ``assets/brand/facts.json`` and every picture are what
``assets/brand/make_brand.py`` produces today from the sealed outputs, and the headline numbers
agree with an independent count from the data files; (2) each of the five README files prints
the headline numbers formatted for its language; (3) the five files are structurally equal
(same numbers, same link targets, same sections, tables and pictures), so a translation cannot
drift from the English text. This folder sits outside the seal (``tests/`` is sealed).

Inputs
------
``output/*.json``, ``data/curated/*.csv``, ``assets/brand/``, ``README*.md`` and ``tests/``.

Outputs
-------
Test results only.

How to run
----------
``python3 -m unittest discover -s tests_readme`` from the repository root.

Status
------
Checks of presentation of results already registered; nothing here is an analysis.

Author
------
Carlos Ulisses Flores, ORCID 0000-0002-6034-7765.
https://github.com/ulissesflores/brazil-governments-factcheck
"""

from __future__ import annotations

import csv
import importlib.util
import json
import re
import unittest
from collections import Counter
from datetime import date
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
BRAND = RAIZ / "assets" / "brand"
DEMO = RAIZ / "assets" / "demo"
LANGS = {
    "en": "README.md",
    "pt-BR": "README.pt-BR.md",
    "es": "README.es.md",
    "it": "README.it.md",
    "he": "README.he.md",
}

_spec = importlib.util.spec_from_file_location("make_brand", BRAND / "make_brand.py")
mb = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(mb)

NUM = re.compile(r"(?:(?<!\w)[−+-])?\d+(?:[.,]\d+)*")
ALVO = re.compile(r'(?:src|srcset|href)="([^"]+)"|\]\(([^)\s]+)\)')


def _json(nome: str) -> dict:
    """Read one sealed output file."""
    return json.loads((RAIZ / "output" / nome).read_text(encoding="utf-8"))


def _csv_rows(nome: str) -> list[dict]:
    """Read one curated table."""
    with (RAIZ / "data" / "curated" / nome).open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def _readme(nome: str) -> str:
    """Return the text of one README file."""
    return (RAIZ / nome).read_text(encoding="utf-8")


def _normaliza(tok: str) -> str:
    """One form for a number: no thousands separator, dot decimal, hyphen as the sign."""
    t = tok.replace("−", "-")
    if re.fullmatch(r"[-+]?\d{1,3}(?:[.,]\d{3})+", t):
        return re.sub(r"[.,]", "", t)
    return t.replace(",", ".")


def _alvo(destino: str) -> str:
    """Normalise a link target so that the five languages compare equal."""
    destino = re.sub(
        r"docs/(?:en|pt-BR|es|it|he)/METHODOLOGY\.md", "docs/<lang>/METHODOLOGY.md", destino
    )
    destino = re.sub(r"(ulissesflores\.com)/(?:en|es|it|he)/", r"\1/", destino)
    return re.sub(r"placar\.(?:en|pt-BR|es|it|he)\.svg", "placar.<lang>.svg", destino)


def _perfil(texto: str) -> tuple[Counter, Counter, Counter]:
    """Numbers, link targets and structure of a README, comparable across languages."""
    texto = texto.replace("\u200e", "")
    sem_link = ALVO.sub(" ", texto)
    sem_link = re.sub(r"https?://\S+", " ", sem_link)
    sem_link = re.sub(r"`[^`]*`", " ", sem_link)
    nums = Counter(_normaliza(t) for t in NUM.findall(sem_link))
    alvos = Counter(
        _alvo(a or b)
        for a, b in ALVO.findall(texto)
        if not re.fullmatch(r"README(\.[\w-]+)?\.md", a or b)
        and ".github/community/" not in (a or b)
        and "img.shields.io" not in (a or b)
        and not re.search(r"assets/brand/(banner|cards|chart)-", a or b)
    )
    linhas = texto.split("\n")
    estrutura = Counter(
        {
            "sections": sum(ln.startswith("## ") for ln in linhas),
            "table rows": sum(ln.startswith("|") for ln in linhas),
            "pictures": texto.count("<picture>"),
            "code blocks": texto.count("```") // 2,
            "callouts": sum(ln.startswith("> [!") for ln in linhas),
        }
    )
    return nums, alvos, estrutura


def _meses_omitidos() -> tuple[float, float]:
    """Months left out and in total, counted again from ``mandatos.csv`` (days / 30.4375)."""
    omitidos = cobertos = 0.0
    for t in _csv_rows("mandatos.csv"):
        meses = (date.fromisoformat(t["saida"]) - date.fromisoformat(t["posse"])).days / 30.4375
        if t["no_infografico"] == "NAO" and t["id"] != "junta":
            omitidos += meses
        else:
            cobertos += meses
    return omitidos, omitidos + cobertos


class TestFatosDaArte(unittest.TestCase):
    """The pictures are generated from the data, never typed."""

    def test_facts_json_e_o_que_o_gerador_mede_hoje(self) -> None:
        """``facts.json`` equals what ``measure()`` reads today."""
        gravado = json.loads((BRAND / "facts.json").read_text(encoding="utf-8"))
        self.assertEqual(gravado, json.loads(json.dumps(mb.measure())))

    def test_manchetes_batem_com_uma_contagem_independente(self) -> None:
        """The headline numbers equal a second count from the raw rows of the data files."""
        f = mb.measure()
        linhas = _json("results.json")["linhas"]
        cont = Counter(r["veredito"] for r in linhas)
        self.assertEqual(
            (
                len(linhas),
                cont["REPRODUZ"],
                cont["APROXIMADO"],
                cont["NAO_REPRODUZ"],
                cont["NAO_VERIFICADO"],
            ),
            (57, 2, 19, 29, 7),
        )
        self.assertEqual(
            (f["printed"], f["reproduce"], f["approximate"], f["not_reproduce"], f["not_verified"]),
            (57, 2, 19, 29, 7),
        )
        omitidos, total = _meses_omitidos()
        self.assertEqual((round(omitidos, 1), round(total, 1)), (257.6, 750.1))
        self.assertEqual(round(100 * omitidos / total, 1), 34.3)
        self.assertAlmostEqual(f["share_omitted"], 100 * omitidos / total, places=9)
        self.assertEqual(f["reference_date"], _csv_rows("mandatos.csv")[-1]["saida"])

    def test_episodios_sem_estudo_q1(self) -> None:
        """10 of the 27 policy episodes have no quartile-1 study, by two routes."""
        f = mb.measure()
        lit = _json("literatura.json")
        sem_incluidos = [e["numero"] for e in lit["episodios"] if not e["incluidos"]]
        por_episodio = _json("pesquisa-causal.json")["camadas"]["q1"]["por_episodio"]
        sem_estudo = [e["numero"] for e in lit["episodios"] if por_episodio[e["numero"]][0] == 0]
        self.assertEqual(sem_incluidos, sem_estudo)
        self.assertEqual((f["episodes"], f["episodes_without_q1"]), (27, 10))
        self.assertEqual(len(sem_estudo), 10)

    def test_toda_figura_existe_nos_cinco_idiomas_e_dois_temas(self) -> None:
        """Banner, cards and chart exist for every language and theme, with a ``<title>``."""
        for lang in LANGS:
            for tema in ("light", "dark"):
                for tipo in ("banner", "cards", "chart"):
                    arq = BRAND / f"{tipo}-{lang}-{tema}.svg"
                    self.assertTrue(arq.is_file(), arq.name)
                    self.assertIn("<title>", arq.read_text(encoding="utf-8"))

    def test_figuras_sao_as_que_o_gerador_escreveria(self) -> None:
        """Every picture is byte for byte what the generator draws from the facts."""
        f = mb.measure()
        spec = mb.spec_for(f)
        desenho = {"banner": mb.banner, "cards": mb.cards, "chart": mb.chart}
        for lang in LANGS:
            for tema in ("light", "dark"):
                for tipo, fn in desenho.items():
                    self.assertEqual(
                        (BRAND / f"{tipo}-{lang}-{tema}.svg").read_text(encoding="utf-8"),
                        fn(spec, lang, tema, f),
                        f"{tipo} {lang} {tema}",
                    )

    def test_cartoes_mostram_as_manchetes(self) -> None:
        """The four cards of every language print the four headline values."""
        f = mb.measure()
        for lang in LANGS:
            esperado = [
                f"{mb.fmt(f['not_reproduce'], lang)}/{mb.fmt(f['printed'], lang)}",
                f"{mb.fmt(f['reproduce'], lang)}/{mb.fmt(f['printed'], lang)}",
                mb.fmt(f["share_omitted"], lang, 1) + "%",
                f"{mb.fmt(f['episodes_without_q1'], lang)}/{mb.fmt(f['episodes'], lang)}",
            ]
            svg = (BRAND / f"cards-{lang}-light.svg").read_text(encoding="utf-8")
            for s in esperado:
                self.assertIn(s, svg, f"cards {lang} lacks {s}")

    def test_marca_escura_do_laboratorio_deriva_da_clara(self) -> None:
        """The dark lab mark has the transparency of the original light mark."""
        try:
            from PIL import Image
        except (
            ImportError
        ):  # Pillow is optional here; the figure tests of ``tests/`` need it anyway
            self.skipTest("Pillow not installed")
        clara = Image.open(BRAND / "lab-lockup-light.png").convert("RGBA")
        escura = Image.open(BRAND / "lab-lockup-dark.png").convert("RGBA")
        self.assertEqual(clara.size, escura.size)
        self.assertEqual(clara.getchannel("A").tobytes(), escura.getchannel("A").tobytes())


class TestReadmes(unittest.TestCase):
    """The five README files print the same published numbers."""

    def test_manchetes_em_cada_idioma(self) -> None:
        """Each README prints the headline numbers with the marks of its language."""
        f = mb.measure()
        for lang, nome in LANGS.items():
            texto = _readme(nome)
            esperado = [
                mb.fmt(f["printed"], lang),
                mb.fmt(f["months_omitted"], lang, 1),
                mb.fmt(f["months_total"], lang, 1),
                mb.fmt(f["share_omitted"], lang, 1) + "%",
                f"{mb.fmt(f['reproduce'], lang)} / {mb.fmt(f['approximate'], lang)} / "
                f"{mb.fmt(f['not_reproduce'], lang)} / {mb.fmt(f['not_verified'], lang)}",
                f"{mb.fmt(f['episodes_without_q1'], lang)} / ",
            ]
            for s in esperado:
                self.assertIn(
                    s.replace("\u200e", ""), texto.replace("\u200e", ""), f"{nome} lacks {s}"
                )

    def test_contagens_da_camada_curada_e_das_camadas_novas(self) -> None:
        """Counts of the curated layer and of the later layers, recounted from the data files."""
        obs = len(_csv_rows("observations.csv"))
        ind = len(_csv_rows("indicators.csv"))
        quebras = len(_csv_rows("quebras.csv"))
        self.assertEqual((obs, ind, quebras), (26490, 279, 229))
        indice, terminal, lit = (
            _json("indice.json"),
            _json("terminal.json"),
            _json("literatura.json"),
        )
        self.assertEqual(
            (
                len(indice["itens"]),
                len(terminal["indicadores"]),
                len(lit["estudos"]),
                len(lit["episodios"]),
            ),
            (39, 103, 43, 27),
        )
        emendas = list((RAIZ / "data" / "raw" / "preregistro").glob("PREREGISTRATION-EMENDA-??.md"))
        self.assertEqual(len(emendas), 15)
        for lang, nome in LANGS.items():
            texto = _readme(nome).replace("\u200e", "")
            for s in (
                mb.fmt(obs, lang).replace("\u200e", ""),
                "279",
                "229",
                "39",
                "103",
                "43",
                "15",
            ):
                self.assertIn(s, texto, f"{nome} lacks {s}")

    def test_numeros_do_achado_na_ordem(self) -> None:
        """The Finding prints total, not reproduced, rescued by an alternative and reproduced."""
        linhas = _json("results.json")["linhas"]
        nao = [x for x in linhas if x["veredito"] == "NAO_REPRODUZ"]
        outra = sum(
            any(s["veredito"] in ("REPRODUZ", "APROXIMADO") for s in x["sensibilidade"])
            for x in nao
        )
        f = mb.measure()
        self.assertEqual(outra, 12)
        doze = {"en": "twelve", "pt-BR": "doze", "es": "doce", "it": "dodici", "he": "שנים-עשר"}
        esperado = [f["printed"], len(nao), f["reproduce"], 1964, 2026]
        q1 = _json("pesquisa-causal.json")["camadas"]["q1"]
        for lang, nome in LANGS.items():
            texto = _readme(nome).replace("\u200e", "")
            achado = texto.split("[!IMPORTANT]")[1].split("\n\n")[0]
            self.assertEqual([int(n) for n in re.findall(r"\d+", achado)], esperado, nome)
            self.assertIn(doze[lang], achado, nome)
            tabela = [ln for ln in texto.split("\n") if ln.startswith("|")]
            self.assertTrue(any("| 39 / 103 / 43 |" in ln for ln in tabela), nome)
            self.assertTrue(any("| 10 / 10 / 7 |" in ln for ln in tabela), nome)
            self.assertTrue(any("/ 279 / 229 |" in ln for ln in tabela), nome)
            self.assertTrue(any("| 15 |" in ln for ln in tabela), nome)
        self.assertEqual(sum(v[1] + v[2] > 0 for v in q1["por_episodio"].values()), 7)

    def test_selo_de_testes_conta_funcoes_de_teste(self) -> None:
        """The badge counts test functions, as its label says (pytest also counts cases)."""
        funcoes = sum(
            t.read_text(encoding="utf-8").count("\ndef test_")
            for t in (RAIZ / "tests").glob("test_*.py")
        )
        for nome in LANGS.values():
            texto = _readme(nome)
            self.assertIn(f"tests-{funcoes}_test_functions-success", texto, nome)
            self.assertNotIn("_passing-", texto, nome)

    def test_afirmacoes_corrigidas_nao_voltam(self) -> None:
        """Wordings that the data do not support stay out of the five files."""
        for nome in LANGS.values():
            texto = _readme(nome)
            self.assertNotIn("series since 1964", texto)
            self.assertNotIn(
                "desde 1964,", texto.split("\n\n")[3] if len(texto.split("\n\n")) > 3 else ""
            )
            self.assertNotIn("26,490 observations in 279 indicators", texto)

    def test_seletor_de_idiomas_e_destaque_do_corrente(self) -> None:
        """The selector links the four other files and shows the current one in bold."""
        for lang, nome in LANGS.items():
            topo = _readme(nome).split("</div>")[0]
            for outro, arq in LANGS.items():
                if outro == lang:
                    self.assertNotIn(f"]({arq})", topo, nome)
                else:
                    self.assertIn(f"]({arq})", topo, nome)
            self.assertEqual(
                len(re.findall(r"\*\*[^*\n]{3,30}\*\* · |\) · \*\*[^*\n]{3,30}\*\*", topo)), 1, nome
            )

    def test_paridade_com_o_ingles(self) -> None:
        """Numbers, link targets and structure equal the English file."""
        n_en, a_en, e_en = _perfil(_readme(LANGS["en"]))
        for lang, nome in LANGS.items():
            if lang == "en":
                continue
            n, a, e = _perfil(_readme(nome))
            self.assertEqual(dict(n_en - n), {}, f"{nome}: numbers missing")
            self.assertEqual(dict(n - n_en), {}, f"{nome}: numbers added")
            self.assertEqual(dict(a_en - a), {}, f"{nome}: link targets missing")
            self.assertEqual(dict(a - a_en), {}, f"{nome}: link targets added")
            self.assertEqual(dict(e_en), dict(e), f"{nome}: structure differs")

    def test_cada_idioma_embute_a_sua_arte(self) -> None:
        """Each README embeds the banner, cards and chart of its own language, in both themes."""
        for lang, nome in LANGS.items():
            texto = _readme(nome)
            for tipo in ("banner", "cards", "chart"):
                for tema in ("light", "dark"):
                    self.assertIn(f"assets/brand/{tipo}-{lang}-{tema}.svg", texto, nome)
            self.assertIn(f"output/figures/placar.{lang}.svg", texto, nome)
            self.assertEqual(texto.count("<img alt="), 5, nome)

    def test_hebraico_em_bloco_rtl_com_alertas_fora(self) -> None:
        """The Hebrew body sits in a right-to-left block; the GFM alerts stay outside it."""
        texto = _readme(LANGS["he"])
        self.assertEqual(texto.count('<div dir="rtl">'), 1)
        abre = texto.index('<div dir="rtl">')
        for m in re.finditer(r"^> \[!", texto, re.M):
            self.assertLess(m.start(), abre)
        self.assertTrue(texto.rstrip().endswith("</div>"))

    def test_todo_arquivo_local_citado_existe(self) -> None:
        """Every local image, link or recording a README names exists in the tree."""
        for nome in LANGS.values():
            texto = _readme(nome)
            for a, b in ALVO.findall(texto):
                alvo = (a or b).split("#")[0]
                if not alvo or re.match(r"[a-z]+:", alvo):
                    continue
                self.assertTrue(
                    (RAIZ / alvo).exists(), f"{nome} names {alvo}, which does not exist"
                )

    def test_sem_caminho_pessoal_na_arte_nem_nas_gravacoes(self) -> None:
        """No personal path in the READMEs, the art or the recordings' scripts."""
        alvos = [RAIZ / n for n in LANGS.values()]
        alvos += list(BRAND.glob("*.svg")) + list(BRAND.glob("*.py")) + list(DEMO.glob("*.tape"))
        for arq in alvos:
            self.assertNotIn("/Users/", arq.read_text(encoding="utf-8"), arq.name)

    def test_rodape_das_figuras_traz_o_selo_da_versao_publicada(self) -> None:
        """The scoreboard and area figures print the recorded seal of the last release."""
        registro = json.loads(
            (RAIZ / "timestamps" / "seal-v1.1.0.json").read_text(encoding="utf-8")
        )
        self.assertEqual(registro["release"], "v1.1.0")
        self.assertEqual(registro["files"], 2551)
        self.assertRegex(registro["chain_hash"], r"^c23484478cd818e3[0-9a-f]{48}$")
        figuras = sorted((RAIZ / "output" / "figures").glob("*.??*.svg"))
        figuras = [f for f in figuras if f.name.split(".")[0] in ("placar", "areas")]
        self.assertEqual(len(figuras), 10)
        for arq in figuras:
            self.assertIn(
                f"SHA-256: {registro['chain_hash'][:16]} ",
                arq.read_text(encoding="utf-8"),
                arq.name,
            )


if __name__ == "__main__":
    unittest.main()
