"""Консольное приложение интерпретатора УВМ."""
import argparse
import csv
import sys
from typing import List, Optional, Tuple

from uvm.decoder import DecodeError
from uvm.machine import Machine, VmError

# Этап 3: модуль создан.

CSV_HEADER = ("address", "value")


def build_parser() -> argparse.ArgumentParser:
    """Описывает аргументы командной строки."""
    parser = argparse.ArgumentParser(
        prog="vm", description="Интерпретатор УВМ (вариант 21)"
    )
    parser.add_argument("binary", help="путь к двоичному файлу программы")
    parser.add_argument("dump", help="путь к CSV-файлу для дампа памяти")
    parser.add_argument(
        "--range",
        nargs=2,
        type=int,
        required=True,
        metavar=("FIRST", "LAST"),
        help="диапазон адресов для дампа, границы входят в диапазон",
    )
    return parser


def write_dump(path: str, rows: List[Tuple[int, int]]) -> None:
    """Сохраняет пары (адрес, значение) в CSV-файл."""
    with open(path, "w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle, lineterminator="\n")
        writer.writerow(CSV_HEADER)
        writer.writerows(rows)


def main(argv: Optional[List[str]] = None) -> int:
    """Точка входа: выполняет программу и сохраняет дамп памяти."""
    args = build_parser().parse_args(argv)
    first, last = args.range
    try:
        with open(args.binary, "rb") as handle:
            machine = Machine(handle.read())
        machine.run()
        write_dump(args.dump, machine.dump_range(first, last))
    except (OSError, VmError, DecodeError) as error:
        print(f"Ошибка: {error}", file=sys.stderr)
        return 1
    print(f"Дамп адресов {first}..{last} сохранён в {args.dump}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
