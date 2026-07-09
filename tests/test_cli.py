import contextlib
import io
import unittest
from unittest import mock

from compiler.cli import main


class CLITests(unittest.TestCase):
    def test_main_without_arguments_enters_repl(self) -> None:
        buffer = io.StringIO()
        with contextlib.redirect_stdout(buffer), mock.patch("builtins.input", side_effect=["exit"]):
            exit_code = main([])

        output = buffer.getvalue()
        self.assertEqual(exit_code, 0)
        self.assertIn("Nova Runtime", output)
        self.assertIn("Nova ❯", output)

    def test_repl_persists_variables_between_lines(self) -> None:
        buffer = io.StringIO()
        with contextlib.redirect_stdout(buffer), mock.patch("builtins.input", side_effect=["age = 21", "say age", "exit"]):
            exit_code = main([])

        output = buffer.getvalue()
        self.assertEqual(exit_code, 0)
        self.assertIn("21", output)

    def test_repl_prints_expression_results(self) -> None:
        buffer = io.StringIO()
        with contextlib.redirect_stdout(buffer), mock.patch("builtins.input", side_effect=["2 + 2", "exit"]):
            exit_code = main([])

        output = buffer.getvalue()
        self.assertEqual(exit_code, 0)
        self.assertIn("4", output)

    def test_repl_supports_builtin_math_functions(self) -> None:
        buffer = io.StringIO()
        with contextlib.redirect_stdout(buffer), mock.patch("builtins.input", side_effect=["sqrt(25)", "exit"]):
            exit_code = main([])

        output = buffer.getvalue()
        self.assertEqual(exit_code, 0)
        self.assertIn("5", output)

    def test_version_command_prints_version(self) -> None:
        buffer = io.StringIO()
        with contextlib.redirect_stdout(buffer):
            exit_code = main(["version"])

        output = buffer.getvalue()
        self.assertEqual(exit_code, 0)
        self.assertIn("Nova 0.1.0", output)


if __name__ == "__main__":
    unittest.main()
