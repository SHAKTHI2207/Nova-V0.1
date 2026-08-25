# Nova

Nova is a small compiled programming language implemented in Python. It currently supports:

- lexical analysis
- parsing into an AST
- semantic analysis
- C code generation
- building and running programs through a CLI
- NovaBook local browser notebooks for code, charts, and ML demos

## Current status

Nova 0.3.0 Stable is the hardened compiler and runtime checkpoint.

## Architecture

- Frontend: lexer and parser
- Middle-end: semantic analyzer, symbol table, scopes, diagnostics
- Backend: C generator, emitter, runtime, formatter
- Orchestration: compiler and CLI entrypoints

## Example

Run the sample program:

```bash
python3 -m compiler.cli run examples/hello.nv
```

Start NovaBook:

```bash
python3 -m novabook.server --no-open
```

Then open `http://127.0.0.1:8765`.

## Development

Run the test suite:

```bash
python3 -m unittest discover -s tests -v
```

## Design Documents

- [NovaBook](docs/NovaBook.md)
- [Nova Foundation Modules v0.3](docs/Nova_Foundation_Modules_v0.3.md)
- [Module System Architecture](docs/Module_System_Architecture.md)
- [Nova Engineering Principles](docs/Nova_Engineering_Principles.md)

## Roadmap

- v0.3.0: hardened compiler, runtime diagnostics, module loading, CLI, and NovaBook foundation
- v0.5: IR and optimizer layer
- v1.0: editor and language server integration

## Release & Install

This repository now contains a recovered v0.3 stable release tagged as `v0.3.1`.

Install locally on Mac:

git clone https://github.com/SHAKTHI2207/Nova.git
cd Nova

python3 -m venv .venv
source .venv/bin/activate

python3 -m pip install --upgrade pip
python3 -m pip install .


Install locally on Windows:

git clone https://github.com/YOUR_USERNAME/Nova.git
cd Nova

py -m venv .venv
.venv\Scripts\Activate.ps1

python -m pip install --upgrade pip
python -m pip install .

nova

Run the CLI:

```bash
nova --help
nova run examples/hello.nv
```

See the recovery notes: [RELEASE_v0.3.1.md](docs/RELEASE_v0.3.1.md)
