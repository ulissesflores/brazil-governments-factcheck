"""EMENDA-15 Anexos A e A2: peso do custeio (cartões + viagens) sobre a despesa total do Governo Central.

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


ult_via = max(m for (a, m) in via if a == 2026)
linhas = []
for ano in range(2013, 2027):
    ms = [m for m in range(1, 13) if (ano, m) in cpgf and (ano, m) in den and (ano < 2014 or ano < 2026 or m <= ult_via)]
    so_cartoes = ano < 2014
    c = sum(cpgf[(ano, m)] for m in ms) / 1e6
    v = 0.0 if so_cartoes else sum(via.get((ano, m), 0.0) for m in ms) / 1e6
    d = sum(den[(ano, m)] for m in ms)
    linhas.append({"ano": ano, "governo": gov(ano), "meses_cobertos": len(ms), "cpgf_milhoes": round(c, 1), "viagens_milhoes": round(v, 1),
                   "despesa_total_milhoes": round(d, 1), "razao_cpgf_pct": round(100 * c / d, 4), "razao_viagens_pct": round(100 * v / d, 4),
                   "razao_total_pct": round(100 * (c + v) / d, 4), "nota": "só cartões (viagens sem cobertura)" if so_cartoes else ""})
(AQUI / "resultado").mkdir(exist_ok=True)
with open(AQUI / "resultado/peso-por-ano.csv", "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(linhas[0])); w.writeheader(); w.writerows(linhas)
por = defaultdict(lambda: [0.0, 0.0, 0.0, 0])
for L in linhas:
    if L["nota"]:  # Anexo A2 §B.1: ano só com cartões fica fora da razão por governo
        continue
    p = por[L["governo"]]; p[0] += L["cpgf_milhoes"]; p[1] += L["viagens_milhoes"]; p[2] += L["despesa_total_milhoes"]; p[3] += L["meses_cobertos"]
md = ["# Peso da despesa de custeio (EMENDA-15, Anexos A e A2)", "", "Razão = (cartões + viagens) / despesa total do Governo Central, valores correntes. Sem desfecho, sem causa, sem comparação de mérito.", "",
      "| Ano | Governo | Meses | Cartões (R$ mi) | Viagens (R$ mi) | Despesa total (R$ mi) | Razão total | Nota |", "|---|---|---|---|---|---|---|---|"]
md += [f"| {L['ano']} | {L['governo']} | {L['meses_cobertos']} | {L['cpgf_milhoes']:,.1f} | {L['viagens_milhoes']:,.1f} | {L['despesa_total_milhoes']:,.0f} | {L['razao_total_pct']:.4f}% | {L['nota']} |" for L in linhas]
md += ["", "## Por governo (soma dos meses cobertos; só anos com cartões e viagens entram na razão total)", "", "| Governo | Meses | Razão total |", "|---|---|---|"]
for g, p in por.items():
    md.append(f"| {g} | {p[3]} | {100*(p[0]+p[1])/p[2]:.4f}% |")
md += ["", f"Linhas sem valor numérico legível: CPGF {sum(cpgf_ruim.values())}; Viagens {sum(via_ruim.values())} (não imputadas).", f"Último mês de viagens em 2026: {ult_via}."]
(AQUI / "resultado/RESULTADO.md").write_text("\n".join(md) + "\n")
print("\n".join(md))
