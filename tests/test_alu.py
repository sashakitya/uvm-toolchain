"""Тесты АЛУ: побитовое "не" с сохранением результата в память."""
import csv
import os
import unittest

from helpers import EXAMPLES, build_binary, run_cli, temp_dir
from uvm.asm_cli import main as asm_main
from uvm.machine import WORD_MASK, Machine
from uvm.vm_cli import main as vm_main

# Этап 4: файл создан.

NOT_ASM = str(EXAMPLES / "not_demo.asm")


def run_text(text: str) -> Machine:
    """Ассемблирует программу, выполняет её и возвращает машину."""
    machine = Machine(build_binary(text))
    machine.run()
    return machine


class BitwiseNotTest(unittest.TestCase):
    """Команда mem[B] = ~pop()."""

    def test_not_of_zero(self) -> None:
        """Инверсия нуля даёт все единицы слова."""
        machine = run_text("push(0)\nmem[957] = ~pop()")
        self.assertEqual(machine.memory[957], WORD_MASK)

    def test_not_of_value(self) -> None:
        """Инверсия 110 в 32 битах равна 4294967185."""
        machine = run_text("push(110)\nmem[3] = ~pop()")
        self.assertEqual(machine.memory[3], 4294967185)

    def test_double_not(self) -> None:
        """Двойная инверсия возвращает исходное число."""
        text = "push(110)\nmem[3] = ~pop()\npush(mem[3])\nmem[4] = ~pop()"
        self.assertEqual(run_text(text).memory[4], 110)

    def test_stack_is_consumed(self) -> None:
        """Операнд снимается со стека, результат на стек не кладётся."""
        machine = run_text("push(5)\npush(6)\nmem[8] = ~pop()")
        self.assertEqual(machine.stack, [5])


class NotDemoTest(unittest.TestCase):
    """Тестовая программа examples/not_demo.asm целиком."""

    def test_demo_dump(self) -> None:
        """В дампе 10..12 исходные числа, 20..22 их инверсия, 30 ноль."""
        folder = temp_dir(self)
        binary = os.path.join(folder, "not.bin")
        dump = os.path.join(folder, "dump.csv")
        run_cli(asm_main, [NOT_ASM, binary])
        code, _, _ = run_cli(vm_main, [binary, dump, "--range", "10", "30"])
        with open(dump, encoding="utf-8", newline="") as handle:
            table = list(csv.reader(handle))[1:]
        rows = {int(address): int(value) for address, value in table}
        self.assertEqual(code, 0)
        self.assertEqual([rows[a] for a in (10, 11, 12)], [0, 110, 16383])
        self.assertEqual(
            [rows[a] for a in (20, 21, 22)],
            [4294967295, 4294967185, 4294950912],
        )
        self.assertEqual(rows[30], 0)


if __name__ == "__main__":
    unittest.main()
