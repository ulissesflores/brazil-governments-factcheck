"""Causal-evidence layer (amendments 14 and 15): what the literature measured, by policy episode.

Reads the codings of three layers that are NEVER summed (peer-reviewed Q1 journals, working
papers, post-hoc exploratory search), the lever map (who had the power to decide, by the norm) and
the spending-discipline calculation (cards plus travel over primary expenditure), all under
``data/raw/literatura-fase3`` and ``data/raw/custeio-fase3``, and reshapes them into
``output/pesquisa-causal.json``: counts, one row per episode and the per-term table. No score, no
ranking, no sum across layers, no claim about competence: the article that quotes these numbers
(``tests/test_pesquisa_causal.py`` pins every one) says only what each study measured.
"""

import csv
import json
from collections import Counter, defaultdict
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[2]
LIT = RAIZ / "data" / "raw" / "literatura-fase3"
CUS = RAIZ / "data" / "raw" / "custeio-fase3" / "resultado"
CAMADAS = {
    "q1": "codificacao-forca/codificado.csv",
    "camada2": "codificacao-forca/codificado-camada2.csv",
    "exploratoria": "codificacao-forca/codificado-camada3.csv",
}
#: Episode 28 (cards and travel) is not a literature episode; the 27 policy episodes are 01-27.
EPISODIOS = [f"{i:02d}" for i in range(1, 29)]


def _lido(caminho):
    """Read a CSV into a list of dicts."""
    with open(caminho, newline="", encoding="utf-8") as fh:
        return list(csv.DictReader(fh))


def _camada(arquivo):
    """Counts of one layer: studies, levels, directions of the studies that measure, per episode.

    A study "measures" an episode when its ``mede_<ep>`` is ``sim`` (without caveat) or ``parcial``
    (in part); every other value is "does not measure". Directions count each measuring study once.
    """
    estudos = _lido(LIT / arquivo)
    por_ep = defaultdict(list)
    medem = []
    for r in estudos:
        valores = [v for k, v in r.items() if k.startswith("mede_") and v]
        for k, v in r.items():
            if k.startswith("mede_") and v:
                por_ep[k[5:].zfill(2)].append(v)
        if "sim" in valores:
            medem.append(("sim", r["direcao"]))
        elif "parcial" in valores:
            medem.append(("parcial", r["direcao"]))
    episodios = {}
    for ep in EPISODIOS:
        lst = por_ep.get(ep, [])
        episodios[ep] = [len(lst), lst.count("sim"), lst.count("parcial")]  # entered, sim, parcial
    return {
        "estudos": len(estudos),
        "pares_estudo_episodio": sum(len(v) for v in por_ep.values()),
        "niveis": dict(sorted(Counter(r["nivel"] for r in estudos).items())),
        "medem_sem_ressalva": sum(1 for m, _ in medem if m == "sim"),
        "medem_em_parte": sum(1 for m, _ in medem if m == "parcial"),
        "direcao_dos_que_medem": dict(sorted(Counter(d for _, d in medem).items())),
        "por_episodio": episodios,
    }


def _alavancas():
    """Lever map: lines of act or norm, lines without a verified base, deciders per episode."""
    linhas = _lido(LIT / "alavancas/alavancas.csv")
    decisores = defaultdict(set)
    for r in linhas:
        ep = r["episodio"].split()[0].zfill(2)
        decisores[ep] |= {d.strip() for d in r["decisor"].split(";")}
    return {
        "linhas": len(linhas),
        "sem_base_verificada": sum(
            1 for r in linhas if r["ato_ou_norma"].strip() == "sem base verificada"
        ),
        "episodios": len(decisores),
        "decisores_por_episodio": {k: sorted(v) for k, v in sorted(decisores.items())},
    }


def _custeio():
    """Spending-discipline calculation: per term (real BRL of Sep/2026, nominal ratio) and per year."""
    por_mandato = _lido(CUS / "por-mandato.csv")  # lists keep the order of the terms
    despesa = _lido(CUS / "despesa-por-mandato.csv")
    peso = {int(r["ano"]): r for r in _lido(CUS / "peso-por-ano.csv")}
    real = {int(r["ano"]): r for r in _lido(CUS / "real-por-ano.csv")}
    completos = [
        a
        for a in peso
        if int(peso[a]["meses_cobertos"]) == 12 and float(peso[a]["viagens_milhoes"]) > 0
    ]
    razao = {a: float(peso[a]["razao_total_pct"]) for a in completos}
    return {
        "por_mandato": por_mandato,
        "despesa_primaria_por_mandato": despesa,
        "anos_completos_com_viagens": completos,
        "razao_maxima": {"ano": max(razao, key=razao.get), "pct": max(razao.values())},
        "razao_minima": {"ano": min(razao, key=razao.get), "pct": min(razao.values())},
        "custeio_real_R$bi_por_ano": {a: float(real[a]["custeio_R$bi"]) for a in sorted(real)},
    }


def construir():
    """Build the whole payload."""
    return {
        "camadas": {nome: _camada(arq) for nome, arq in CAMADAS.items()},
        "alavancas": _alavancas(),
        "custeio": _custeio(),
        "nota": "Three layers, never summed. Counts of studies that measure are not a verdict on any government.",
    }


def main():
    """Write ``output/pesquisa-causal.json``; return the number of Q1 studies."""
    dados = construir()
    (RAIZ / "output" / "pesquisa-causal.json").write_text(
        json.dumps(dados, ensure_ascii=False, indent=1, sort_keys=True) + "\n", encoding="utf-8"
    )
    return dados["camadas"]["q1"]["estudos"]


if __name__ == "__main__":
    print(f"pesquisa-causal.json: {main()} Q1 studies")
