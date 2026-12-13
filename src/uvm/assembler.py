"""Ассемблер УВМ: разбор текста программы во внутреннее представление.

Язык "алгебраический": команды записываются как в языках высокого уровня.

    push(110)            загрузка константы
    push(mem[725])       чтение из памяти
    mem[pop()] = pop()   запись в память
    mem[957] = ~pop()    побитовое "не"
"""
import re
from typing import List, Optional

from uvm.spec import COMMANDS, Instruction

# Этап 1: модуль создан.

# Число: десятичное или шестнадцатеричное (0x...)
NUMBER = r"(0[xX][0-9a-fA-F]+|[0-9]+)"
HEX_PREFIX = "0x"
HEX_BASE = 16

# Каждый шаблон соответствует одной команде; пробелы внутри не важны
PATTERNS = (
    ("LOAD_CONST", re.compile(r"push\(\s*" + NUMBER + r"\s*\)")),
    ("READ", re.compile(r"push\(\s*mem\[\s*" + NUMBER + r"\s*\]\s*\)")),
    ("WRITE", re.compile(r"mem\[\s*pop\(\s*\)\s*\]\s*=\s*pop\(\s*\)")),
    ("NOT", re.compile(r"mem\[\s*" + NUMBER + r"\s*\]\s*=\s*~\s*pop\(\s*\)")),
)


class AssemblerError(Exception):
    """Ошибка в тексте программы на языке ассемблера."""


def parse_number(text: str) -> int:
    """Переводит запись числа (десятичную или 0x...) в целое число."""
    if text.lower().startswith(HEX_PREFIX):
        return int(text, HEX_BASE)
    return int(text)


def strip_comment(line: str) -> str:
    """Отрезает комментарий (всё после #) и пробелы по краям строки."""
    return line.split("#", 1)[0].strip()


def build_instruction(
    name: str, operands: List[int], line_no: int
) -> Instruction:
    """Собирает команду: проверяет, что операнды влезают в свои поля."""
    spec = COMMANDS[name]
    fields = {spec.fields[0].name: spec.opcode}
    for field, value in zip(spec.operand_fields, operands):
        if not field.contains(value):
            raise AssemblerError(
                f"строка {line_no}: число {value} не помещается в поле "
                f"{field.name} ({field.width} бит, максимум "
                f"{field.max_value})"
            )
        fields[field.name] = value
    return Instruction(name, fields)


def parse_line(line: str, line_no: int) -> Optional[Instruction]:
    """Разбирает одну строку; для пустой строки и комментария даёт None."""
    text = strip_comment(line)
    if not text:
        return None
    for name, pattern in PATTERNS:
        match = pattern.fullmatch(text)
        if match:
            operands = [parse_number(group) for group in match.groups()]
            return build_instruction(name, operands, line_no)
    raise AssemblerError(f"строка {line_no}: неизвестная команда: {text}")


def assemble(source: str) -> List[Instruction]:
    """Переводит текст программы в список команд внутреннего вида."""
    program = []
    for line_no, line in enumerate(source.splitlines(), start=1):
        instruction = parse_line(line, line_no)
        if instruction is not None:
            program.append(instruction)
    return program
