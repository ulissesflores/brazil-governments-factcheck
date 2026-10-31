"""EMENDA-14/15: tabela única por episódio. Três camadas lado a lado, NUNCA somadas; cada uma com o seu rótulo."""

import csv
from collections import defaultdict
from pathlib import Path

AQUI = Path(__file__).resolve().parent
L = AQUI.parent
eps = {e["numero"].zfill(2): e["episodio"] for e in csv.DictReader(open(L / "series/emenda11/episodios.csv"))}
eps["28"] = "Disciplina da despesa de custeio do governo federal (cartões, viagens e diárias)"

dec = defaultdict(set)
for r in csv.DictReader(open(L / "alavancas/alavancas.csv")):
    k = r["episodio"].split()[0].zfill(2)
    for d in r["decisor"].split(";"):
        dec[k].add(d.strip())


def camada(arq):
    por = defaultdict(list)
    for r in csv.DictReader(open(L / arq)):
        for k, v in r.items():
            if k.startswith("mede_") and v:
                por[k[5:].zfill(2)].append((v, r["nivel"], r["direcao"], r["titulo"]))
    return por


C = {"Q1 (revisada por pares)": camada("codificacao-forca/codificado.csv"),
     "Camada 2 (não revisada por pares)": camada("codificacao-forca/codificado-camada2.csv"),
     "Exploratória pós-hoc (só ep. 18, 24, 28)": camada("codificacao-forca/codificado-camada3.csv")}


def resumo(lst):
    if not lst:
        return "0 / 0 / 0"
    sim = sum(v == "sim" for v, *_ in lst); par = sum(v == "parcial" for v, *_ in lst)
    return f"{len(lst)} / {sim} / {par}"


linhas = ["# Tabela por episódio (EMENDAS 14 e 15)", "",
          "Cada célula de estudos é `entraram / medem sem ressalva / medem em parte`. As camadas NÃO se somam. 'Medem' é o valor final pela regra de desempate escrita (o mais conservador dos dois leitores).", "",
          "| Episódio | Quem tinha o poder (pelo mapa de alavancas) | Q1 | Camada 2 | Exploratória |", "|---|---|---|---|---|"]
for k, nome in eps.items():
    d = "; ".join(sorted(dec.get(k, []))) or "-"
    cels = [resumo(C[c].get(k, [])) for c in C]
    if k not in ("18", "24", "28"):
        cels[2] = "-"
    linhas.append(f"| {k} {nome[:70]} | {d} | {cels[0]} | {cels[1]} | {cels[2]} |")
linhas += ["", "## Estudos que medem a política (sim ou parcial), por episódio e camada", ""]
for k, nome in eps.items():
    blocos = []
    for c, por in C.items():
        for v, n, d, t in por.get(k, []):
            if v in ("sim", "parcial"):
                blocos.append(f"- [{c}] mede {v}; nível {n}; direção {d}: {t[:110]}")
    if blocos:
        linhas += [f"### {k} {nome}", ""] + blocos + [""]
(AQUI / "tabela-por-episodio.md").write_text("\n".join(linhas) + "\n")
print("\n".join(linhas[:40]))
