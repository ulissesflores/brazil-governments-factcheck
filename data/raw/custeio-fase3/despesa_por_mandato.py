"""EMENDA-15 Anexo A4: despesa total real do Governo Central por mandato presidencial (RTN aba 1.1 linha 4 + IPCA SGS 433, base 2026-09)."""

import csv
import json
from pathlib import Path

import openpyxl

AQUI = Path(__file__).resolve().parent
idx, acc = {}, 1.0
for r in json.load(open(AQUI / "bruto/ipca/ipca-sgs433-ate-2026.json")):
    acc *= 1 + float(r["valor"]) / 100
    d = r["data"].split("/"); idx[(int(d[2]), int(d[1]))] = acc
base = idx[max(idx)]
wb = openpyxl.load_workbook(AQUI / "bruto/tesouro/rtn-serie-historica-mensal.xlsx", read_only=True, data_only=True)
rows = list(wb["1.1"].iter_rows(values_only=True))
datas = [c for c in rows[4][1:] if c is not None]
linha = [r for r in rows if r and r[0] and str(r[0]).strip() == "4. DESPESA TOTAL"][0]
den = {(d.year, d.month): float(v) for d, v in zip(datas, linha[1:], strict=False) if v is not None}
real = {k: v * 1e6 * base / idx[k] / 1e9 for k, v in den.items()}
MAND = [("FHC 1 (1995-1998), PARCIAL: a série começa em 1997", range(1995, 1999)), ("FHC 2 (1999-2002)", range(1999, 2003)),
        ("Lula 1 (2003-2006)", range(2003, 2007)), ("Lula 2 (2007-2010)", range(2007, 2011)), ("Dilma 1 (2011-2014)", range(2011, 2015)),
        ("Dilma 2/Temer (2015-2018)", range(2015, 2019)), ("Bolsonaro (2019-2022)", range(2019, 2023)),
        ("Lula 3 (2023-2026), EM ANDAMENTO: dados até julho de 2026", range(2023, 2027))]
out = []
for nome, anos in MAND:
    ms = [(a, m) for a in anos for m in range(1, 13) if (a, m) in real]
    tot = sum(real[k] for k in ms)
    out.append({"mandato": nome, "meses_cobertos": len(ms), "total_R$bi": round(tot, 0), "media_por_mes_R$bi": round(tot / len(ms), 1), "media_por_ano_R$bi": round(12 * tot / len(ms), 0)})
with open(AQUI / "resultado/despesa-por-mandato.csv", "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(out[0])); w.writeheader(); w.writerows(out)
md = ["# Despesa total do Governo Central por mandato, em R$ de setembro de 2026 (EMENDA-15, Anexo A4)", "",
      "RTN (Tesouro), tabela 1.1, linha 4, de 1997-01 a 2026-07, deflacionada pelo IPCA (base 2026-09). Mandato sem todos os meses é marcado; a média por ano é a média mensal vezes 12.", "",
      "| Mandato | Meses cobertos | Total (R$ bi) | Média por ano (R$ bi) |", "|---|---|---|---|"]
md += [f"| {o['mandato']} | {o['meses_cobertos']} | {o['total_R$bi']:,.0f} | {o['media_por_ano_R$bi']:,.0f} |" for o in out]
(AQUI / "resultado/DESPESA-POR-MANDATO.md").write_text("\n".join(md) + "\n")
print("\n".join(md))
