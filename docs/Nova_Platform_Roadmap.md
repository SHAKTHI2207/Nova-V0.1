# Nova Platform Roadmap

Status: Platform roadmap from Nova 0.3.0 Stable onward.

This document separates verified implementation from planned architecture.

## Current Verified State

As of this checkpoint, the local test suite verifies:

- compiler frontend
- parser and AST
- semantic analysis checks
- C backend generation
- CLI command routing
- interactive runtime foundation
- module registry foundation
- runtime certification checks
- Nova-native error engine
- NovaBook notebook foundation

Verification command:

```bash
python3 -B -m unittest discover -s tests -v
```

Current result:

```text
46 tests passing
```

## Compiler Milestones

### Milestone 1 - Lexical Analysis

Status: implemented.

Includes:

- token types
- token objects
- scanner
- lexer
- keyword recognition
- string parsing
- number parsing
- indentation tokens
- EOF
- lexer tests

### Milestone 2 - Syntax Analysis

Status: implemented foundation.

Includes:

- AST node hierarchy
- parser
- AST printer
- parser tests

### Milestone 3 - Semantic Analysis

Status: implemented foundation.

Includes:

- symbol table
- scope checks
- undefined variable diagnostics
- function argument checks
- semantic tests

### Milestone 4 - Code Generation

Status: implemented foundation.

Includes:

- C generation
- backend runtime helpers
- formatting/emission layer
- backend tests

### Milestone 5 - Native Compilation

Status: implemented foundation.

Includes:

- `nova build`
- `nova run`
- local C compiler invocation
- sample executable path

## Platform Milestones

### Milestone 6 - Runtime Workspace

Status: implemented foundation.

Goal:

```text
nova
  -> Nova Workspace
  -> persistent state
  -> commands
  -> module visibility
  -> diagnostics
```

Next work:

- define runtime kernel boundaries
- separate workspace state from CLI command parsing
- formalize workspace command lifecycle
- expand diagnostics from REPL/runtime checks into compiler-file execution

### Milestone 6.5 - Error Engine

Status: implemented foundation.

Includes:

- shared `NovaError` base class
- lexer, syntax, semantic, runtime, module, adapter, and external library error categories
- source/caret formatted diagnostics
- REPL exception boundaries
- NovaBook structured error results
- missing module diagnostics with available modules

### Milestone 7 - Module System

Status: Sprint 1 foundation implemented.

Goal:

```text
go analytics
  -> module registry
  -> adapter resolution
  -> dependency validation
  -> initialization
  -> Nova API exposure
```

Next work:

- define module manifest shape
- define module certification checks
- implement the first real `dataframe` module

### Milestone 8 - Standard Library Framework

Status: planned.

Goal:

Build the framework for many modules before building many modules.

Initial flagship modules:

- `analytics`
- `dataframe`
- `dashboard`
- `ai`
- `ml`

### Milestone 9 - Adapter Layer

Status: planned.

Goal:

Allow Nova APIs to stay stable while backend implementations change.

Examples:

```text
Nova DataFrame API
  -> pandas adapter
  -> Polars adapter
```

```text
Nova AI API
  -> local model adapter
  -> hosted model adapter
```

### Milestone 10 - Developer Platform

Status: future.

Includes:

- package manager
- language server
- editor integration
- Nova Studio IDE
- richer diagnostics
- documentation browser

## Product Model

Nova is three products that share one foundation:

```text
Nova
|-- Language
|-- Runtime
`-- Ecosystem
```

The language stays small.

The runtime becomes powerful.

The ecosystem becomes broad.

## Feature Gate

Before adding a feature, answer:

1. Does it simplify reading, writing, or running Nova code?
2. Does it reduce complexity somewhere else?
3. Can it be tested?
4. Does it preserve compiler/runtime/backend boundaries?
5. Does it expose a Nova concept instead of a backend implementation detail?
