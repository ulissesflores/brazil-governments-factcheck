"""EMENDA-15 Anexo C: busca EXPLORATORIA POS-HOC (episodios 18, 24, 28), sem filtro de instituicao; camada = exploratoria_pos_hoc.

Protocolo selado antes de consultar. Bruto hasheado em ``bruto/`` (cadeia ``manifest.jsonl`` desta pasta).
Aquisicao COM rede. Uso: PYTHONPATH=<repo>/code python3 coletar2.py
"""

import csv
import json
import re
import time
from pathlib import Path
from urllib.parse import quote

from govfc.chain import baixar

AQUI = Path(__file__).resolve().parent
L1 = AQUI.parent
INST = "I1342477950|I52989892|I1310145890|I3131024195"
CAMPOS = "id,doi,title,publication_year,type,relevance_score,cited_by_count,abstract_inverted_index,primary_location"
TETO = 5

eps = [(e["numero"].zfill(2), e["episodio"], [e["consulta_en"], e["consulta_pt"]])
       for e in csv.DictReader(open(L1 / "series/emenda11/episodios.csv"))]
eps.append(("28", "Disciplina da despesa de custeio do governo federal (cartões, viagens e diárias)",
            ["Brazil government credit card spending", "Brazil public sector travel expenses",
             "cartão corporativo governo federal gastos", "despesa de custeio governo federal Brasil"]))


def resumo(w):
    inv = w.get("abstract_inverted_index")
    if not inv:
        return None
    pos = {k: p for p, ks in inv.items() for k in ks}
    return " ".join(pos[k] for k in sorted(pos))


RE_BR = re.compile(r"brazil|brasil", re.I)
por_ep, sel_obras, tabela = {}, {}, []
for num, nome, consultas in [e for e in eps if e[0] in ("18", "24", "28")]:
    achados = {}
    for i, q in enumerate(dict.fromkeys(consultas)):
        url = (f"https://api.openalex.org/works?filter=title_and_abstract.search:{quote(q)},type:preprint|report"
               f"&sort=relevance_score:desc&per_page=200&select={CAMPOS}")
        destino = f"bruto-expl/q-{num}-{i}.json"
        if not (AQUI / destino).exists():
            baixar(AQUI, url, destino, nota=f"OpenAlex camada 2, episodio {num}, consulta {q!r}")
            time.sleep(0.4)
        for w in json.load(open(AQUI / destino)).get("results", []):
            txt = resumo(w)
            if not txt or not RE_BR.search((w.get("title") or "") + " " + txt):
                continue
            achados[w["id"].rsplit("/", 1)[-1]] = (w, txt)
    ordem = sorted(achados.items(), key=lambda kv: (-(kv[1][0].get("relevance_score") or 0), -(kv[1][0].get("cited_by_count") or 0), kv[0]))
    sel = ordem[:TETO]
    tabela.append({"numero": num, "episodio": nome, "passaram_filtros": len(achados), "selecionados": len(sel)})
    for k, (w, txt) in sel:
        por_ep.setdefault(k, []).append(f"{num} {nome}")
        sel_obras[k] = (w, txt)

(AQUI / "series").mkdir(exist_ok=True)
with open(AQUI / "series/episodios-exploratoria.csv", "w", newline="") as f:
    wr = csv.DictWriter(f, fieldnames=["numero", "episodio", "passaram_filtros", "selecionados"]); wr.writeheader(); wr.writerows(tabela)
with open(AQUI / "series/exploratoria_incluidos.csv", "w", newline="") as f:
    wr = csv.writer(f); wr.writerow(["chave", "doi", "titulo", "ano", "tipo", "fonte", "episodios", "camada"])
    for k, (w, txt) in sorted(sel_obras.items()):
        src = ((w.get("primary_location") or {}).get("source") or {}).get("display_name") or ""
        wr.writerow([k, w.get("doi") or "", w.get("title"), w.get("publication_year"), w.get("type"), src, "; ".join(n.split()[0] for n in por_ep[k]), "exploratoria_pos_hoc"])
ent = AQUI.parent / "codificacao-forca" / "entrada3"
ent.mkdir(exist_ok=True)
for k, (w, txt) in sel_obras.items():
    src = ((w.get("primary_location") or {}).get("source") or {}).get("display_name") or "documento de trabalho"
    corpo = (f"chave: {k}\ntítulo: {w.get('title')}\nperiódico: {src}\nano: {w.get('publication_year')}\n"
             "episódios a avaliar (número e nome):\n" + "\n".join(f"- {p}" for p in por_ep[k]) + f"\nresumo (OpenAlex): {txt}\n")
    (ent / f"{k}.txt").write_text(corpo)
print(f"{len(sel_obras)} obras selecionadas; por episódio (passaram/selecionados):")
for t in tabela:
    print(f"  {t['numero']} {t['passaram_filtros']}/{t['selecionados']}  {t['episodio'][:50]}")
