import contextlib
import io
import unittest
from unittest import mock

from compiler.cli import main
from compiler.errors import ModuleError, NovaError, ParseError, SemanticError
from compiler.modules import ModuleManager
from novabook.kernel import NovaBookKernel


class ErrorEngineTests(unittest.TestCase):
    def run_repl(self, inputs: list[str]) -> str:
        buffer = io.StringIO()
        with contextlib.redirect_stdout(buffer), mock.patch("builtins.input", side_effect=inputs):
            main([])
        return buffer.getvalue()

    def test_parse_error_formats_caret_and_example(self) -> None:
        error = ParseError(
            "Expected an expression after '='.",
            source="age =",
            column=6,
            example="age = 21",
        )

        formatted = error.format()

        self.assertIn("Syntax Error", formatted)
        self.assertIn("Expected an expression after '='.", formatted)
        self.assertIn("age =", formatted)
        self.assertIn("^", formatted)
        self.assertIn("age = 21", formatted)

    def test_repl_reports_incomplete_assignment(self) -> None:
        output = self.run_repl(["age =", "exit"])

        self.assertIn("Syntax Error", output)
        self.assertIn("Expected an expression after '='.", output)
        self.assertIn("age =", output)
        self.assertIn("age = 21", output)

    def test_repl_reports_undefined_variable(self) -> None:
        output = self.run_repl(["say hello", "exit"])

        self.assertIn("Semantic Error", output)
        self.assertIn("Undefined variable: 'hello'", output)
        self.assertIn("say hello", output)

    def test_repl_reports_missing_module_with_available_modules(self) -> None:
        output = self.run_repl(["go nonexistent", "exit"])

        self.assertIn("Module Error", output)
        self.assertIn("Module 'nonexistent' could not be found.", output)
        self.assertIn("analytics", output)
        self.assertIn("dataframe", output)
        self.assertIn("ml", output)

    def test_module_manager_missing_module_raises_module_error(self) -> None:
        manager = ModuleManager()
        manager.register("dataframe", "pandas")

        with self.assertRaises(ModuleError) as context:
            manager.load("missing")

        self.assertIn("dataframe", context.exception.format())

    def test_novabook_returns_formatted_nova_error(self) -> None:
        result = NovaBookKernel().run_cell("nova", "age =")

        self.assertFalse(result["ok"])
        self.assertIn("Syntax Error", result["message"])
        self.assertIn("Expected an expression after '='.", result["message"])

    def test_error_hierarchy(self) -> None:
        self.assertTrue(issubclass(ParseError, NovaError))
        self.assertTrue(issubclass(SemanticError, NovaError))
        self.assertTrue(issubclass(ModuleError, NovaError))


if __name__ == "__main__":
    unittest.main()

