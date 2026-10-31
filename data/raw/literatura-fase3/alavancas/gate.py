"""EMENDA-14 §F: gate do mapa de alavancas. Por linha com norma: arquivo existe, citação é substring (espaços normalizados), link responde 200."""

import csv
import re
import subprocess
from pathlib import Path

AQUI = Path(__file__).resolve().parent
norm = lambda s: re.sub(r"\s+", " ", s).strip()  # noqa: E731
rows = list(csv.DictReader(open(AQUI / "alavancas.csv")))
saida, ok, falha = [], 0, 0
for r in rows:
    sem = r["ato_ou_norma"] in ("sem base verificada", "sem decisor nacional")
    status = "ok"
    if not sem:
        arq = AQUI / r["arquivo_fonte"] if r["arquivo_fonte"] else None
        if not arq or not arq.exists():
            status = "arquivo ausente"
        elif norm(r["citacao_literal"]) not in norm(arq.read_text()):
            status = "citação não é substring"
        else:
            code = subprocess.run(["curl", "-s", "-A", "Mozilla/5.0 Chrome/120", "-o", "/dev/null", "-w", "%{http_code}", "-L", "-m", "30", "-r", "0-99", r["link"]],
                                  capture_output=True, text=True).stdout.strip()
            if code not in ("200", "206"):
                status = f"link HTTP {code}"
    ok += status == "ok"; falha += status != "ok"
    saida.append({**r, "gate": status})
with open(AQUI / "alavancas-gate.csv", "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(saida[0].keys())); w.writeheader(); w.writerows(saida)
print(f"{len(rows)} linhas: {ok} ok, {falha} com falha")
for s in saida:
    if s["gate"] != "ok": print(" ", s["episodio"], s["ato_ou_norma"][:50], "->", s["gate"])
