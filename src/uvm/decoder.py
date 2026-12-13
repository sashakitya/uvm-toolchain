"""Перевод машинного кода обратно во внутреннее представление."""
from uvm.spec import FIELD_A, SPEC_BY_OPCODE, Instruction

# Этап 3: модуль создан, он нужен интерпретатору.

BYTE_ORDER = "little"


class DecodeError(Exception):
    """Ошибка разбора машинного кода."""


def decode(code: bytes, offset: int) -> Instruction:
    """Читает из кода одну команду, которая начинается с байта offset."""
    opcode = code[offset] & FIELD_A.max_value
    spec = SPEC_BY_OPCODE.get(opcode)
    if spec is None:
        raise DecodeError(
            f"неизвестный код операции {opcode} по смещению {offset}"
        )
    chunk = code[offset:offset + spec.size]
    if len(chunk) != spec.size:
        raise DecodeError(
            f"команда {spec.name} по смещению {offset} оборвана: "
            f"нужно {spec.size} байт, есть {len(chunk)}"
        )
    word = int.from_bytes(chunk, BYTE_ORDER)
    fields = {f.name: (word >> f.shift) & f.max_value for f in spec.fields}
    return Instruction(spec.name, fields)
