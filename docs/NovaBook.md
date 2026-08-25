# NovaBook

NovaBook is Nova's local browser notebook.

It is designed for interactive Nova code, visual outputs, and ML demos while keeping the compiler separate from the notebook application.

## Architecture

```text
NovaBook
  -> browser UI
  -> local HTTP server
  -> notebook session
  -> NovaBook kernel
  -> Nova compiler/runtime
  -> chart and ML render specs
```

NovaBook does not replace the compiler. It sits above it.

## MVP Features

- local browser application
- Nova code cells
- markdown cells
- chart cells
- ML regression demo cells
- token output
- AST output
- generated C output
- persistent session variables
- loaded module tracking

## Run

```bash
python3 -m novabook.server --no-open
```

Then open:

```text
http://127.0.0.1:8765
```

If Nova is installed in editable mode:

```bash
novabook
```

## Cell Examples

Nova:

```nova
go analytics
age = 21
say age
```

Chart:

```text
chart bar Quarterly Revenue
Q1,120
Q2,160
Q3,140
Q4,210
```

ML:

```text
ml regression
1,2
2,4
3,5
4,8
```

## Boundary

NovaBook owns:

- notebook UI
- browser API
- session state
- chart visualization specs
- ML visualization specs

The compiler owns:

- lexing
- parsing
- semantic analysis
- C generation

