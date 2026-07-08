# Nova Compiler Architecture v0.1 Alpha

Status: Draft architecture for the bootstrap compiler.

This document defines the compiler structure Nova v0.1 should implement.

The goal is not to make the first compiler clever. The goal is to make it clean enough that future versions can grow without rewriting the frontend.

## 1. Architecture Principle

Every compiler stage has one responsibility and communicates with the next stage through a well-defined data structure.

```text
Source
  -> Lexer
  -> Tokens
  -> Parser
  -> AST
  -> Semantic Analyzer
  -> Validated Program
  -> Optimizer
  -> Optimized AST
  -> C Generator
  -> C Source
  -> GCC
  -> Native Executable
```

The parser must never generate C.

The lexer must never understand syntax beyond tokenization.

The semantic analyzer must validate meaning, not emit code.

The backend must convert a validated program into target code, not decide whether the program is valid.

This separation is what allows Nova to replace the C backend with LLVM, bytecode, or another backend later.

## 2. Compiler Layers

Nova v0.1 is divided into three major layers.

```text
Frontend
  -> scanner
  -> lexer
  -> parser
  -> AST construction

Middle-End
  -> semantic analysis
  -> symbol table
  -> type checks
  -> AST optimization

Backend
  -> C generation
  -> runtime helper emission
  -> optional GCC invocation
```

## 3. Repository Layout

```text
Nova/
|-- compiler/
|   |-- frontend/
|   |   |-- keywords.py
|   |   |-- lexer.py
|   |   |-- scanner.py
|   |   |-- token.py
|   |   `-- token_type.py
|   |
|   |-- parser/
|   |   `-- parser.py
|   |
|   |-- ast/
|   |   |-- nodes.py
|   |   |-- printer.py
|   |   `-- visitor.py
|   |
|   |-- semantic/
|   |   |-- analyzer.py
|   |   |-- scope.py
|   |   |-- symbols.py
|   |   `-- types.py
|   |
|   |-- optimizer/
|   |   `-- optimizer.py
|   |
|   |-- backend/
|   |   |-- c_generator.py
|   |   `-- runtime.py
|   |
|   |-- diagnostics/
|   |   `-- errors.py
|   |
|   |-- compiler.py
|   `-- cli.py
|
|-- docs/
|-- examples/
|-- stdlib/
|-- tests/
`-- README.md
```

This tree is the target implementation layout. The v0.1 repository may create these files gradually as each compiler stage becomes ready.

## 4. Data Contracts

Each stage should accept and return explicit objects.

| Stage | Input | Output |
| --- | --- | --- |
| CLI | command-line arguments | compiler request |
| Compiler | source path and options | build result |
| Scanner | source text | characters with positions |
| Lexer | source text | token stream |
| Parser | token stream | AST |
| Semantic Analyzer | AST | semantic model and diagnostics |
| Optimizer | AST and semantic model | optimized AST |
| C Generator | optimized AST and semantic model | C source |
| GCC runner | C source path | native executable |

The compiler should pass data forward. Stages should not reach backward into earlier stages.

## 5. Components

### 5.1 CLI

File: `compiler/cli.py`

The CLI is the user entry point.

Initial commands:

```text
nova run hello.nv
nova build hello.nv
nova check hello.nv
nova version
nova help
```

v0.1 may implement only the commands needed for the bootstrap compiler, but the CLI shape should leave room for the full set.

The CLI should:

- parse command-line arguments
- call the compiler orchestrator
- print diagnostics
- return process exit codes

The CLI should not tokenize, parse, analyze, optimize, or generate C directly.

### 5.2 Compiler Orchestrator

File: `compiler/compiler.py`

The compiler orchestrator coordinates the pipeline.

Expected flow:

```text
compile(path)
  -> read source
  -> lex source
  -> parse tokens
  -> analyze AST
  -> optimize AST
  -> generate C
  -> optionally invoke GCC
  -> return result
