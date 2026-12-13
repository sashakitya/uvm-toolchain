"""Описание команд УВМ (вариант 21).

Здесь собрано всё, что известно из спецификации про формат команд:
коды операций, размеры команд, положение и ширина полей.
"""
from dataclasses import dataclass
from typing import Dict, Tuple

# Этап 1: модуль создан, в нём лежит таблица команд всех этапов.

OPCODE_WIDTH = 4      # поле A: биты 0-3 у каждой команды
OPERAND_SHIFT = 4     # поле B всегда начинается с бита 4
CONST_WIDTH = 14      # поле B команды загрузки константы: биты 4-17
ADDRESS_WIDTH = 13    # поле B команд чтения и "не": биты 4-16

OP_LOAD_CONST = 0
OP_READ = 3
OP_WRITE = 9
OP_NOT = 12


@dataclass(frozen=True)
class Field:
    """Поле команды: имя, номер младшего бита и ширина в битах."""

    name: str
    shift: int
    width: int

    @property
    def max_value(self) -> int:
        """Наибольшее число, которое помещается в поле."""
        return (1 << self.width) - 1

    def contains(self, value: int) -> bool:
        """Проверяет, что значение помещается в поле."""
        return value in range(self.max_value + 1)


@dataclass(frozen=True)
class CommandSpec:
    """Описание команды: имя, код операции, размер в байтах и поля."""

    name: str
    opcode: int
    size: int
    fields: Tuple[Field, ...]

    @property
    def operand_fields(self) -> Tuple[Field, ...]:
        """Поля с операндами, то есть все поля кроме кода операции A."""
        return self.fields[1:]


@dataclass
class Instruction:
    """Команда во внутреннем представлении: имя и значения полей."""

    name: str
    fields: Dict[str, int]


FIELD_A = Field("A", 0, OPCODE_WIDTH)
FIELD_CONST = Field("B", OPERAND_SHIFT, CONST_WIDTH)
FIELD_ADDRESS = Field("B", OPERAND_SHIFT, ADDRESS_WIDTH)

COMMAND_LIST = (
    CommandSpec("LOAD_CONST", OP_LOAD_CONST, 3, (FIELD_A, FIELD_CONST)),
    CommandSpec("READ", OP_READ, 3, (FIELD_A, FIELD_ADDRESS)),
    CommandSpec("WRITE", OP_WRITE, 1, (FIELD_A,)),
    CommandSpec("NOT", OP_NOT, 3, (FIELD_A, FIELD_ADDRESS)),
)

# Таблицы для быстрого поиска: по имени (ассемблер) и по коду (интерпретатор)
COMMANDS: Dict[str, CommandSpec] = {c.name: c for c in COMMAND_LIST}
SPEC_BY_OPCODE: Dict[int, CommandSpec] = {c.opcode: c for c in COMMAND_LIST}
