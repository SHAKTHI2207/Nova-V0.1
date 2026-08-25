# Nova Runtime Workspace Architecture

Status: Design document for stabilizing the interactive runtime.

The runtime workspace is not only a REPL. It is the persistent environment where Nova code, modules, documentation, diagnostics, and future AI assistance meet.

## Runtime Shape

```text
Nova Workspace
|-- Runtime Kernel
|-- Compiler Bridge
|-- Module Manager
|-- Adapter Manager
|-- Workspace State
|-- History
|-- Diagnostics
|-- Docs
`-- Package Registry
```

## Runtime Kernel

The runtime kernel coordinates the workspace.

Responsibilities:

- route user input
- maintain session lifecycle
- coordinate compiler calls
- coordinate module loading
- own workspace state
- report runtime diagnostics

Non-responsibilities:

- lexing
- parsing
- semantic analysis
- C generation
- backend-specific compilation details

## Compiler Bridge

The runtime calls the compiler through a narrow interface.

Allowed:

```text
compile source
validate source
run compiled result
```

Not allowed:

```text
runtime directly edits AST
runtime directly emits C
runtime bypasses semantic analysis
```

## Workspace State

The workspace stores session values and metadata.

Examples:

- variables
- command history
- loaded modules
- documentation context
- diagnostics history

Workspace state belongs to the runtime, not the compiler.

## Commands

Runtime commands should use a consistent lifecycle:

```text
read input
  -> classify command
  -> validate command
  -> execute command
  -> update workspace state
  -> print result or diagnostic
```

Examples:

- `/help`
- `/version`
- `/history`
- `/clear`
- `/modules`
- `/library`
- `/exit`

## Runtime Diagnostics

The runtime should report workspace errors as Nova diagnostics, not raw Python exceptions.

Example:

```text
runtime: unknown module 'finance'
hint: run /modules to list available modules
```

## Stabilization Goals

Before adding major runtime features:

1. Extract runtime kernel responsibilities from CLI command parsing.
2. Define a stable workspace state object.
3. Define runtime diagnostics.
4. Define command handlers.
5. Define module manager integration.
6. Add certification tests for the runtime lifecycle.

