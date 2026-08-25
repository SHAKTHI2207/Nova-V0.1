import unittest

from compiler.cli import REPLRuntime
from compiler.errors import AdapterError
from compiler.modules import AdapterManager, DependencyValidator, ModuleManager, ModuleRegistry, ModuleState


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

        self.assertTrue(all(name in names for name in ["ai", "ml", "analytics", "dataframe", "dashboard"]))

    def test_module_manager_loads_registered_module(self) -> None:
        manager = ModuleManager(dependency_validator=DependencyValidator())
        manager.register("analytics", "pandas", dependencies=[])

        result = manager.load("analytics")

        self.assertTrue(result.dependencies.ok)
        self.assertEqual(result.module.state, ModuleState.READY)
        self.assertIn("analytics ready.", result.messages)

    def test_module_manager_reports_missing_dependencies(self) -> None:
        manager = ModuleManager()
        manager.register("analytics", "pandas", dependencies=["definitely_missing_nova_dependency"])

        result = manager.load("analytics")

        self.assertFalse(result.dependencies.ok)
        self.assertIn("definitely_missing_nova_dependency", result.dependencies.missing)

    def test_adapter_manager_tracks_adapters(self) -> None:
        registry = ModuleRegistry()
        adapter = registry.register("dataframe", "pandas")
        adapters = AdapterManager()

        adapters.register(adapter)

        self.assertEqual(adapters.get("dataframe"), adapter)
        self.assertIn("dataframe", adapters.list_adapters())

    def test_adapter_manager_reports_missing_adapter_as_nova_error(self) -> None:
        adapters = AdapterManager()

        with self.assertRaises(AdapterError):
            adapters.require("missing")


if __name__ == "__main__":
    unittest.main()
