"""Тесты интерпретатора: стек, память и копирование массива."""
import unittest

from helpers import EXAMPLES, build_binary
from uvm.decoder import DecodeError
from uvm.machine import DATA_MEMORY_SIZE, Machine, VmError

# Этап 3: файл создан.

SOURCE_START = 100
TARGET_START = 200
ARRAY = [11, 22, 33, 44, 55]


def run_text(text: str) -> Machine:
    """Ассемблирует программу, выполняет её и возвращает машину."""
    machine = Machine(build_binary(text))
    machine.run()
    return machine


class CommandsTest(unittest.TestCase):
    """Загрузка константы, чтение и запись."""

    def test_load_const(self) -> None:
        """Загрузка константы кладёт число на стек."""
        self.assertEqual(run_text("push(110)").stack, [110])

    def test_read(self) -> None:
        """Чтение кладёт на стек значение из ячейки памяти."""
        machine = Machine(build_binary("push(mem[725])"))
        machine.memory[725] = 42
        machine.run()
        self.assertEqual(machine.stack, [42])

    def test_write(self) -> None:
        """Запись: значение с вершины уходит в ячейку, адрес под ним."""
        machine = run_text("push(5)\npush(77)\nmem[pop()] = pop()")
        self.assertEqual(machine.memory[5], 77)
        self.assertEqual(machine.stack, [])

    def test_write_empty_stack(self) -> None:
        """Запись при пустом стеке даёт ошибку."""
        with self.assertRaises(VmError):
            run_text("mem[pop()] = pop()")

    def test_write_bad_address(self) -> None:
        """Адрес со стека вне памяти данных даёт ошибку."""
        text = f"push({DATA_MEMORY_SIZE + 1})\npush(1)\nmem[pop()] = pop()"
        with self.assertRaises(VmError):
            run_text(text)

    def test_not_is_not_ready_yet(self) -> None:
        """Побитовое "не" на этом этапе ещё не реализовано."""
        with self.assertRaises(VmError):
            run_text("push(1)\nmem[957] = ~pop()")

    def test_broken_code(self) -> None:
        """Оборванная команда в памяти команд даёт ошибку декодера."""
        with self.assertRaises(DecodeError):
            Machine(bytes([0xE0, 0x06])).run()


class MemoryTest(unittest.TestCase):
    """Память команд и память данных разделены."""

    def test_code_not_in_data_memory(self) -> None:
        """Байты программы не попадают в память данных."""
        machine = run_text("push(110)")
        self.assertEqual(machine.memory[:3], [0, 0, 0])

    def test_dump_range(self) -> None:
        """Дамп возвращает пары (адрес, значение), границы включены."""
        machine = run_text("push(7)\npush(9)\nmem[pop()] = pop()")
        expected = [(6, 0), (7, 9), (8, 0)]
        self.assertEqual(machine.dump_range(6, 8), expected)

    def test_dump_bad_range(self) -> None:
        """Перевёрнутый диапазон и адрес вне памяти дают ошибку."""
        machine = Machine(b"")
        for first, last in ((5, 4), (0, DATA_MEMORY_SIZE)):
            with self.subTest(first=first, last=last):
                with self.assertRaises(VmError):
                    machine.dump_range(first, last)


class CopyArrayTest(unittest.TestCase):
    """Тестовая программа: копирование массива с адреса на адрес."""

    def test_copy_array(self) -> None:
        """examples/copy_array.asm копирует 5 элементов с 100 на 200."""
        with open(EXAMPLES / "copy_array.asm", encoding="utf-8") as handle:
            machine = run_text(handle.read())
        size = len(ARRAY)
        source = machine.memory[SOURCE_START:SOURCE_START + size]
        target = machine.memory[TARGET_START:TARGET_START + size]
        self.assertEqual(source, ARRAY)
        self.assertEqual(target, ARRAY)
        self.assertEqual(machine.stack, [])


if __name__ == "__main__":
    unittest.main()
