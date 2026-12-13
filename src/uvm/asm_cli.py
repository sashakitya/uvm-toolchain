"""Консольное приложение ассемблера УВМ."""
import argparse
import sys
from typing import List, Optional

from uvm.assembler import AssemblerError, assemble
from uvm.spec import Instruction

# Этап 1: модуль создан. Файл результата пока только принимается,
# записывать в него начнём на этапе 2.


def build_parser() -> argparse.ArgumentParser:
    """Описывает аргументы командной строки."""
    parser = argparse.ArgumentParser(
        prog="asm", description="Ассемблер УВМ (вариант 21)"
    )
    parser.add_argument("source", help="путь к файлу с текстом программы")
    parser.add_argument("output", help="путь к двоичному файлу-результату")
    parser.add_argument(
        "--test",
        action="store_true",
        help="режим тестирования: вывести поля и значения команд",
    )
    return parser


def format_fields(instruction: Instruction) -> str:
    """Записывает поля команды в виде 'A=0, B=110', как в спецификации."""
    return ", ".join(f"{k}={v}" for k, v in instruction.fields.items())


def main(argv: Optional[List[str]] = None) -> int:
    """Точка входа: читает программу, ассемблирует, печатает результат."""
    args = build_parser().parse_args(argv)
    try:
        with open(args.source, encoding="utf-8") as handle:
            program = assemble(handle.read())
    except (OSError, AssemblerError) as error:
        print(f"Ошибка: {error}", file=sys.stderr)
        return 1
    if args.test:
        for instruction in program:
            print(format_fields(instruction))
    print(f"Ассемблировано команд: {len(program)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
