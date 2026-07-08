import contextlib
import io
import unittest

from compiler.cli import main


class CLITests(unittest.TestCase):
    def test_main_without_arguments_shows_banner(self) -> None:
        buffer = io.StringIO()
        with contextlib.redirect_stdout(buffer):
            exit_code = main([])

        output = buffer.getvalue()
        self.assertEqual(exit_code, 0)
        self.assertIn("Nova 0.1.0", output)
        self.assertIn("nova run <file.nv>", output)

    def test_version_command_prints_version(self) -> None:
        buffer = io.StringIO()
        with contextlib.redirect_stdout(buffer):
            exit_code = main(["version"])

        output = buffer.getvalue()
        self.assertEqual(exit_code, 0)
        self.assertIn("Nova 0.1.0", output)


if __name__ == "__main__":
    unittest.main()
