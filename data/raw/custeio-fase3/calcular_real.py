"""(GERADO de calcular.py) EMENDA-15 Anexo A3: valores em reais de set/2026. Origem: peso do custeio (cartões + viagens) sobre a despesa total do Governo Central.

Conta fixada e selada ANTES de somar. Sem desfecho, sem causa. Uso: uv run --python 3.12 --no-project --with openpyxl python -I calcular.py
"""

import csv
import datetime as dt
import io
import re
import zipfile
from collections import defaultdict
from pathlib import Path

import openpyxl

AQUI = Path(__file__).resolve().parent
csv.field_size_limit(10**9)


def num(s):
    s = (s or "").strip().replace("R$", "").strip()
    if not s:
        return None
    if "," in s:
        s = s.replace(".", "").replace(",", ".")
    try:
        return float(s)
    except ValueError:
        return None


# --- CPGF: soma líquida de "VALOR TRANSAÇÃO" por mês de extrato (nome do arquivo AAAAMM)
cpgf, cpgf_ruim = {}, defaultdict(int)
for z in sorted((AQUI / "bruto/cpgf").glob("*.zip")):
    ym = (int(z.stem[:4]), int(z.stem[4:]))
    tot, ruim = 0.0, 0
    with zipfile.ZipFile(z) as zf:
        with zf.open(zf.namelist()[0]) as f:
            rd = csv.reader(io.TextIOWrapper(f, encoding="latin-1"), delimiter=";")
            h = next(rd)
            i = [k for k, c in enumerate(h) if c.strip().strip('"').upper().startswith("VALOR TRANSA")][0]
            for r in rd:
                v = num(r[i]) if len(r) > i else None
                if v is None:
                    ruim += 1
                else:
                    tot += v
    cpgf[ym], cpgf_ruim[ym] = tot, ruim

# --- Viagens: diárias + passagens + outros gastos - devolução, mês de "Período - Data de início"
via, via_ruim = defaultdict(float), defaultdict(int)
for ano in range(2014, 2027):
    with zipfile.ZipFile(AQUI / f"bruto/viagens/{ano}.zip") as zf:
        nome = [n for n in zf.namelist() if n.endswith("_Viagem.csv")][0]
        with zf.open(nome) as f:
            rd = csv.reader(io.TextIOWrapper(f, encoding="latin-1"), delimiter=";")
            h = [c.strip() for c in next(rd)]
            col = {c: h.index(c) for c in ("Período - Data de início", "Valor diárias", "Valor passagens", "Valor devolução", "Valor outros gastos")}
            for r in rd:
                m = re.match(r"(\d{2})/(\d{2})/(\d{4})", r[col["Período - Data de início"]]) if len(r) > max(col.values()) else None
                vs = [num(r[col[k]]) for k in ("Valor diárias", "Valor passagens", "Valor outros gastos", "Valor devolução")] if m else None
                if not m or any(v is None for v in vs):
                    via_ruim[ano] += 1
                    continue
                via[(int(m.group(3)), int(m.group(2)))] += vs[0] + vs[1] + vs[2] - vs[3]

# --- Denominador: RTN aba 1.1, linha "4. DESPESA TOTAL" (R$ milhões correntes)
wb = openpyxl.load_workbook(AQUI / "bruto/tesouro/rtn-serie-historica-mensal.xlsx", read_only=True, data_only=True)
rows = list(wb["1.1"].iter_rows(values_only=True))
datas = [c for c in rows[4][1:] if c is not None]
linha = [r for r in rows if r and r[0] and str(r[0]).strip() == "4. DESPESA TOTAL"][0]
den = {(d.year, d.month): float(v) for d, v in zip(datas, linha[1:], strict=False) if v is not None}

# --- ano -> governo (mais dias), de mandatos.csv do repositório
mand = list(csv.DictReader(open("/Users/ulissesflores/Developer/brazil-governments-factcheck/data/curated/mandatos.csv")))


def gov(ano):
    d0, d1 = dt.date(ano, 1, 1), dt.date(ano, 12, 31)
    best, nd = None, 0
    for m in mand:
        a, b = dt.date.fromisoformat(m["posse"]), dt.date.fromisoformat(m["saida"])
        dias = (min(b - dt.timedelta(days=1), d1) - max(a, d0)).days + 1
        if dias > nd:
            best, nd = m["nome"], dias
    return best



