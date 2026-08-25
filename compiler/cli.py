from __future__ import annotations

import argparse
import math
import re
import subprocess
import sys
from pathlib import Path

from compiler import __version__
from compiler.compiler import NovaCompiler
from compiler.errors import NovaError, NovaRuntimeError, ParseError, SemanticError
from compiler.modules import ModuleManager


class REPLRuntime:
    def __init__(self) -> None:
        self.compiler = NovaCompiler()
        self.state: dict[str, object] = {}
        self.history: list[str] = []
        self.module_manager = ModuleManager()
        self.modules = self.module_manager.registry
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
        for name, backend in {
            "analytics": "pandas / polars",
            "dataframe": "pandas / polars",
            "dashboard": "plotly / streamlit",
            "ai": "local / hosted LLM",
            "ml": "scikit-learn / torch",
        }.items():
            if self.modules.get(name) is None:
                self.module_manager.register(name, backend)

    def _print_banner(self) -> None:
        print("╭──────────────────────────────────────────────────────╮")
        print("│                  ✦ Nova Runtime ✦                   │")
        print("│              Simple. Readable. Compiled.            │")
        print("│                                                      │")
        print("│  Nova 0.3.0 Stable                                  │")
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
            for module in self.modules.list_modules():
                print(f"- {module}")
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
                if stripped.startswith("go "):
                    module_name = stripped[3:].strip()
                    result = self.module_manager.load(module_name)
                    print("\n".join(result.messages))
                    continue

                if self._is_assignment(stripped):
                    name, expression = self._parse_assignment(stripped)
                    value = self._evaluate_expression(expression, diagnostic_source=stripped, column=stripped.find(expression) + 1)
                    if value is not None:
                        self.state[name] = value
                    continue

                if stripped.startswith("say "):
                    expression = stripped[4:].strip()
                    value = self._evaluate_expression(expression, diagnostic_source=stripped, column=stripped.find(expression) + 1)
                    if value is not None:
                        print(self._format_value(value))
                    continue

                value = self._evaluate_expression(stripped, diagnostic_source=stripped, column=1)
                if value is not None:
                    print(self._format_value(value))
                    continue

                print("Unsupported interactive input")
            except SystemExit:
                print("Goodbye!")
                return 0
            except NovaError as exc:
                print(exc.format())
            except Exception as exc:
                print(NovaRuntimeError(str(exc), source=stripped, column=1).format())

    def _is_assignment(self, source: str) -> bool:
        return bool(re.match(r"^([A-Za-z_][A-Za-z0-9_]*)\s*=", source))

    def _parse_assignment(self, source: str) -> tuple[str, str]:
        match = re.match(r"^([A-Za-z_][A-Za-z0-9_]*)\s*=\s*(.*)$", source)
        if not match:
            raise ParseError(
                "Expected an assignment like 'name = value'.",
                source=source,
                column=1,
                example="age = 21",
            )
        expression = match.group(2).strip()
        if not expression:
            raise ParseError(
                "Expected an expression after '='.",
                source=source,
                column=source.find("=") + 2,
                example="age = 21",
            )
        return match.group(1), expression

    def _evaluate_expression(
        self,
        expression: str,
        *,
        diagnostic_source: str | None = None,
        column: int = 1,
    ) -> object | None:
        stripped = expression.strip()
        diagnostic_source = diagnostic_source or stripped
        if not stripped:
            return None
        try:
            return eval(stripped, {**self.builtins, "__builtins__": {}}, self.state)
        except NameError:
            raise SemanticError(
                f"Undefined variable: '{stripped}'",
                source=diagnostic_source,
                column=column,
                suggestion=self._suggest_name(stripped),
            )
        except SyntaxError as exc:
            raise ParseError(str(exc), source=diagnostic_source, column=column)
        except Exception as exc:
            raise NovaRuntimeError(str(exc), source=diagnostic_source, column=column)

    def _suggest_name(self, name: str) -> str | None:
        if not self.state:
            return None
        first_letter_matches = [candidate for candidate in self.state if candidate[:1] == name[:1]]
        if first_letter_matches:
            return f"Did you mean '{first_letter_matches[0]}'?"
        return f"Known variables: {', '.join(sorted(self.state))}"

    def _format_value(self, value: object) -> str:
        if value is None:
            return ""
        if isinstance(value, bool):
            return "true" if value else "false"
        if isinstance(value, list):
            return "\n".join(str(item) for item in value) if value else "(empty)"
        if isinstance(value, dict):
            return "\n".join(f"{key}: {entry}" for key, entry in value.items()) if value else "(empty)"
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
    print("║          Nova 0.3.0               ║")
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
        print(f"Nova {__version__}")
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

    try:
        if args.command == "check":
            compiler.validate_file(source_path)
            print(f"Checked {source_path}")
            return 0

        generated_c = compiler.compile_file(source_path)
    except NovaError as exc:
        print(exc.format(), file=sys.stderr)
        return 1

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
