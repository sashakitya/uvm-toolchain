"""Тесты кодирования команд в байты по тестам из спецификации УВМ."""
import unittest

from uvm.assembler import assemble
from uvm.encoder import encode, encode_program
from uvm.spec import Instruction

# Этап 2: файл создан.

# Команда и байты из спецификации варианта 21
SPEC_BYTES = (
    ("push(110)", bytes([0xE0, 0x06, 0x00])),
    ("push(mem[725])", bytes([0x53, 0x2D, 0x00])),
    ("mem[pop()] = pop()", bytes([0x09])),
    ("mem[957] = ~pop()", bytes([0xDC, 0x3B, 0x00])),
)


class EncodeTest(unittest.TestCase):
    """Перевод внутреннего представления в машинный код."""

    def test_spec_bytes(self) -> None:
        """Каждая команда из спецификации даёт ожидаемые байты."""
        for text, expected in SPEC_BYTES:
            with self.subTest(command=text):
                self.assertEqual(encode(assemble(text)[0]), expected)

    def test_command_sizes(self) -> None:
        """Размеры команд: 3, 3, 1 и 3 байта."""
        sizes = [len(expected) for _, expected in SPEC_BYTES]
        self.assertEqual(sizes, [3, 3, 1, 3])

    def test_encode_from_fields(self) -> None:
        """Кодирование работает и для команды, собранной вручную."""
        instruction = Instruction("LOAD_CONST", {"A": 0, "B": 110})
        self.assertEqual(encode(instruction), bytes([0xE0, 0x06, 0x00]))

    def test_encode_program(self) -> None:
        """Программа даёт список кусков байт, по куску на команду."""
        text = "\n".join(case[0] for case in SPEC_BYTES)
        chunks = encode_program(assemble(text))
        self.assertEqual(chunks, [case[1] for case in SPEC_BYTES])

    def test_max_values(self) -> None:
        """Наибольшие значения полей не выходят за размер команды."""
        self.assertEqual(len(encode(assemble("push(16383)")[0])), 3)
        self.assertEqual(len(encode(assemble("push(mem[8191])")[0])), 3)


if __name__ == "__main__":
    unittest.main()
