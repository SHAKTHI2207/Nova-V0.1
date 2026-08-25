import contextlib
import io
import tempfile
import unittest
from pathlib import Path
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
        self.assertIn("Nova 0.3.0", output)

    def test_check_command_validates_source_file(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            source_path = Path(directory) / "hello.nv"
            source_path.write_text('say "Hello"\n')

            buffer = io.StringIO()
            with contextlib.redirect_stdout(buffer):
                exit_code = main(["check", str(source_path)])

        self.assertEqual(exit_code, 0)
        self.assertIn("Checked", buffer.getvalue())

    def test_check_command_reports_nova_error_without_traceback(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            source_path = Path(directory) / "broken.nv"
            source_path.write_text("say\n")

            buffer = io.StringIO()
            error_buffer = io.StringIO()
            with contextlib.redirect_stdout(buffer), contextlib.redirect_stderr(error_buffer):
                exit_code = main(["check", str(source_path)])

        error_output = error_buffer.getvalue()
        self.assertEqual(exit_code, 1)
        self.assertIn("Syntax Error", error_output)
        self.assertNotIn("Traceback", error_output)


if __name__ == "__main__":
    unittest.main()