import json

# --- Anexo A3: IPCA SGS 433 -> índice acumulado, preço-base = último mês publicado (2026-09)
ipca = json.load(open(AQUI / "bruto/ipca/ipca-sgs433-ate-2026.json"))
idx, acc = {}, 1.0
for r in ipca:
    d, m, a = r["data"].split("/")[0], int(r["data"].split("/")[1]), int(r["data"].split("/")[2])
    acc *= 1 + float(r["valor"]) / 100
    idx[(a, m)] = acc
base = idx[max(idx)]
fator = lambda ym: base / idx[ym]  # noqa: E731

ult_via = max(m for (a, m) in via if a == 2026)
linhas = []
for ano in range(2013, 2027):
    ms = [m for m in range(1, 13) if (ano, m) in cpgf and (ano, m) in den and (ano < 2014 or ano < 2026 or m <= ult_via)]
    so_cartoes = ano < 2014
    c = sum(cpgf[(ano, m)] * fator((ano, m)) for m in ms) / 1e9
    v = 0.0 if so_cartoes else sum(via.get((ano, m), 0.0) * fator((ano, m)) for m in ms) / 1e9
    d = sum(den[(ano, m)] * 1e6 * fator((ano, m)) for m in ms) / 1e9
    linhas.append({"ano": ano, "governo": gov(ano), "meses": len(ms), "cartoes_R$bi": round(c, 3), "viagens_R$bi": round(v, 3),
                   "custeio_R$bi": round(c + v, 3), "despesa_total_R$bi": round(d, 1), "nota": "só cartões" if so_cartoes else ("parcial" if len(ms) < 12 else "")})
with open(AQUI / "resultado/real-por-ano.csv", "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(linhas[0])); w.writeheader(); w.writerows(linhas)

por = defaultdict(lambda: [0.0, 0])
for L in linhas:
    if L["nota"] == "só cartões":
        continue
    por[L["governo"]][0] += L["custeio_R$bi"]; por[L["governo"]][1] += L["meses"]

# denominador sozinho, por governo, em anos completos (12 meses) de 1997 a 2025
den_gov = defaultdict(list)
for ano in range(1997, 2026):
    if all((ano, m) in den for m in range(1, 13)):
        den_gov[gov(ano)].append(sum(den[(ano, m)] * 1e6 * fator((ano, m)) for m in range(1, 13)) / 1e9)

md = ["# Valores em reais de setembro de 2026 (EMENDA-15, Anexo A3)", "",
      f"Deflator: IPCA (BCB SGS 433), índice acumulado de 1995-01 a 2026-09; base = 2026-09 (fator do último mês = 1). Os valores absolutos mudam; a razão do Anexo A não muda.", "",
      "| Ano | Governo | Meses | Cartões (R$ bi) | Viagens (R$ bi) | Custeio (R$ bi) | Despesa total (R$ bi) | Nota |", "|---|---|---|---|---|---|---|---|"]
md += [f"| {L['ano']} | {L['governo']} | {L['meses']} | {L['cartoes_R$bi']:.3f} | {L['viagens_R$bi']:.3f} | {L['custeio_R$bi']:.3f} | {L['despesa_total_R$bi']:,.0f} | {L['nota']} |" for L in linhas]
md += ["", "## Custeio (cartões + viagens) por governo, em R$ de set/2026 (anos com os dois numeradores)", "", "| Governo | Meses | Total (R$ bi) | Média por mês (R$ mi) |", "|---|---|---|---|"]
for g, (t, n) in por.items():
    md.append(f"| {g} | {n} | {t:.2f} | {1000*t/n:.0f} |")
md += ["", "## Despesa total do Governo Central por governo, em R$ de set/2026 (anos completos de 1997 a 2025; RTN começa em 1997)", "", "| Governo | Anos completos | Média anual (R$ bi) |", "|---|---|---|"]
for g, v in den_gov.items():
    md.append(f"| {g} | {len(v)} | {sum(v)/len(v):,.0f} |")
md += ["", "FHC aparece só com 1997-2002 (a série do Tesouro começa em 1997-01). Não há custeio (cartões e viagens) antes de 2013 nos arquivos em massa do portal (Anexo A3 §B)."]
(AQUI / "resultado/RESULTADO-REAL.md").write_text("\n".join(md) + "\n")
print("\n".join(md))
