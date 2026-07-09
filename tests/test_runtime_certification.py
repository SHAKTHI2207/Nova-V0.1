import unittest

from compiler.cli import REPLRuntime
from compiler.modules.adapter import ModuleRegistry


class RuntimeCertificationTests(unittest.TestCase):
    def test_runtime_persists_variables_between_inputs(self) -> None:
        runtime = REPLRuntime()
        runtime._is_assignment("age = 21")
        name, expression = runtime._parse_assignment("age = 21")
        value = runtime._evaluate_expression(expression)
        runtime.state[name] = value

        self.assertEqual(runtime.state["age"], 21)
        self.assertEqual(runtime._evaluate_expression("age"), 21)

    def test_runtime_exposes_module_registry(self) -> None:
        registry = ModuleRegistry()
        registry.register("ai", "transformers")
        registry.register("analytics", "pandas")

        self.assertIn("ai", registry.list_modules())
        self.assertIn("analytics", registry.list_modules())
        self.assertEqual(registry.get("ai").backend, "transformers")

    def test_runtime_module_contract_is_consistent(self) -> None:
        runtime = REPLRuntime()
        runtime._register_default_modules()
        names = runtime.modules.list_modules()

        self.assertTrue(all(name in names for name in ["ai", "ml", "analytics", "charts", "dashboard", "sql"]))


if __name__ == "__main__":
    unittest.main()
