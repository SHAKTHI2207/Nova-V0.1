from __future__ import annotations

import argparse
import math
import re
import subprocess
import sys
from pathlib import Path

from compiler import __version__
from compiler.compiler import NovaCompiler
from compiler.modules.adapter import ModuleRegistry


class REPLRuntime:
    def __init__(self) -> None:
        self.compiler = NovaCompiler()
        self.state: dict[str, object] = {}
        self.history: list[str] = []
        self.modules = ModuleRegistry()
        self._register_default_modules()
        self.builtins = {
            "sqrt": math.sqrt,
            "pow": pow,
            "abs": abs,
            "input": input,
            "help": self._help,
            "version": lambda: print(f"Nova {__version__}"),
            "exit": self._exit,
        }

    def _register_default_modules(self) -> None:
        self.modules.register("ai", "transformers / torch")
        self.modules.register("ml", "scikit-learn")
        self.modules.register("analytics", "pandas / polars")
        self.modules.register("charts", "matplotlib / plotly")
        self.modules.register("dashboard", "plotly / streamlit")
        self.modules.register("sql", "sqlalchemy")

    def _print_banner(self) -> None:
        print("╭──────────────────────────────────────────────────────╮")
        print("│                  ✦ Nova Runtime ✦                   │")
        print("│              Simple. Readable. Compiled.            │")
        print("│                                                      │")
        print("│  Nova 0.2 Alpha                                     │")
        print("│  Type /help for commands                            │")
        print("│  Type /examples for demos                           │")
        print("╰──────────────────────────────────────────────────────╯")
        print()

    def _help(self) -> None:
        print("/help       Show this help")
        print("/version    Show the Nova version")
        print("/history    Show recent commands")
        print("/clear      Clear workspace state")
        print("/modules    Show available Nova modules")
        print("/library    Browse the standard library")
        print("/exit       Exit the workspace")
        print("sqrt(x)     Square root")
        print("pow(x, y)   Power")
        print("abs(x)      Absolute value")

    def _show_modules(self) -> None:
        print("Loaded Modules")
        for name in self.modules.list_modules():
            adapter = self.modules.get(name)
            print(f"- {name}: {adapter.describe()}")

    def _show_library(self, command: str) -> None:
        parts = command.split()
        if len(parts) == 1:
            print("Standard Library")
            print("- ai")
            print("- ml")
            print("- analytics")
            print("- charts")
            print("- dashboard")
            print("- sql")
            return
        module = parts[1]
        adapter = self.modules.get(module)
        if adapter is None:
            print(f"Unknown module '{module}'")
            return
        print(f"{module}")
        print(f"Backend: {adapter.describe()}")

    def _exit(self) -> None:
        raise SystemExit

    def run(self) -> int:
        self._print_banner()

        while True:
            try:
                print("Nova ❯ ", end="")
                sys.stdout.flush()
                source = input()
            except EOFError:
                print()
                return 0

            stripped = source.strip()
            if not stripped:
                continue
            self.history.append(stripped)

            if stripped in {"exit", "exit()", "quit", "quit()"}:
                print("Goodbye!")
                return 0
            if stripped in {"/help", "/h"}:
                self._help()
                continue
            if stripped in {"/modules", "/m"}:
                self._show_modules()
                continue
            if stripped.startswith("/library"):
                self._show_library(stripped)
                continue
            if stripped in {"/version", "/v"}:
                print(f"Nova {__version__}")
                continue
            if stripped in {"/clear", "/c"}:
                self.state.clear()
                self.history.clear()
                print("Workspace cleared")
                continue
            if stripped in {"/history", "/hs"}:
                for entry in self.history:
                    print(entry)
                continue
            if stripped in {"/exit", "/quit"}:
                print("Goodbye!")
                return 0

            try:
                if self._is_assignment(stripped):
                    name, expression = self._parse_assignment(stripped)
                    value = self._evaluate_expression(expression)
                    if value is not None:
                        self.state[name] = value
                    continue

                if stripped.startswith("say "):
                    value = self._evaluate_expression(stripped[4:].strip())
                    if value is not None:
                        print(self._format_value(value))
                    continue

                if self._is_expression(stripped):
                    value = self._evaluate_expression(stripped)
                    if value is not None:
                        print(self._format_value(value))
                    continue

                generated_c = self.compiler.compile_source(source)
                output_path = Path("/tmp/nova_repl.c")
                output_path.write_text(generated_c)
                compile_result = subprocess.run(["cc", str(output_path), "-o", "/tmp/nova_repl"], capture_output=True, text=True)
                if compile_result.returncode != 0:
                    print(compile_result.stderr, end="")
                    continue
                run_result = subprocess.run(["/tmp/nova_repl"], capture_output=True, text=True)
                if run_result.returncode != 0:
                    print(run_result.stderr, end="")
                    continue
                print(run_result.stdout, end="")
            except SystemExit:
                print("Goodbye!")
                return 0
            except Exception as exc:
                print(str(exc))

        return 0

    def _is_assignment(self, source: str) -> bool:
        return bool(re.match(r"^([A-Za-z_][A-Za-z0-9_]*)\s*=", source))

    def _parse_assignment(self, source: str) -> tuple[str, str]:
        match = re.match(r"^([A-Za-z_][A-Za-z0-9_]*)\s*=\s*(.+)$", source)
        if not match:
            raise ValueError("invalid assignment")
        return match.group(1), match.group(2)

    def _is_expression(self, source: str) -> bool:
        stripped = source.strip()
        if not stripped:
            return False
        return "=" not in stripped and not stripped.startswith(("say ", "say")) and not stripped.startswith(("if ", "repeat ", "while ", "fn ", "go "))

    def _evaluate_expression(self, source: str) -> object | None:
        stripped = source.strip()
        if not stripped:
            return None
        if stripped in self.builtins:
            return self.builtins[stripped]()
        if stripped.endswith("("):
            return None
        if stripped.startswith("sqrt(") and stripped.endswith(")"):
            arg = stripped[len("sqrt("):-1].strip()
            return self.builtins["sqrt"](float(self._resolve_value(arg)))
        if stripped.startswith("pow(") and stripped.endswith(")"):
            inner = stripped[len("pow("):-1]
            left, right = [part.strip() for part in inner.split(",", 1)]
            return self.builtins["pow"](float(self._resolve_value(left)), float(self._resolve_value(right)))
        if stripped.startswith("abs(") and stripped.endswith(")"):
            arg = stripped[len("abs("):-1].strip()
            return self.builtins["abs"](float(self._resolve_value(arg)))
        try:
            return eval(stripped, {**self.builtins}, self.state)
        except Exception:
            return None

    def _resolve_value(self, value: str) -> object:
        if value in self.state:
            return self.state[value]
        try:
            return float(value)
        except ValueError:
            return value

    def _format_value(self, value: object) -> str:
        if isinstance(value, float) and value.is_integer():
            return str(int(value))
        return str(value)


