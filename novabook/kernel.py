from __future__ import annotations

import contextlib
import io
import math
import re
from typing import Any

from compiler.ast.printer import print_ast
from compiler.compiler import NovaCompiler
from compiler.errors import NovaError, NovaRuntimeError, ParseError, SemanticError
from compiler.frontend.lexer import Lexer, format_tokens
from compiler.parser.parser import Parser
from compiler.modules import ModuleManager
from novabook.charts import parse_chart
from novabook.ml import parse_regression
from novabook.session import NotebookSession


class NovaBookKernel:
    def __init__(self, session: NotebookSession | None = None) -> None:
        self.session = session or NotebookSession()
        self.compiler = NovaCompiler()
        self.module_manager = ModuleManager()
        self._register_foundation_modules()
        self.builtins = {
            "sqrt": math.sqrt,
            "pow": pow,
            "abs": abs,
            "round": round,
            "__builtins__": {},
        }

    def _register_foundation_modules(self) -> None:
        for name, backend in {
            "analytics": "pandas / polars",
            "dataframe": "pandas / polars",
            "dashboard": "plotly / streamlit",
            "ai": "local / hosted LLM",
            "ml": "scikit-learn / torch",
        }.items():
            if self.module_manager.registry.get(name) is None:
                self.module_manager.register(name, backend=backend)

    def run_cell(self, kind: str, source: str) -> dict[str, Any]:
        self.session.record(source)

        try:
            if kind == "markdown":
                return {"ok": True, "type": "markdown", "content": source}
            if kind == "chart":
                return {"ok": True, **parse_chart(source).to_dict()}
            if kind == "ml":
                return {"ok": True, **parse_regression(source).to_dict()}
            return self.run_nova(source)
        except NovaError as exc:
            return {"ok": False, "type": "error", "message": exc.format()}
        except Exception as exc:
            return {"ok": False, "type": "error", "message": str(exc)}

    def run_nova(self, source: str) -> dict[str, Any]:
        stripped = source.strip()
        if not stripped:
            return {"ok": True, "type": "text", "output": ""}

        tokens = Lexer(source if source.endswith("\n") else f"{source}\n").scan_tokens()
        token_output = format_tokens(tokens)

        ast_output = ""
        c_output = ""
        try:
            program = Parser(tokens).parse()
            ast_output = print_ast(program)
            c_output = self.compiler.compile_source(source if source.endswith("\n") else f"{source}\n")
        except Exception as exc:
            ast_output = f"Syntax/compile note: {exc}"

        output = self._run_interactive(stripped)

        return {
            "ok": True,
            "type": "nova",
            "output": output,
            "tokens": token_output,
            "ast": ast_output,
            "c": c_output,
            "variables": self.session.variables,
            "modules": self.session.modules,
        }

    def _run_interactive(self, source: str) -> str:
        lines = [line.strip() for line in source.splitlines() if line.strip()]
        if len(lines) > 1:
            outputs = [self._run_interactive(line) for line in lines]
            return "\n".join(output for output in outputs if output)

        if source.startswith("go "):
            module_name = source[3:].strip()
            result = self.module_manager.load(module_name)
            if module_name not in self.session.modules and result.dependencies.ok:
                self.session.modules.append(module_name)
            return "\n".join(result.messages)

        if self._is_assignment(source):
            name, expression = self._parse_assignment(source)
            value = self._evaluate_expression(expression, diagnostic_source=source, column=source.find(expression) + 1)
            self.session.variables[name] = value
            return f"{name} = {self._format_value(value)}"

        if source.startswith("say "):
            expression = source[4:].strip()
            value = self._evaluate_expression(expression, diagnostic_source=source, column=source.find(expression) + 1)
            return self._format_value(value)

        value = self._evaluate_expression(source, diagnostic_source=source, column=1)
        return "" if value is None else self._format_value(value)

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

    def _evaluate_expression(self, source: str, *, diagnostic_source: str | None = None, column: int = 1) -> Any:
        diagnostic_source = diagnostic_source or source
        with contextlib.redirect_stdout(io.StringIO()):
            try:
                return eval(source, self.builtins, self.session.variables)
            except NameError:
                raise SemanticError(
                    f"Undefined variable: '{source.strip()}'",
                    source=diagnostic_source,
                    column=column,
                    suggestion=self._suggest_name(source.strip()),
                )
            except SyntaxError as exc:
                raise ParseError(str(exc), source=diagnostic_source, column=column)
            except Exception as exc:
                raise NovaRuntimeError(str(exc), source=diagnostic_source, column=column)

    def _suggest_name(self, name: str) -> str | None:
        if not self.session.variables:
            return None
        first_letter_matches = [candidate for candidate in self.session.variables if candidate[:1] == name[:1]]
        if first_letter_matches:
            return f"Did you mean '{first_letter_matches[0]}'?"
        return f"Known variables: {', '.join(sorted(self.session.variables))}"

    def _format_value(self, value: Any) -> str:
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
