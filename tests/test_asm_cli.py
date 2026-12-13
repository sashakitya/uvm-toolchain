"""Тесты консольного ассемблера: байты, двоичный файл и его размер."""
import os
import unittest
from pathlib import Path

from helpers import run_cli, temp_dir
from uvm.asm_cli import main

# Этап 1: файл создан.
# Этап 2: вместо полей проверяются байты, файл результата и его размер,
# программа берётся из examples/spec_tests.asm.

EXAMPLES = Path(__file__).resolve().parents[1] / "examples"
SPEC_ASM = str(EXAMPLES / "spec_tests.asm")
EXPECTED_LINES = [
    "0xE0, 0x06, 0x00",
    "0x53, 0x2D, 0x00",
    "0x09",
    "0xDC, 0x3B, 0x00",
]
EXPECTED_BINARY = bytes(
    [0xE0, 0x06, 0x00, 0x53, 0x2D, 0x00, 0x09, 0xDC, 0x3B, 0x00]
)


class AsmCliTest(unittest.TestCase):
    """Запуск ассемблера как консольной программы."""

    def make_output(self) -> str:
        """Возвращает путь для двоичного файла во временной папке."""
        return os.path.join(temp_dir(self), "prog.bin")

    def test_test_mode_prints_bytes(self) -> None:
        """В режиме --test печатаются байты команд как в спецификации."""
        output = self.make_output()
        code, out, _ = run_cli(main, [SPEC_ASM, output, "--test"])
        self.assertEqual(code, 0)
        self.assertEqual(out.splitlines()[:4], EXPECTED_LINES)

    def test_binary_file(self) -> None:
        """Файл результата состоит из всех тестовых последовательностей."""
        output = self.make_output()
        run_cli(main, [SPEC_ASM, output])
        with open(output, "rb") as handle:
            self.assertEqual(handle.read(), EXPECTED_BINARY)

    def test_size_is_printed(self) -> None:
        """Размер двоичного файла в байтах выводится на экран."""
        output = self.make_output()
        _, out, _ = run_cli(main, [SPEC_ASM, output])
        self.assertEqual(out.strip(), "Размер двоичного файла: 10 байт")

    def test_without_test_mode_no_bytes(self) -> None:
        """Без --test байты команд не печатаются."""
        output = self.make_output()
        _, out, _ = run_cli(main, [SPEC_ASM, output])
        self.assertEqual(len(out.splitlines()), 1)

    def test_missing_source(self) -> None:
        """Нет исходного файла: код выхода 1 и сообщение об ошибке."""
        output = self.make_output()
        code, _, err = run_cli(main, ["no_such_file.asm", output])
        self.assertEqual(code, 1)
        self.assertIn("Ошибка", err)

    def test_bad_program(self) -> None:
        """Ошибка в программе: код выхода 1, файл результата не создан."""
        output = self.make_output()
        bad = os.path.join(os.path.dirname(output), "bad.asm")
        with open(bad, "w", encoding="utf-8") as handle:
            handle.write("jump(1)\n")
        code, _, err = run_cli(main, [bad, output])
        self.assertEqual(code, 1)
        self.assertIn("строка 1", err)
        self.assertFalse(os.path.exists(output))


if __name__ == "__main__":
    unittest.main()
