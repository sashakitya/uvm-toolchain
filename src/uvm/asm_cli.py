"""Консольное приложение ассемблера УВМ."""
import argparse
import sys
from typing import List, Optional

from uvm.assembler import AssemblerError, assemble
from uvm.encoder import encode_program

# Этап 1: модуль создан.
# Этап 2: вывод полей (format_fields) заменён выводом байтов, результат
# записывается в двоичный файл, печатается его размер.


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
        help="режим тестирования: вывести байты каждой команды",
    )
    return parser


def format_bytes(chunk: bytes) -> str:
    """Записывает байты команды как '0xE0, 0x06, 0x00', как в спецификации."""
    return ", ".join(f"0x{byte:02X}" for byte in chunk)


def main(argv: Optional[List[str]] = None) -> int:
    """Точка входа: ассемблирует программу и пишет двоичный файл."""
    args = build_parser().parse_args(argv)
    try:
        with open(args.source, encoding="utf-8") as handle:
            chunks = encode_program(assemble(handle.read()))
        binary = b"".join(chunks)
        with open(args.output, "wb") as handle:  # Этап 2: запись файла
            handle.write(binary)
    except (OSError, AssemblerError) as error:
        print(f"Ошибка: {error}", file=sys.stderr)
        return 1
    if args.test:
        for chunk in chunks:
            print(format_bytes(chunk))
    print(f"Размер двоичного файла: {len(binary)} байт")  # Этап 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
