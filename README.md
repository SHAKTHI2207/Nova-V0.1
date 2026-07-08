# Nova

Nova is a small compiled programming language implemented in Python. It currently supports:

- lexical analysis
- parsing into an AST
- semantic analysis
- C code generation
- building and running programs through a CLI

## Current status

Nova v0.1 Bootstrap is now working end to end.

## Architecture

- Frontend: lexer and parser
- Middle-end: semantic analyzer, symbol table, scopes, diagnostics
- Backend: C generator, emitter, runtime, formatter
- Orchestration: compiler and CLI entrypoints

## Design documents

- [Nova Keyword Reference](docs/Nova_Keyword_Reference_v0.1.md)
- [Nova Standard Library Reference](docs/Nova_Standard_Library_Reference_v0.1.md)
- [Nova Built-in Functions Reference](docs/Nova_Built_in_Functions_Reference_v0.1.md)

## Example

Run the sample program:

```bash
python3 -m compiler.cli run examples/hello.nv
```

## Development

Run the test suite:

```bash
python3 -m unittest discover -s tests -v
```

## Roadmap

- v0.2: better diagnostics, stdlib, more language tests
- v0.5: IR and optimizer layer
- v1.0: editor and language server integration
