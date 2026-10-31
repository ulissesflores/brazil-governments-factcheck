"""EMENDA-14 §E: concordância entre os dois leitores, desempate escrito e tabela por episódio.

Desempate (escrito antes): nivel -> o de MAIOR número entre os numéricos (I só se ambos I);
mede_o_episodio -> nao > parcial > sim em conservadorismo; direcao divergente -> 'discordante'.
Uso: python3 concordancia.py [--parcial]   (sem --parcial exige os 43 dos dois leitores)
"""

import csv
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

AQUI = Path(__file__).resolve().parent
LIT = AQUI.parent
eps = {e["numero"].zfill(2): e["episodio"] for e in csv.DictReader(open(LIT / "series/emenda11/episodios.csv"))}
inc = {x["chave"]: x for x in csv.DictReader(open(LIT / "series/emenda11/literatura_incluidos.csv"))}


def carregar(leitor):
    out = {}
    for p in (AQUI / f"saida-{leitor}").glob("*.json"):
        d = json.load(open(p))
        out[d["chave"]] = d["resposta"] if d["valido"] else None
    return out


def kappa(a, b, cats, peso):
    n = len(a)
    if n == 0:
        return float("nan")
    k = len(cats)
    ix = {c: i for i, c in enumerate(cats)}
    w = lambda i, j: 1.0 - (abs(i - j) / (k - 1) if peso == "linear" else (0 if i == j else 1))  # noqa: E731
    obs = sum(w(ix[x], ix[y]) for x, y in zip(a, b, strict=True)) / n
    pa, pb = Counter(a), Counter(b)
    esp = sum(w(ix[c1], ix[c2]) * pa[c1] * pb[c2] for c1 in cats for c2 in cats) / (n * n)
    return (obs - esp) / (1 - esp) if esp != 1 else 1.0


g, m = carregar("grok"), carregar("gemini")
parcial = "--parcial" in sys.argv
chaves = sorted(set(g) & set(m)) if parcial else sorted(inc)
if not parcial:
    faltam = [c for c in chaves if c not in g or c not in m or g[c] is None or m[c] is None]
    if faltam:
        sys.exit(f"faltam/invalidas: {faltam}")

CONS = {"nao": 0, "parcial": 1, "sim": 2}
linhas, niv_g, niv_m, mede_g, mede_m, dir_g, dir_m = [], [], [], [], [], [], []
desacordos = []
for c in chaves:
    a, b = g[c], m[c]
    na, nb = str(a["nivel"]), str(b["nivel"])
    nums = [int(x) for x in (na, nb) if x != "I"]
    nivel = str(max(nums)) if nums else "I"
    if na != nb:
        desacordos.append((c, "nivel", na, nb, nivel))
    niv_g.append(na); niv_m.append(nb)
    pares = {}
    for k in (e.strip().zfill(2) for e in inc[c]["episodios"].split(";")):
        va, vb = a["episodios"].get(k.lstrip("0") or k) or a["episodios"].get(k), b["episodios"].get(k.lstrip("0") or k) or b["episodios"].get(k)
        va, vb = va or "nao", vb or "nao"
        final = min(va, vb, key=lambda x: CONS[x])
        pares[k] = final
        mede_g.append(va); mede_m.append(vb)
        if va != vb:
            desacordos.append((c, f"mede_{k}", va, vb, final))
    da, db = a["direcao"], b["direcao"]
    direcao = da if da == db else "discordante"
    if da != db:
        desacordos.append((c, "direcao", da, db, direcao))
    dir_g.append(da); dir_m.append(db)
    linhas.append({"chave": c, "titulo": inc[c]["titulo"], "nivel": nivel, "nivel_grok": na, "nivel_gemini": nb,
                   "direcao": direcao, "desfecho_grok": a["desfecho_medido"], "desfecho_gemini": b["desfecho_medido"],
                   **{f"mede_{k}": v for k, v in pares.items()}})

pct = lambda a, b: 100 * sum(x == y for x, y in zip(a, b, strict=True)) / len(a)  # noqa: E731
num = [(x, y) for x, y in zip(niv_g, niv_m, strict=True) if x != "I" and y != "I"]
rel = [f"# Concordância dos leitores (EMENDA-14)\n", f"Estudos: {len(chaves)}; pares estudo-episódio: {len(mede_g)}.\n",
       "| Campo | n | Concordância simples | Kappa de Cohen |", "|---|---|---|---|",
       f"| nivel (1-4, sem I; ponderado linear) | {len(num)} | {pct([x for x, _ in num], [y for _, y in num]):.1f}% | {kappa([x for x, _ in num], [y for _, y in num], ['1','2','3','4'], 'linear'):.2f} |",
       f"| nivel (todas as categorias, com I) | {len(niv_g)} | {pct(niv_g, niv_m):.1f}% | {kappa(niv_g, niv_m, ['1','2','3','4','I'], 'simples'):.2f} |",
       f"| mede_o_episodio | {len(mede_g)} | {pct(mede_g, mede_m):.1f}% | {kappa(mede_g, mede_m, ['nao','parcial','sim'], 'simples'):.2f} |",
       f"| direcao | {len(dir_g)} | {pct(dir_g, dir_m):.1f}% | {kappa(dir_g, dir_m, sorted(set(dir_g) | set(dir_m)), 'simples'):.2f} |", "",
       f"## Desacordos ({len(desacordos)})", "", "| Estudo | Campo | Grok | Gemini | Valor final (regra escrita) |", "|---|---|---|---|---|"]
rel += [f"| {c} | {campo} | {x} | {y} | {f} |" for c, campo, x, y, f in desacordos]

por_ep = defaultdict(lambda: Counter())
niveis_ep = defaultdict(Counter)
for L in linhas:
    for k, v in L.items():
        if k.startswith("mede_"):
            ep = k[5:]
            por_ep[ep][v] += 1
            if v in ("sim", "parcial"):
                niveis_ep[ep]["N" + L["nivel"]] += 1
rel += ["", "## Por episódio (valor final)", "", "| Episódio | Entraram | Medem (sim) | Parcial | Não | Níveis dos que medem (sim ou parcial) |", "|---|---|---|---|---|---|"]
for k, nome in eps.items():
    c = por_ep.get(k, Counter())
    n = sum(c.values())
    niv = ", ".join(f"{a} x{b}" for a, b in sorted(niveis_ep.get(k, {}).items())) or "-"
    rel.append(f"| {k} {nome} | {n} | {c['sim']} | {c['parcial']} | {c['nao']} | {niv} |")

sufixo = "-parcial" if parcial else ""
cols = sorted({k for L in linhas for k in L}, key=lambda k: (k.startswith("mede_"), k))
with open(AQUI / f"codificado{sufixo}.csv", "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=cols); w.writeheader(); w.writerows(linhas)
(AQUI / f"concordancia{sufixo}.md").write_text("\n".join(rel) + "\n")
print("\n".join(rel[:12]))
