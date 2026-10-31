"""Causal-evidence layer (amendments 14 and 15): every number the article quotes is pinned here."""

import csv
import hashlib
import json
from pathlib import Path

from govfc import causal

RAIZ = Path(__file__).resolve().parents[1]
LIT = RAIZ / "data" / "raw" / "literatura-fase3"
CUS = RAIZ / "data" / "raw" / "custeio-fase3" / "resultado"
P = json.loads((RAIZ / "output" / "pesquisa-causal.json").read_text(encoding="utf-8"))
Q1, C2, EX = P["camadas"]["q1"], P["camadas"]["camada2"], P["camadas"]["exploratoria"]
POLITICAS = [f"{i:02d}" for i in range(1, 28)]


def _csv(path):
    with open(path, newline="", encoding="utf-8") as fh:
        return list(csv.DictReader(fh))


def test_committed_output_equals_a_fresh_build():
    novo = json.loads(json.dumps(causal.construir(), ensure_ascii=False, sort_keys=True))
    assert novo == P


def test_q1_episodes_ten_without_study_ten_that_do_not_measure_seven_that_do():
    por = Q1["por_episodio"]
    sem_estudo = [e for e in POLITICAS if por[e][0] == 0]
    entrou_sem_medir = [e for e in POLITICAS if por[e][0] > 0 and por[e][1] + por[e][2] == 0]
    medem = [e for e in POLITICAS if por[e][1] + por[e][2] > 0]
    assert (len(sem_estudo), len(entrou_sem_medir), len(medem)) == (10, 10, 7)
    assert len(sem_estudo) + len(entrou_sem_medir) + len(medem) == 27
    assert {"01", "03", "13"} <= set(sem_estudo)  # Plano Real, LRF and the spending ceiling
    assert [e for e in POLITICAS if por[e][1] > 0] == ["04", "08", "16", "17"]  # without caveat


def test_q1_levels_directions_and_pairs():
    assert Q1["estudos"] == 43 and Q1["pares_estudo_episodio"] == 47
    assert Q1["niveis"] == {"1": 12, "2": 9, "3": 6, "4": 16}
    assert Q1["medem_sem_ressalva"] + Q1["medem_em_parte"] == 17
    assert Q1["direcao_dos_que_medem"] == {
        "melhora": 9,
        "piora": 1,
        "misto": 3,
        "discordante": 2,
        "nao_aplicavel": 2,
    }


def test_working_papers_layer():
    assert C2["estudos"] == 24 and C2["pares_estudo_episodio"] == 29
    assert C2["niveis"] == {"1": 2, "2": 3, "3": 7, "4": 12}
    assert (C2["medem_sem_ressalva"], C2["medem_em_parte"]) == (1, 3)
    assert C2["direcao_dos_que_medem"] == {"melhora": 1, "piora": 2, "discordante": 1}
    assert [e for e in POLITICAS if C2["por_episodio"][e][1] > 0] == ["12"]  # Lava Jato


def test_exploratory_layer_only_looks_at_pix_central_bank_and_spending():
    assert EX["estudos"] == 11 and EX["niveis"] == {"1": 1, "2": 2, "4": 7, "I": 1}
    assert EX["medem_sem_ressalva"] == 0
    assert [e for e, v in EX["por_episodio"].items() if v[0] > 0] == ["18", "24", "28"]


def test_the_three_layers_are_never_summed():
    def chaves(x):
        if isinstance(x, dict):
            for k, v in x.items():
                yield k
                yield from chaves(v)
        elif isinstance(x, list):
            for v in x:
                yield from chaves(v)

    assert not {"total", "soma", "ranking"} & set(chaves(P))  # no cross-layer total, no ranking
    assert Q1["estudos"] + C2["estudos"] + EX["estudos"] == 78  # 43 + 24 + 11, reported apart


def test_lever_map():
    a = P["alavancas"]
    assert (a["linhas"], a["sem_base_verificada"], a["episodios"]) == (124, 4, 28)
    assert a["decisores_por_episodio"]["13"] == [
        "Congresso"
    ]  # ceiling decided by Congress, by the norm


def test_reader_agreement_reports_carry_the_published_kappas():
    esperado = {
        "concordancia.md": [
            "| 43 | 93.0% | 0.90 |",
            "| 47 | 70.2% | 0.50 |",
            "| 43 | 79.1% | 0.65 |",
        ],
        "concordancia-camada2.md": [
            "| 20 | 90.0% | 0.80 |",
            "| 29 | 69.0% | 0.29 |",
            "| 24 | 75.0% | 0.45 |",
        ],
        "concordancia-camada3.md": [
            "| 10 | 90.0% | 0.91 |",
            "| 11 | 45.5% | 0.15 |",
            "| 11 | 90.9% | 0.87 |",
        ],
    }
    for arq, linhas in esperado.items():
        texto = (LIT / "codificacao-forca" / arq).read_text(encoding="utf-8")
        for ln in linhas:
            assert ln in texto, (arq, ln)


def test_level_agreement_recomputed_from_the_two_readers():
    estudos = _csv(LIT / "codificacao-forca" / "codificado.csv")
    iguais = sum(1 for r in estudos if r["nivel_grok"] == r["nivel_gemini"])
    assert (iguais, len(estudos)) == (40, 43)
    assert round(100 * iguais / len(estudos), 1) == 93.0


def test_spending_discipline_per_term():
    por = P["custeio"]["por_mandato"]
    assert [(float(r["custeio_R$bi"]), float(r["razao_pct"])) for r in por] == [
        (3.0, 0.1474),
        (8.59, 0.1045),
        (6.05, 0.0661),
        (9.65, 0.1067),
    ]
    assert [r["meses_cobertos"] for r in por] == ["12", "48", "48", "43"]
    desp = [float(r["media_por_ano_R$bi"]) for r in P["custeio"]["despesa_primaria_por_mandato"]]
    assert desp == [755.0, 872.0, 1058.0, 1492.0, 1860.0, 2056.0, 2307.0, 2514.0]


def test_spending_extremes_and_yearly_sums_recomputed_from_the_yearly_table():
    c = P["custeio"]
    assert c["razao_maxima"] == {"ano": 2014, "pct": 0.1474}
    assert c["razao_minima"] == {"ano": 2020, "pct": 0.032}
    real = {int(r["ano"]): float(r["custeio_R$bi"]) for r in _csv(CUS / "real-por-ano.csv")}
    for anos, alvo in (
        (range(2015, 2019), 8.59),
        (range(2019, 2023), 6.05),
        (range(2023, 2027), 9.65),
    ):
        assert abs(sum(real[a] for a in anos) - alvo) < 0.006, (list(anos), alvo)


def test_amendments_14_and_15_texts_match_their_seal():
    pasta = RAIZ / "data" / "raw" / "preregistro"
    selos = {}
    for ln in (pasta / "manifest.jsonl").read_text(encoding="utf-8").splitlines():
        r = json.loads(ln)
        selos[r["arquivo"]] = r["sha256"]
    for nome in (
        "PREREGISTRATION-EMENDA-14.md",
        "PREREGISTRATION-EMENDA-15.md",
        "PREREGISTRATION-EMENDA-15-ANEXO-A4.md",
        "PROMPT-CODIFICADOR-EMENDA-14.md",
    ):
        assert hashlib.sha256((pasta / nome).read_bytes()).hexdigest() == selos[nome], nome
