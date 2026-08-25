# Nova Error Engine

Status: Implemented foundation for Nova 0.3.0 Stable.

Nova should never expose raw Python tracebacks for normal user mistakes. Compiler, runtime, module, and notebook failures should become Nova-native diagnostics.

## Error Categories

All user-facing Nova errors inherit from `NovaError`.

Implemented categories:

- `LexerError`
- `ParseError`
- `SemanticError`
- `NovaRuntimeError`
- `ModuleError`
- `AdapterError`
- `ExternalLibraryError`

## Diagnostic Shape

Each error may carry:

- message
- line
- column
- source line
- caret underline
- suggestion
- example

Example:

```text
Syntax Error

Expected an expression after '='.

  age =
       ^

Example:
  age = 21
```

## Runtime Contract

The interactive runtime must catch `NovaError` and print formatted diagnostics.

Unexpected internal exceptions should be wrapped in `NovaRuntimeError` before reaching the user.

## Module Contract

Missing modules must raise `ModuleError` with the available module list.

Example:

```nova
go nonexistent
```

Expected diagnostic:

```text
Module Error

Module 'nonexistent' could not be found.

Available modules:
  ai
  analytics
  dashboard
  dataframe
  ml
```

## NovaBook Contract

NovaBook cells must return structured error results instead of crashing the notebook.

Shape:

```python
{
    "ok": False,
    "type": "error",
    "message": "<formatted Nova diagnostic>",
}
```

## Verified Checks

The test suite currently verifies:

- formatted parse errors with source carets
- incomplete assignments in the REPL
- undefined variables in the REPL
- missing modules with available module suggestions
- missing module failures through `ModuleManager`
- formatted NovaBook cell errors
- shared error inheritance
