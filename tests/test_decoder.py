"""Тесты декодера: байты из спецификации превращаются в поля команд."""
import unittest

from uvm.decoder import DecodeError, decode

# Этап 3: файл создан.

# Байты и поля из тестов спецификации варианта 21
SPEC_DECODE = (
    (bytes([0xE0, 0x06, 0x00]), "LOAD_CONST", {"A": 0, "B": 110}),
    (bytes([0x53, 0x2D, 0x00]), "READ", {"A": 3, "B": 725}),
    (bytes([0x09]), "WRITE", {"A": 9}),
    (bytes([0xDC, 0x3B, 0x00]), "NOT", {"A": 12, "B": 957}),
)


class DecodeTest(unittest.TestCase):
    """Перевод машинного кода во внутреннее представление."""

    def test_spec_bytes(self) -> None:
        """Каждая последовательность из спецификации даёт свои поля."""
        for code, name, fields in SPEC_DECODE:
            with self.subTest(name=name):
                instruction = decode(code, 0)
                self.assertEqual(instruction.name, name)
                self.assertEqual(instruction.fields, fields)

    def test_offset(self) -> None:
        """Команда читается с указанного смещения, а не с начала."""
        code = bytes([0x09, 0x53, 0x2D, 0x00])
        self.assertEqual(decode(code, 1).fields, {"A": 3, "B": 725})

    def test_unknown_opcode(self) -> None:
        """Неизвестный код операции даёт ошибку."""
        with self.assertRaises(DecodeError):
            decode(bytes([0x01]), 0)

    def test_truncated_command(self) -> None:
        """Обрыв команды посередине даёт ошибку."""
        with self.assertRaises(DecodeError):
            decode(bytes([0xE0, 0x06]), 0)


if __name__ == "__main__":
    unittest.main()