def build_command() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="nova")
    subparsers = parser.add_subparsers(dest="command")

    build_parser = subparsers.add_parser("build", help="Compile a Nova source file to C")
    build_parser.add_argument("source", help="Path to the Nova source file")

    run_parser = subparsers.add_parser("run", help="Compile and execute a Nova source file")
    run_parser.add_argument("source", help="Path to the Nova source file")

    check_parser = subparsers.add_parser("check", help="Validate a Nova source file without building")
    check_parser.add_argument("source", help="Path to the Nova source file")

    subparsers.add_parser("version", help="Show the Nova version")
    subparsers.add_parser("help", help="Show help")
    return parser


def print_banner() -> None:
    print("╔════════════════════════════════════╗")
    print("║            Nova 0.2               ║")
    print("║     Simple. Readable. Compiled.   ║")
    print("╚════════════════════════════════════╝")
    print()
    print("Usage:")
    print("  nova run <file.nv>")
    print("  nova build <file.nv>")
    print("  nova check <file.nv>")
    print("  nova version")
    print("  nova help")
    print()
    print("Or start the interactive runtime:")
    print("  nova")


def main(argv: list[str] | None = None) -> int:
    if argv is None:
        argv = sys.argv[1:]

    if not argv:
        return REPLRuntime().run()

    if argv[0] in {"-h", "--help", "help"}:
        build_command().print_help()
        return 0

    if argv[0] == "version":
        print(f"Nova {__version__} Bootstrap")
        return 0

    parser = build_command()
    args = parser.parse_args(argv)

    if args.command is None:
        print_banner()
        return 0

    source_path = Path(args.source)
    if not source_path.exists():
        print(f"error: source file '{source_path}' not found", file=sys.stderr)
        return 1

    compiler = NovaCompiler()

    if args.command == "check":
        compiler.validate_file(source_path)
        print(f"Checked {source_path}")
        return 0

    generated_c = compiler.compile_file(source_path)
    output_path = source_path.with_suffix(".c")
    output_path.write_text(generated_c)

    if args.command == "build":
        print(f"Built {source_path} -> {output_path}")
        return 0

    if args.command == "run":
        binary_path = source_path.with_suffix("")
        compile_result = subprocess.run(["cc", str(output_path), "-o", str(binary_path)], capture_output=True, text=True)
        if compile_result.returncode != 0:
            print(compile_result.stderr, file=sys.stderr)
            return compile_result.returncode
        run_result = subprocess.run([str(binary_path)], capture_output=True, text=True)
        if run_result.returncode != 0:
            print(run_result.stderr, file=sys.stderr)
            return run_result.returncode
        print(run_result.stdout, end="")
        return 0

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
