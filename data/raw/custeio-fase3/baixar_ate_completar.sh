#!/bin/bash
# EMENDA-15 §C: repete baixar.py (idempotente) a cada 30 min até CPGF 2013-01..2026-08 (164) e Viagens 2011..2026 (16) completos.
# O portal bloqueia (HTTP 405) por janela de tempo; esperar é a resposta, nunca contornar.
cd "$(dirname "$0")"
for i in $(seq 1 24); do
  python3 baixar.py >> baixar_laco.log 2>&1
  c=$(ls bruto/cpgf 2>/dev/null | wc -l); v=$(ls bruto/viagens 2>/dev/null | wc -l)
  echo "$(date +%H:%M) cpgf=$c/164 viagens=$v/16" >> baixar_laco.log
  [ "$c" -ge 164 ] && [ "$v" -ge 16 ] && echo COMPLETO >> baixar_laco.log && exit 0
  sleep 1800
done
