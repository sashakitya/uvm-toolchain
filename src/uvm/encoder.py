"""Перевод команд из внутреннего представления в машинный код."""
from typing import List

from uvm.spec import COMMANDS, Instruction

# Этап 2: модуль создан.

BYTE_ORDER = "little"  # младший байт идёт первым, как в тестах спецификации


def encode(instruction: Instruction) -> bytes:
    """Склеивает поля команды в одно число и раскладывает его по байтам."""
    spec = COMMANDS[instruction.name]
    word = 0
    for field in spec.fields:
        word |= instruction.fields[field.name] << field.shift
    return word.to_bytes(spec.size, BYTE_ORDER)


def encode_program(program: List[Instruction]) -> List[bytes]:
    """Переводит все команды программы; одна команда это один кусок байт."""
    return [encode(instruction) for instruction in program]
