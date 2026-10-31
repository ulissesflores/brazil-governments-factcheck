"""EMENDA-15 Anexo C: igual a ler.py sobre a busca exploratória pós-hoc (entrada3/ -> saida3-<leitor>/). Roda UM leitor (grok|gemini) sobre os estudos de entrada/, com o prompt selado.

Um estudo por chamada; o leitor não vê a saída do outro. Gate de literalidade: frase_literal tem de
ser substring do resumo; senão uma nova chamada (uma só) e, falhando, a linha fica `invalida`.
Uso: python3 ler.py <grok|gemini> [chave ...]
"""

import json
import re
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

AQUI = Path(__file__).resolve().parent
PROMPT = (AQUI.parent.parent / "preregistro/PROMPT-CODIFICADOR-EMENDA-14.md").read_text()
CMD = {
    "grok": lambda p: ["/Users/ulissesflores/.grok/bin/grok", "-p", p, "--always-approve"],
    "gemini": lambda p: ["/Users/ulissesflores/.local/bin/agy", "-p", p, "--model", "gemini-4-argon-high"],
}
NIVEIS = {"1", "2", "3", "4", "I"}
DIRS = {"melhora", "piora", "nulo", "misto", "nao_aplicavel"}


def chamar(leitor, entrada):
    r = subprocess.run(CMD[leitor](PROMPT + entrada), capture_output=True, text=True, timeout=420, stdin=subprocess.DEVNULL)
    return r.stdout


def extrair_json(txt):
    for m in re.finditer(r"\{.*\}", txt, re.S):
        try:
            return json.loads(m.group(0))
        except json.JSONDecodeError:
            continue
    return None


def valido(d, resumo):
    if not d or str(d.get("nivel")) not in NIVEIS or d.get("direcao") not in DIRS:
        return "campo fora do vocabulário"
    f = d.get("frase_literal", "")
    if f and f not in resumo:
        return "frase_literal não é substring do resumo"
    if not f and str(d["nivel"]) != "I":
        return "sem frase_literal e nível diferente de I"
    return None


def um(leitor, chave):
    saida = AQUI / f"saida3-{leitor}" / f"{chave}.json"
    if saida.exists():
        return chave, "ja"
    entrada = (AQUI / "entrada3" / f"{chave}.txt").read_text()
    resumo = entrada.split("resumo (", 1)[1].split("): ", 1)[1]
    motivo, bruto, d = "", "", None
    for tentativa in (1, 2):
        try:
            bruto = chamar(leitor, entrada)
        except subprocess.TimeoutExpired:
            motivo = "timeout"
            continue
        d = extrair_json(bruto)
        motivo = valido(d, resumo) or ""
        if not motivo:
            break
    saida.write_text(json.dumps({"chave": chave, "leitor": leitor, "valido": not motivo, "motivo": motivo,
                                 "resposta": d, "bruto": bruto}, ensure_ascii=False, indent=1))
    return chave, "ok" if not motivo else "invalida: " + motivo


if __name__ == "__main__":
    leitor = sys.argv[1]
    chaves = sys.argv[2:] or sorted(p.stem for p in (AQUI / "entrada3").glob("*.txt"))
    (AQUI / f"saida3-{leitor}").mkdir(exist_ok=True)
    with ThreadPoolExecutor(max_workers=3) as ex:
        for chave, st in ex.map(lambda c: um(leitor, c), chaves):
            print(chave, st, flush=True)
