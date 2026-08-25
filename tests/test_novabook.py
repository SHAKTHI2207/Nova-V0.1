import unittest

from novabook.charts import parse_chart
from novabook.kernel import NovaBookKernel
from novabook.ml import parse_regression
from novabook.server import STATIC_DIR


class NovaBookTests(unittest.TestCase):
    def test_kernel_runs_nova_cell_with_state(self) -> None:
        kernel = NovaBookKernel()

        first = kernel.run_cell("nova", "age = 21")
        second = kernel.run_cell("nova", "say age")

        self.assertTrue(first["ok"])
        self.assertEqual(kernel.session.variables["age"], 21)
        self.assertEqual(second["output"], "21")
        self.assertIn("IDENTIFIER(age)", second["tokens"])

    def test_kernel_loads_foundation_module(self) -> None:
        kernel = NovaBookKernel()

        result = kernel.run_cell("nova", "go analytics")

        self.assertTrue(result["ok"])
        self.assertIn("analytics ready.", result["output"])
        self.assertIn("analytics", kernel.session.modules)

    def test_chart_parser_returns_visual_spec(self) -> None:
        chart = parse_chart("chart bar Revenue\nQ1,120\nQ2,180")

        self.assertEqual(chart.chart_type, "bar")
        self.assertEqual(chart.labels, ["Q1", "Q2"])
        self.assertEqual(chart.values, [120.0, 180.0])

    def test_regression_parser_returns_model_summary(self) -> None:
        result = parse_regression("ml regression\n1,2\n2,4\n3,6")

        self.assertAlmostEqual(result.slope, 2.0)
        self.assertAlmostEqual(result.intercept, 0.0)
        self.assertAlmostEqual(result.r2, 1.0)

    def test_server_static_assets_exist(self) -> None:
        self.assertTrue((STATIC_DIR / "index.html").exists())
        self.assertTrue((STATIC_DIR / "styles.css").exists())
        self.assertTrue((STATIC_DIR / "app.js").exists())


if __name__ == "__main__":
    unittest.main()
