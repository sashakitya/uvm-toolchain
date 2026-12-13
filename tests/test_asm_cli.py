"""Тесты консольного ассемблера: режим тестирования и ошибки."""
import os
import unittest
from typing import Tuple

from helpers import run_cli, temp_dir
from uvm.asm_cli import main

# Этап 1: файл создан. Проверяем вывод полей в режиме тестирования.

SPEC_PROGRAM = (
    "push(110)\n"
    "push(mem[725])\n"
    "mem[pop()] = pop()\n"
    "mem[957] = ~pop()\n"
)
# Строки из спецификации: те же поля, что в тестах УВМ
EXPECTED_FIELDS = ["A=0, B=110", "A=3, B=725", "A=9", "A=12, B=957"]


class AsmCliTest(unittest.TestCase):
    """Запуск ассемблера как консольной программы."""

    def make_files(self) -> Tuple[str, str]:
        """Пишет программу из спецификации, возвращает пути входа и выхода."""
        folder = temp_dir(self)
        source = os.path.join(folder, "prog.asm")
        with open(source, "w", encoding="utf-8") as handle:
            handle.write(SPEC_PROGRAM)
        return source, os.path.join(folder, "prog.bin")

    def test_test_mode_prints_fields(self) -> None:
        """В режиме --test печатаются поля и значения как в спецификации."""
        source, output = self.make_files()
        code, out, _ = run_cli(main, [source, output, "--test"])
        self.assertEqual(code, 0)
        self.assertEqual(out.splitlines()[:4], EXPECTED_FIELDS)

    def test_without_test_mode_no_fields(self) -> None:
        """Без --test поля не печатаются, только число команд."""
        source, output = self.make_files()
        code, out, _ = run_cli(main, [source, output])
        self.assertEqual(code, 0)
        self.assertEqual(out.strip(), "Ассемблировано команд: 4")

    def test_missing_source(self) -> None:
        """Нет исходного файла: код выхода 1 и сообщение об ошибке."""
        _, output = self.make_files()
        code, _, err = run_cli(main, ["no_such_file.asm", output])
        self.assertEqual(code, 1)
        self.assertIn("Ошибка", err)


if __name__ == "__main__":
    unittest.main()
