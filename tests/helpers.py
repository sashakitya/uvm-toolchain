"""Общие вспомогательные функции для тестов."""
import contextlib
import io
import shutil
import tempfile
import unittest
from typing import Callable, List, Tuple

# Этап 1: файл создан.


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
