"""EMENDA-15 §C: baixa CPGF (mensal, 2013-01 a 2026-08) e Viagens (anual, 2011 a 2026) do Portal da Transparência.

Cada arquivo entra na cadeia de hash `manifest.jsonl` desta pasta. Aquisição COM rede: não rode por acaso.
Idempotente: pula o que já está em bruto/.
"""

import sys
import time
from pathlib import Path

sys.path.insert(0, "/Users/ulissesflores/Developer/brazil-governments-factcheck/code")
from govfc.chain import baixar  # noqa: E402

AQUI = Path(__file__).resolve().parent
B = "https://portaldatransparencia.gov.br/download-de-dados"
alvos = [(f"{B}/cpgf/{a}{m:02d}", f"bruto/cpgf/{a}{m:02d}.zip", f"CPGF {a}-{m:02d}")
         for a in range(2013, 2027) for m in range(1, 13) if (a, m) <= (2026, 8)]
alvos += [(f"{B}/viagens/{a}", f"bruto/viagens/{a}.zip", f"Viagens a serviço {a}") for a in range(2011, 2027)]
seguidas = 0
for url, destino, nota in alvos:
    if (AQUI / destino).exists():
        continue
    try:
        baixar(AQUI, url, destino, nota=nota + " (EMENDA-15 §C)")
        print("ok", destino, flush=True)
        seguidas = 0
        time.sleep(12)  # o portal bloqueou (HTTP 405) com pausa de 0 s e de 4 s em 2026-10-29
    except SystemExit as e:
        seguidas += 1
        print("FALHOU", destino, e, flush=True)
        if seguidas >= 3:
            sys.exit("3 falhas seguidas: o portal provavelmente bloqueou; espere e rode de novo")
