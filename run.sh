#!/usr/bin/env bash
# Скрипт запуска проекта.
#   ./run.sh asm <программа.asm> <результат.bin> [--test]   ассемблер
#   ./run.sh vm <программа.bin> <дамп.csv> --range <от> <до>  интерпретатор
#   ./run.sh test                                           все тесты
set -euo pipefail

ROOT="$(cd "$(dirname "$0")" && pwd)"
export PYTHONPATH="$ROOT/src${PYTHONPATH:+:$PYTHONPATH}"
export PYTHONDONTWRITEBYTECODE=1  # не создавать папки __pycache__

command="${1:-}"
[ "$#" -gt 0 ] && shift

case "$command" in
  asm)  exec python3 -m uvm.asm_cli "$@" ;;
  vm)   exec python3 -m uvm.vm_cli "$@" ;;
  test) exec python3 -m unittest discover -s "$ROOT/tests" -v ;;
  *)    sed -n '2,5p' "$0"; exit 1 ;;
esac
