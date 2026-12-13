"""Тесты консольного интерпретатора: дамп памяти в формате CSV."""
import csv
import os
import unittest
from typing import List, Tuple

from helpers import EXAMPLES, run_cli, temp_dir
from uvm.asm_cli import main as asm_main
from uvm.vm_cli import main as vm_main

# Этап 3: файл создан.

COPY_ASM = str(EXAMPLES / "copy_array.asm")


class VmCliTest(unittest.TestCase):
    """Ассемблер и интерпретатор вместе, как их запускает студент."""

    def prepare(self) -> Tuple[str, str]:
        """Ассемблирует copy_array.asm, даёт пути двоичного файла и дампа."""
        folder = temp_dir(self)
        binary = os.path.join(folder, "copy.bin")
        run_cli(asm_main, [COPY_ASM, binary])
        return binary, os.path.join(folder, "dump.csv")

    def read_dump(self, dump: str) -> List[List[str]]:
        """Читает CSV-дамп и возвращает список строк."""
        with open(dump, encoding="utf-8", newline="") as handle:
            return list(csv.reader(handle))

    def test_dump_of_copy(self) -> None:
        """Дамп адресов 200..204 содержит скопированный массив."""
        binary, dump = self.prepare()
        args = [binary, dump, "--range", "200", "204"]
        code, out, _ = run_cli(vm_main, args)
        self.assertEqual(code, 0)
        self.assertIn("200..204", out)
        expected = [["address", "value"]] + [
            [str(200 + i), str(11 * (i + 1))] for i in range(5)
        ]
        self.assertEqual(self.read_dump(dump), expected)

    def test_bad_range(self) -> None:
        """Диапазон вне памяти: код выхода 1, сообщение об ошибке."""
        binary, dump = self.prepare()
        args = [binary, dump, "--range", "5", "99999"]
        code, _, err = run_cli(vm_main, args)
        self.assertEqual(code, 1)
        self.assertIn("диапазон", err)

    def test_missing_binary(self) -> None:
        """Нет двоичного файла: код выхода 1."""
        _, dump = self.prepare()
        args = ["nothing.bin", dump, "--range", "0", "1"]
        code, _, err = run_cli(vm_main, args)
        self.assertEqual(code, 1)
        self.assertIn("Ошибка", err)


if __name__ == "__main__":
    unittest.main()
