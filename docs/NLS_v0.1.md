# Nova Language Specification v0.1 Alpha

Codename: Nova

Version: 0.1 Alpha

Status: Draft specification for the bootstrap compiler.

## 1. Purpose

Nova is a minimal, readable, compiled programming language that generates C code.

Every feature must make code simpler to read, simpler to write, or faster to run. If it does not satisfy at least one of those goals, it does not belong in Nova.

Nova v0.1 is intentionally small. The compiler comes first, and the language surface is limited to features required for readable beginner-to-intermediate programs.

## 2. Source Files

Nova source files use the `.nv` extension.

```nova
say "Hello World"
```

The v0.1 compiler reads one entry file and may resolve imported modules through `go` statements.

## 3. Program Structure

A Nova program is a sequence of statements.

Statements are separated by newlines. Blocks are indentation-based.

```nova
age = 20

if age >= 18
    say "Adult"
orelse age >= 13
    say "Teen"
else
    say "Child"
```

Top-level statements may include:

- imports
- variable assignments
- function declarations
- expression statements
- `say`
- `if` / `orelse` / `else`
- `repeat`
- `return`

## 4. Comments

Line comments begin with `#` and continue to the end of the line.

```nova
# Print a greeting
say "Hello"
```

Comments are ignored by the lexer.

## 5. Identifiers

Identifiers name variables, functions, parameters, and imported modules.

An identifier must begin with a letter or underscore and may contain letters, digits, and underscores.

```nova
name
user_age
_internal
value2
```

Identifiers are case-sensitive.

The following names are reserved keywords and cannot be used as identifiers:

```text
and
else
false
fn
go
if
in
not
or
orelse
repeat
return
say
true
```

## 6. Types

Nova v0.1 supports three primitive runtime value categories:

- numbers
- strings
- booleans

The v0.1 language does not require explicit type annotations. Semantic analysis may infer enough information to reject clearly invalid operations, but full static typing is reserved for a later version.

### 6.1 Numbers

Numbers may be integers or decimals.

```nova
age = 20
price = 19.99
```

The C backend may initially represent all Nova numbers as `double` for implementation simplicity.

### 6.2 Strings

Strings are enclosed in double quotes.

```nova
name = "Shakthi"
```

Supported escape sequences:

```text
\\
\"
\n
\t
\r
```

### 6.3 Booleans

Booleans are represented by the literals `true` and `false`.

```nova
is_ready = true
```

## 7. Imports

Imports use the `go` keyword.

```nova
go math
go "./utils"
```

The compiler only parses `go module_name` or `go "module_path"`.

Meaning is delegated to the module loader:

- standard library modules, such as `go math`
- future third-party packages, such as `go numpy`
- local modules, such as `go "./utils"`

The parser must not hard-code knowledge of any particular module name.

## 8. Variables

Variables are created by assignment.

```nova
age = 20
name = "Shakthi"
```

Assignments bind a name in the current scope. Reassignment is allowed.

```nova
count = 1
count = count + 1
```

Using a variable before assignment is a semantic error.

## 9. Expressions

Expressions produce values.

Supported expression forms:

- literals
- identifiers
- unary expressions
- binary expressions
- grouped expressions
- function calls

```nova
total = price * quantity
message = "Hello " + name
is_adult = age >= 18
```

### 9.1 Arithmetic Operators

```text
+   addition
-   subtraction
*   multiplication
/   division
%   remainder
```

Numeric arithmetic is supported.

String concatenation with `+` is supported when both operands are strings.

### 9.2 Comparison Operators

```text
==  equal
!=  not equal
<   less than
<=  less than or equal
>   greater than
>=  greater than or equal
```

Comparisons produce booleans.

### 9.3 Logical Operators

```text
and
or
not
```

Logical operators operate on booleans.

## 10. Printing

The `say` statement prints a value followed by a newline.

```nova
say "Hello World"
say age
say "Age:"
say age
```

The C backend lowers `say` into `printf` or a small runtime helper.

## 11. Conditionals

Nova supports `if`, zero or more `orelse` branches, and an optional `else`.

```nova
if age >= 18
    say "Adult"
orelse age >= 13
    say "Teen"
else
    say "Child"
```

Each `if` and `orelse` condition must evaluate to a boolean.

## 12. Loops

`repeat` executes a block a fixed number of times.

```nova
repeat 5
    say "Hello"
```

The repeat count must be numeric. The compiler may reject non-integer literals in v0.1.

## 13. Functions

Functions are declared with `fn`.

```nova
fn greet(name)
    say "Hello"
    say name

greet("Nova")
```

Functions may return a value with `return`.

```nova
fn add(a, b)
    return a + b

result = add(2, 3)
```

If no `return` statement runs, the function returns no value.

`return` is the v0.1 function-exit keyword. It is intentionally conventional for the bootstrap compiler because it keeps generated C behavior direct and obvious. Alternative Nova-native verbs such as `give` or `back` may be reconsidered before the language reaches stability.

Function names are scoped at the module level in v0.1.

Calling an undefined function is a semantic error.

## 14. Scopes

Nova v0.1 has lexical scopes.

New scopes are introduced by:

- function bodies
- `if`, `orelse`, and `else` blocks
- `repeat` blocks

Names declared in an outer scope are visible in inner scopes.

## 15. Errors

The compiler should report readable errors with:

- file path
- line number
- column number
- short message

Example:

```text
examples/hello.nv:3:5: undefined variable 'name'
```

The first compiler may stop after the first error. Later versions should collect multiple diagnostics.

## 16. Out of Scope for v0.1

The following features are intentionally excluded:

- classes
- async
- generics
- macros
- package manager
- ownership model
- native backend
- self-hosting compiler
- advanced type system
- collection literals
- collection iteration
- full standard library
