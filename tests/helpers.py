"""Общие вспомогательные функции для тестов."""
import contextlib
import io
import shutil
import tempfile
import unittest
from pathlib import Path
from typing import Callable, List, Tuple

from uvm.assembler import assemble
from uvm.encoder import encode_program

# Этап 1: файл создан (функция run_cli).
# Этап 3: добавлены build_binary и EXAMPLES для тестов интерпретатора.

EXAMPLES = Path(__file__).resolve().parents[1] / "examples"


def temp_dir(case: unittest.TestCase) -> str:
    """Создаёт временную папку, которая удалится после теста."""
    folder = tempfile.mkdtemp()
    case.addCleanup(shutil.rmtree, folder, ignore_errors=True)
    return folder


def run_cli(
    main: Callable[[List[str]], int], args: List[str]
) -> Tuple[int, str, str]:
    """Запускает консольную программу, возвращает код выхода и вывод."""
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        code = main(args)
    return code, out.getvalue(), err.getvalue()


def build_binary(text: str) -> bytes:
    """Ассемблирует текст программы и склеивает байты всех команд."""
    return b"".join(encode_program(assemble(text)))