```

The orchestrator owns pipeline order. It does not implement compiler logic itself.

Good responsibilities:

- source loading
- stage sequencing
- option handling
- stopping after fatal diagnostics
- output path decisions

Bad responsibilities:

- token recognition
- parsing grammar
- type rules
- C formatting details

### 5.3 Scanner

File: `compiler/frontend/scanner.py`

The scanner is a low-level source cursor used by the lexer.

It should track:

- current character
- next character
- line number
- column number
- absolute offset

The scanner does not produce Nova tokens. It only makes source traversal reliable.

### 5.4 Lexer

Files:

- `compiler/frontend/lexer.py`
- `compiler/frontend/keywords.py`
- `compiler/frontend/token.py`
- `compiler/frontend/token_type.py`

The lexer converts source text into tokens defined by `docs/Token_Specification.md`.

The lexer handles:

- keywords
- identifiers
- numbers
- strings
- operators
- punctuation
- comments
- newlines
- indentation
- lexer diagnostics

The lexer must not:

- build AST nodes
- check variable existence
- check types
- generate C

Primary output:

```text
TokenStream
```

Each token should contain:

- token type
- lexeme
- literal value
- source span

### 5.5 Parser

File: `compiler/parser/parser.py`

The parser converts tokens into AST nodes using the grammar in `docs/Grammar.md`.

The parser handles:

- statement structure
- expression precedence
- block structure
- function declarations
- `if` / `orelse` / `else`
- `repeat`
- parse diagnostics

The parser must not:

- check whether variables exist
- check whether functions exist
- infer or validate types
- generate C

Primary output:

```text
ProgramNode
```

### 5.6 AST

Files:

- `compiler/ast/nodes.py`
- `compiler/ast/visitor.py`
- `compiler/ast/printer.py`

The AST is the compiler's structured representation of a Nova program.

Expected v0.1 node families:

- `ProgramNode`
- `ImportNode`
- `AssignmentNode`
- `PrintNode`
- `IfNode`
- `OrelseBranch`
- `RepeatNode`
- `FunctionNode`
- `ReturnNode`
- `ExpressionStatementNode`
- `CallExpression`
- `BinaryExpression`
- `UnaryExpression`
- `Identifier`
- `NumberLiteral`
- `StringLiteral`
- `BooleanLiteral`

`nodes.py` defines the data structures.

`visitor.py` defines traversal contracts used by semantic analysis, optimization, AST printing, and code generation.

`printer.py` provides a readable debug view of AST output. It is useful for parser tests and should not be required by the compiler pipeline.

### 5.7 Semantic Analyzer

Files:

- `compiler/semantic/analyzer.py`
- `compiler/semantic/scope.py`
- `compiler/semantic/symbols.py`
- `compiler/semantic/types.py`

The semantic analyzer validates the meaning of a parsed program.

It answers questions such as:

- Does this variable exist?
- Does this function exist?
- Is this operation valid for these operand types?
- Is this `return` inside a function?
- Does this call use the right number of arguments?
- Is this scope valid?

The semantic analyzer should not generate code.

The semantic analyzer should not rewrite the AST in v0.1. It should return a semantic model beside the AST.

Expected output:

```text
SemanticModel
  -> global scope
  -> nested scopes
  -> symbol table
  -> inferred expression types
  -> diagnostics
```

### 5.8 Symbol Table and Scope

Files:

- `compiler/semantic/scope.py`
- `compiler/semantic/symbols.py`

The symbol table is the compiler's memory.

Example source:

```nova
age = 20
name = "Nova"

fn greet(person)
    say person
```

Possible global scope:

```text
GlobalScope
|-- age: Number
|-- name: String
`-- greet: Function(parameters=[person], return_type=Unknown)
```

Scopes should support:

- define symbol
- resolve symbol
- check current scope
- check parent scopes
- create child scope

v0.1 scope creators:

- program
- function body
- `if` branch
- `orelse` branch
- `else` branch
- `repeat` body

### 5.9 Type System

File: `compiler/semantic/types.py`

v0.1 types are intentionally small:

