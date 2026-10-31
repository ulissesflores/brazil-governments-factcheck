"""EMENDA-15 Anexo A4: totais por mandato presidencial a partir das linhas anuais já calculadas (peso-por-ano.csv e real-por-ano.csv)."""

import csv
from pathlib import Path

AQUI = Path(__file__).resolve().parent
nom = {int(r["ano"]): r for r in csv.DictReader(open(AQUI / "resultado/peso-por-ano.csv"))}
rea = {int(r["ano"]): r for r in csv.DictReader(open(AQUI / "resultado/real-por-ano.csv"))}
MAND = [("Dilma 1 (2011-2014), PARCIAL: só 2014 tem cartões e viagens", [2014], 48),
        ("Dilma 2/Temer (2015-2018)", [2015, 2016, 2017, 2018], 48),
        ("Bolsonaro (2019-2022)", [2019, 2020, 2021, 2022], 48),
        ("Lula 3 (2023-2026), EM ANDAMENTO: dados até julho de 2026", [2023, 2024, 2025, 2026], 48)]
linhas = []
for nome, anos, alvo in MAND:
    meses = sum(int(nom[a]["meses_cobertos"]) for a in anos)
    cart = sum(float(rea[a]["cartoes_R$bi"]) for a in anos)
    viag = sum(float(rea[a]["viagens_R$bi"]) for a in anos)
    desp = sum(float(rea[a]["despesa_total_R$bi"]) for a in anos)
    nc = sum(float(nom[a]["cpgf_milhoes"]) + float(nom[a]["viagens_milhoes"]) for a in anos)
    nd = sum(float(nom[a]["despesa_total_milhoes"]) for a in anos)
    linhas.append({"mandato": nome, "meses_cobertos": meses, "meses_do_mandato": alvo, "cartoes_R$bi": round(cart, 2), "viagens_R$bi": round(viag, 2),
                   "custeio_R$bi": round(cart + viag, 2), "custeio_medio_mes_R$mi": round(1000 * (cart + viag) / meses, 1),
                   "despesa_total_R$bi": round(desp, 0), "razao_pct": round(100 * nc / nd, 4)})
with open(AQUI / "resultado/por-mandato.csv", "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(linhas[0])); w.writeheader(); w.writerows(linhas)
md = ["# Custeio (cartões + viagens) por mandato presidencial (EMENDA-15, Anexo A4)", "",
      "Valores em R$ de setembro de 2026 (IPCA). Razão = custeio / despesa total do Governo Central (valores nominais). Sem comparar mandatos como mérito; mandato incompleto não se completa nem se projeta. FHC e Lula 1-2: sem dado de cartões e viagens.", "",
      "| Mandato | Meses cobertos | Cartões (R$ bi) | Viagens (R$ bi) | Custeio total (R$ bi) | Média por mês (R$ mi) | Despesa total (R$ bi) | Razão |", "|---|---|---|---|---|---|---|---|"]
for L in linhas:
    md.append(f"| {L['mandato']} | {L['meses_cobertos']} de {L['meses_do_mandato']} | {L['cartoes_R$bi']:.2f} | {L['viagens_R$bi']:.2f} | {L['custeio_R$bi']:.2f} | {L['custeio_medio_mes_R$mi']:.0f} | {L['despesa_total_R$bi']:,.0f} | {L['razao_pct']:.4f}% |")
(AQUI / "resultado/POR-MANDATO.md").write_text("\n".join(md) + "\n")
print("\n".join(md))
