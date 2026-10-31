"""Concordância e desempate (regras da EMENDA-14 §E) para uma camada: entrada<K>/ + saida<K>-{grok,gemini}/.

Uso: python3 concordancia_camada.py <2|3> <rotulo-da-camada>   (K=2 segunda camada, K=3 exploratória)
Episódios vêm do próprio arquivo de entrada ("- NN nome"). Saídas: codificado-camada<K>.csv e concordancia-camada<K>.md
"""

import csv
import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

AQUI = Path(__file__).resolve().parent
K, ROTULO = sys.argv[1], sys.argv[2]
CONS = {"nao": 0, "parcial": 1, "sim": 2}


def carregar(l):
    return {p.stem: (json.load(open(p))["resposta"] if json.load(open(p))["valido"] else None) for p in (AQUI / f"saida{K}-{l}").glob("*.json")}


def kappa(a, b, cats, linear):
    n = len(a)
    ix = {c: i for i, c in enumerate(cats)}
    k = len(cats)
    w = (lambda i, j: 1 - abs(i - j) / (k - 1)) if linear else (lambda i, j: 1.0 if i == j else 0.0)
    o = sum(w(ix[x], ix[y]) for x, y in zip(a, b, strict=True)) / n
    pa, pb = Counter(a), Counter(b)
    e = sum(w(ix[c1], ix[c2]) * pa[c1] * pb[c2] for c1 in cats for c2 in cats) / (n * n)
    return (o - e) / (1 - e) if e != 1 else 1.0


g, m = carregar("grok"), carregar("gemini")
chaves = sorted(p.stem for p in (AQUI / f"entrada{K}").glob("*.txt"))
faltam = [c for c in chaves if not g.get(c) or not m.get(c)]
if faltam:
    sys.exit(f"faltam ou inválidas: {faltam}")
linhas, ng, nm, eg, em, dg, dm, desac = [], [], [], [], [], [], [], []
tit = {}
for c in chaves:
    txt = (AQUI / f"entrada{K}" / f"{c}.txt").read_text()
    tit[c] = re.search(r"título: (.*)", txt).group(1)
    eps = re.findall(r"^- (\d+) (.*)$", txt, re.M)
    a, b = g[c], m[c]
    na, nb = str(a["nivel"]), str(b["nivel"])
    nums = [int(x) for x in (na, nb) if x != "I"]
    nivel = str(max(nums)) if nums else "I"
    ng.append(na); nm.append(nb)
    if na != nb: desac.append((c, "nivel", na, nb, nivel))
    pares = {}
    for k, _ in eps:
        va = (a["episodios"].get(k) or a["episodios"].get(k.lstrip("0")) or "nao")
        vb = (b["episodios"].get(k) or b["episodios"].get(k.lstrip("0")) or "nao")
        fin = min(va, vb, key=lambda x: CONS[x]); pares[k] = fin
        eg.append(va); em.append(vb)
        if va != vb: desac.append((c, f"mede_{k}", va, vb, fin))
    da, db = a["direcao"], b["direcao"]
    dg.append(da); dm.append(db)
    if da != db: desac.append((c, "direcao", da, db, "discordante"))
    linhas.append({"chave": c, "titulo": tit[c], "camada": ROTULO, "nivel": nivel, "direcao": da if da == db else "discordante",
                   "desfecho_grok": a["desfecho_medido"], "desfecho_gemini": b["desfecho_medido"], **{f"mede_{k}": v for k, v in pares.items()}})
pct = lambda x, y: 100 * sum(p == q for p, q in zip(x, y, strict=True)) / len(x)  # noqa: E731
num = [(x, y) for x, y in zip(ng, nm, strict=True) if x != "I" and y != "I"]
rel = [f"# Concordância dos leitores, camada `{ROTULO}`\n", f"Estudos: {len(chaves)}; pares: {len(eg)}.\n", "| Campo | n | Concordância | Kappa |", "|---|---|---|---|",
       f"| nivel (1-4, ponderado linear) | {len(num)} | {pct([x for x,_ in num],[y for _,y in num]):.1f}% | {kappa([x for x,_ in num],[y for _,y in num],list('1234'),True):.2f} |" if num else "| nivel | 0 | - | - |",
       f"| mede_o_episodio | {len(eg)} | {pct(eg, em):.1f}% | {kappa(eg, em, ['nao','parcial','sim'], False):.2f} |",
       f"| direcao | {len(dg)} | {pct(dg, dm):.1f}% | {kappa(dg, dm, sorted(set(dg)|set(dm)), False):.2f} |", "",
       f"## Desacordos ({len(desac)})", "", "| Estudo | Campo | Grok | Gemini | Final |", "|---|---|---|---|---|"] + [f"| {c} | {f} | {x} | {y} | {z} |" for c, f, x, y, z in desac]
rel += ["", "## Por estudo (valor final)", "", "| Estudo | Nível | Direção | Mede (por episódio) |", "|---|---|---|---|"]
for L in linhas:
    rel.append(f"| {L['titulo'][:80]} | {L['nivel']} | {L['direcao']} | " + ", ".join(f"{k[5:]}={v}" for k, v in L.items() if k.startswith("mede_")) + " |")
cols = sorted({k for L in linhas for k in L}, key=lambda k: (k.startswith("mede_"), k))
with open(AQUI / f"codificado-camada{K}.csv", "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=cols); w.writeheader(); w.writerows(linhas)
(AQUI / f"concordancia-camada{K}.md").write_text("\n".join(rel) + "\n")
print("\n".join(rel[:9]))
