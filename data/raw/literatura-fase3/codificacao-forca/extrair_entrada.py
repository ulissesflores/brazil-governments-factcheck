"""EMENDA-14 §B: monta a entrada de cada leitor (título, periódico, ano, resumo, episódios) dos 43 incluídos.

Reusa resumo_openalex / resumo_crossref do coletar.py; não lê nada além do bruto hasheado.
"""

import csv
import glob
import json
import re
import sys
from pathlib import Path

AQUI = Path(__file__).resolve().parent
LIT = AQUI.parent
sys.path.insert(0, str(LIT))
import coletar  # noqa: E402

eps = {e["numero"].zfill(2): e["episodio"] for e in csv.DictReader(open(LIT / "series/emenda11/episodios.csv"))}
inc = list(csv.DictReader(open(LIT / "series/emenda11/literatura_incluidos.csv")))

obras = {}
for f in glob.glob(str(LIT / "bruto/openalex*.json")):
    d = json.load(open(f))
    for w in d.get("results", []):
        obras.setdefault(w["id"].rsplit("/", 1)[-1], w)

sem = []
for x in inc:
    w = obras.get(x["chave"])
    texto, origem = (coletar.resumo_openalex(w) if w else None), "OpenAlex"
    if not texto:
        nome = re.sub(r"[^A-Za-z0-9._-]", "_", x["doi"])
        p = LIT / f"bruto/crossref-{nome}.json"
        if p.exists():
            cr = json.load(open(p)).get("message", {})
            texto, origem = coletar.resumo_crossref(cr), "Crossref"
    if not texto:
        sem.append(x["chave"])
        texto, origem = "(sem resumo disponível no bruto)", "nenhuma"
    pares = [f"{k} {eps[k]}" for k in (e.strip().zfill(2) for e in x["episodios"].split(";"))]
    corpo = (
        f"chave: {x['chave']}\ntítulo: {x['titulo']}\nperiódico: {x['periodico']}\nano: {x['ano']}\n"
        f"episódios a avaliar (número e nome):\n" + "\n".join(f"- {p}" for p in pares) + f"\nresumo ({origem}): {texto}\n"
    )
    (AQUI / "entrada" / f"{x['chave']}.txt").write_text(corpo)
print(f"{len(inc)} estudos; {len(sem)} sem resumo: {sem}")