- `Number`
- `String`
- `Bool`
- `Function`
- `Unknown`
- `Void`

`Unknown` is useful during the bootstrap phase when the analyzer cannot fully infer a value yet.

`Void` represents functions that do not return a value.

### 5.10 Optimizer

File: `compiler/optimizer/optimizer.py`

The optimizer transforms a valid AST into a more efficient AST.

In v0.1, the optimizer should be a no-op:

```text
Input AST -> Output AST
```

Later examples:

```nova
2 + 3
```

can become:

```nova
5
```

and:

```nova
x = 5
say x
```

may become:

```nova
say 5
```

Optimization must happen after semantic analysis, not before.

### 5.11 C Backend

Files:

- `compiler/backend/c_generator.py`
- `compiler/backend/runtime.py`

The C backend converts a validated, optimized AST into C source.

Example:

```nova
say "Hello"
```

Generated C may begin as:

```c
printf("Hello\n");
```

The backend should:

- emit C includes
- emit runtime helpers
- emit function declarations
- emit statements
- emit expressions
- write readable generated C

The backend should not:

- parse Nova syntax
- check undefined variables
- decide expression validity

### 5.12 Runtime

File: `compiler/backend/runtime.py`

The runtime module owns C helper code used by generated output.

Instead of generating raw `printf` logic everywhere, Nova may later generate:

```c
nova_print_string("Hello");
nova_print_number(age);
```

v0.1 can keep runtime helpers minimal. The important point is ownership: reusable C helper code belongs to the backend runtime layer, not scattered throughout parser or semantic code.

### 5.13 Diagnostics

File: `compiler/diagnostics/errors.py`

Diagnostics are user-facing compiler messages.

They should include:

- file path
- line number
- column number
- message
- severity
- optional hint

Example:

```text
main.nv:5:13: expected expression after '+'
```

Diagnostics should be shared by lexer, parser, semantic analyzer, optimizer, backend, and CLI.

The first compiler may stop after the first fatal error. Later versions should collect and report multiple diagnostics.

## 6. Build Modes

Nova should support three compiler modes over time.

```text
check
  -> lex
  -> parse
  -> analyze

build
  -> lex
  -> parse
  -> analyze
  -> optimize
  -> generate C
  -> invoke GCC

run
  -> build
  -> execute native program
```

v0.1 may implement these gradually, but the compiler orchestrator should be shaped around these modes from the start.

## 7. Failure Rules

The compiler should stop at clear boundaries.

- If lexing fails, do not parse.
- If parsing fails, do not run semantic analysis.
- If semantic analysis fails, do not optimize.
- If semantic analysis fails, do not generate C.
- If C generation fails, do not invoke GCC.

This keeps error messages honest and prevents later stages from processing invalid input.

## 8. Testing Strategy

Tests should follow compiler stages.

```text
tests/
|-- test_lexer.py
|-- test_parser.py
|-- test_semantic.py
|-- test_codegen.py
`-- test_cli.py
```

Each stage should be testable without running the full compiler.

Recommended stage tests:

- lexer snapshots token streams
- parser snapshots AST shape
- semantic analyzer checks diagnostics and scopes
- optimizer checks no-op behavior in v0.1
- C generator checks generated C snippets
- CLI checks command routing and exit codes

## 9. Implementation Order

Nova v0.1 should be implemented in this order:

1. Diagnostics primitives
2. Token definitions
3. Scanner
4. Lexer
5. AST nodes and printer
6. Parser
7. Semantic scopes and symbols
8. Semantic analyzer
9. No-op optimizer
10. C generator
11. Runtime helpers
12. Compiler orchestrator
13. CLI

The order matters. Each stage should become reliable before the next stage depends on it.

## 10. Non-Goals for v0.1

The compiler architecture should leave room for these features, but v0.1 should not implement them:

- LLVM backend
- bytecode VM
- package manager
- advanced type inference
- generics
- macros
- classes
- async
- collection iteration
- self-hosting compiler
- IDE integration
