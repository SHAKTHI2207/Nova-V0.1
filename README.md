# Nova

Nova is a compiled programming language designed for the AI era. It combines readable syntax, high-performance execution, and a module-driven standard library for analytics, machine learning, dashboards, business intelligence, and intelligent automation.

Nova aims to provide a clean, Nova-native developer experience while seamlessly leveraging the powerful Python ecosystem underneath through adapters and runtime modules.

## Current status

Nova v0.2 now provides:

- a working compiler pipeline
- a branded interactive workspace runtime
- persistent runtime state for variables and commands
- a module-oriented direction for future stdlib growth

## Architecture

- Frontend: lexer and parser
- Middle-end: semantic analyzer, symbol table, scopes, diagnostics
- Backend: C generator, emitter, runtime, formatter
- Runtime: interactive Nova workspace with persistent state and slash commands
- Ecosystem: module API and Python-backed adapters for AI, analytics, and business tooling

## Design documents

- [Nova Keyword Reference](docs/Nova_Keyword_Reference_v0.1.md)
- [Nova Standard Library Reference](docs/Nova_Standard_Library_Reference_v0.1.md)
- [Nova Built-in Functions Reference](docs/Nova_Built_in_Functions_Reference_v0.1.md)
- [Nova Certification Lab](docs/Nova_Certification_Lab_v0.2.md)

## Installation

From a local clone:

```bash
git clone https://github.com/SHAKTHI2207/Nova-V0.1.git
cd Nova-V0.1
python3 -m pip install -e .
```

Then use the command from your terminal:

```bash
nova --help
nova run examples/hello.nv
nova
```

## Example

Run the sample program:

```bash
nova run examples/hello.nv
```

Start the interactive workspace:

```bash
nova
```

## Development

Run the test suite:

```bash
python3 -m unittest discover -s tests -v
```

## Roadmap

- v0.2: interactive workspace, runtime state, module-oriented stdlib planning
- v0.3: module API and adapter layer for Python-backed libraries
- v0.5: IR and optimizer layer
- v1.0: editor and language server integration
