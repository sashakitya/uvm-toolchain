"""Интерпретатор УВМ: модель памяти и выполнение команд."""
from typing import Callable, Dict, List, Tuple

from uvm.decoder import decode
from uvm.spec import ADDRESS_WIDTH, COMMANDS, Instruction

# Этап 3: модуль создан. Есть загрузка константы, чтение и запись.
# Этап 4: добавлена команда побитового "не" (обработчик bitwise_not).

DATA_MEMORY_SIZE = 1 << ADDRESS_WIDTH  # адрес в команде 13 бит, ячеек 8192
WORD_BITS = 32                          # разрядность ячейки и элемента стека
WORD_MASK = (1 << WORD_BITS) - 1


class VmError(Exception):
    """Ошибка во время выполнения программы."""


class Machine:
    """УВМ: память команд, память данных, стек и счётчик команд."""

    def __init__(self, code: bytes) -> None:
        """Создаёт машину с программой code и пустой памятью данных."""
        self.code = code                         # память команд
        self.memory = [0] * DATA_MEMORY_SIZE     # память данных
        self.stack: List[int] = []
        self.pc = 0                              # смещение в памяти команд
        self.handlers: Dict[str, Callable[[Instruction], None]] = {
            "LOAD_CONST": self.load_const,
            "READ": self.read,
            "WRITE": self.write,
            "NOT": self.bitwise_not,  # Этап 4: новая команда
        }

    def run(self) -> None:
        """Выполняет программу от начала до конца."""
        while self.pc < len(self.code):
            self.step()

    def step(self) -> None:
        """Читает одну команду, сдвигает pc и выполняет её."""
        instruction = decode(self.code, self.pc)
        self.pc += COMMANDS[instruction.name].size
        handler = self.handlers.get(instruction.name)
        if handler is None:
            raise VmError(f"команда {instruction.name} не реализована")
        handler(instruction)

    def push(self, value: int) -> None:
        """Кладёт число на вершину стека."""
        self.stack.append(value & WORD_MASK)

    def pop(self) -> int:
        """Снимает число с вершины стека."""
        if not self.stack:
            raise VmError("снятие из пустого стека")
        return self.stack.pop()

    def check_address(self, address: int) -> None:
        """Проверяет, что адрес есть в памяти данных."""
        if address not in range(DATA_MEMORY_SIZE):
            raise VmError(f"адрес {address} вне памяти данных")

    def load_const(self, instruction: Instruction) -> None:
        """Загрузка константы: поле B кладётся на стек."""
        self.push(instruction.fields["B"])

    def read(self, instruction: Instruction) -> None:
        """Чтение: значение из ячейки с адресом B кладётся на стек."""
        self.push(self.memory[instruction.fields["B"]])

    def write(self, _instruction: Instruction) -> None:
        """Запись: со стека снимаются значение, затем адрес.

        Значение записывается в ячейку с этим адресом. В спецификации
        порядок не расписан, принято: на вершине значение, под ним адрес.
        """
        value = self.pop()
        address = self.pop()
        self.check_address(address)
        self.memory[address] = value

    def bitwise_not(self, instruction: Instruction) -> None:
        """Побитовое "не": снятое со стека значение инвертируется.

        Результат записывается в ячейку с адресом B, на стек ничего
        не возвращается. Инверсия считается в пределах WORD_BITS бит.
        """
        value = self.pop()
        self.memory[instruction.fields["B"]] = ~value & WORD_MASK

    def dump_range(self, first: int, last: int) -> List[Tuple[int, int]]:
        """Возвращает пары (адрес, значение) для адресов first..last."""
        if first > last or {first, last} - set(range(DATA_MEMORY_SIZE)):
            raise VmError(f"неверный диапазон адресов {first}..{last}")
        return [(a, self.memory[a]) for a in range(first, last + 1)]
