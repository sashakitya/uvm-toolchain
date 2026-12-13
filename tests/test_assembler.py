"""Тесты ассемблера: команды из спецификации УВМ и ошибки в программах."""
import unittest

from uvm.assembler import AssemblerError, assemble

# Этап 1: файл создан.

# Команды и поля из тестов спецификации варианта 21
SPEC_CASES = (
    ("push(110)", {"A": 0, "B": 110}),
    ("push(mem[725])", {"A": 3, "B": 725}),
    ("mem[pop()] = pop()", {"A": 9}),
    ("mem[957] = ~pop()", {"A": 12, "B": 957}),
)

MAX_CONST = 16383   # 14 бит
MAX_ADDRESS = 8191  # 13 бит


class SpecExamplesTest(unittest.TestCase):
    """Ассемблер выдаёт ровно те поля, что указаны в спецификации."""

    def test_each_command(self) -> None:
        """Каждая команда из спецификации даёт свои поля и значения."""
        for text, fields in SPEC_CASES:
            with self.subTest(command=text):
                program = assemble(text)
                self.assertEqual(len(program), 1)
                self.assertEqual(program[0].fields, fields)

    def test_command_names(self) -> None:
        """Имена команд во внутреннем представлении правильные."""
        text = "\n".join(case[0] for case in SPEC_CASES)
        names = [instruction.name for instruction in assemble(text)]
        self.assertEqual(names, ["LOAD_CONST", "READ", "WRITE", "NOT"])

    def test_program_keeps_order(self) -> None:
        """Команды идут в том же порядке, что и строки программы."""
        text = "\n".join(case[0] for case in SPEC_CASES)
        fields = [instruction.fields for instruction in assemble(text)]
        self.assertEqual(fields, [case[1] for case in SPEC_CASES])


class SyntaxTest(unittest.TestCase):
    """Разбор текста: пробелы, комментарии, числа."""

    def test_comments_and_blank_lines(self) -> None:
        """Комментарии и пустые строки пропускаются."""
        text = "# заголовок\n\npush(5)  # пять\n   \n"
        self.assertEqual(len(assemble(text)), 1)

    def test_spaces_inside_command(self) -> None:
        """Лишние пробелы внутри команды не мешают."""
        program = assemble("  mem[ 957 ]  =  ~ pop( )  ")
        self.assertEqual(program[0].fields, {"A": 12, "B": 957})

    def test_hex_number(self) -> None:
        """Числа можно писать в шестнадцатеричном виде."""
        self.assertEqual(assemble("push(0x6E)")[0].fields["B"], 110)

    def test_empty_program(self) -> None:
        """Пустой текст даёт пустую программу."""
        self.assertEqual(assemble(""), [])


class ErrorsTest(unittest.TestCase):
    """Ошибки в программе сообщаются с номером строки."""

    def test_unknown_command(self) -> None:
        """Неизвестная команда: в сообщении есть номер строки."""
        with self.assertRaises(AssemblerError) as context:
            assemble("push(1)\njump(3)")
        self.assertIn("строка 2", str(context.exception))

    def test_const_limits(self) -> None:
        """Константа: 16383 помещается в 14 бит, 16384 уже нет."""
        self.assertEqual(
            assemble(f"push({MAX_CONST})")[0].fields["B"], MAX_CONST
        )
        with self.assertRaises(AssemblerError):
            assemble(f"push({MAX_CONST + 1})")

    def test_address_limits(self) -> None:
        """Адрес: 8191 помещается в 13 бит, 8192 уже нет."""
        for text in ("push(mem[{}])", "mem[{}] = ~pop()"):
            with self.subTest(command=text):
                assemble(text.format(MAX_ADDRESS))
                with self.assertRaises(AssemblerError):
                    assemble(text.format(MAX_ADDRESS + 1))


if __name__ == "__main__":
    unittest.main()
