# Nova Token Specification v0.1 Alpha

This document defines every token recognized by the Nova v0.1 lexer.

The lexer converts `.nv` source text into a stream of tokens consumed by the parser.

## 1. Token Model

Each token should carry:

- token type
- raw lexeme
- literal value, when applicable
- line number
- column number

Example:

```text
Token(type=SAY, lexeme="say", literal=None, line=1, column=1)
Token(type=STRING, lexeme="\"Hello\"", literal="Hello", line=1, column=5)
Token(type=EOF, lexeme="", literal=None, line=1, column=12)
```

## 2. Keywords

Keywords are reserved words with fixed meaning.

| Lexeme | Token Type | Meaning |
| --- | --- | --- |
| `and` | `AND` | logical and |
| `else` | `ELSE` | conditional alternative |
| `false` | `FALSE` | boolean false |
| `fn` | `FN` | function declaration |
| `go` | `GO` | import statement |
| `if` | `IF` | conditional |
| `in` | `IN` | reserved for future membership syntax |
| `not` | `NOT` | logical negation |
| `or` | `OR` | logical or |
| `orelse` | `ORELSE` | conditional alternative with a condition |
| `repeat` | `REPEAT` | fixed-count loop |
| `return` | `RETURN` | function return |
| `say` | `SAY` | print statement |
| `true` | `TRUE` | boolean true |

Keyword matching is case-sensitive.

## 3. Identifiers

| Token Type | Pattern |
| --- | --- |
| `IDENTIFIER` | `[A-Za-z_][A-Za-z0-9_]*` |

Examples:

```text
name
user_age
_value
count2
```

If an identifier lexeme matches a keyword, the lexer emits the keyword token instead of `IDENTIFIER`.

## 4. Literals

### 4.1 Numbers

| Token Type | Pattern |
| --- | --- |
| `NUMBER` | `[0-9]+(\.[0-9]+)?` |

Examples:

```text
0
42
19.99
```

The literal value should be stored as an integer when no decimal point is present and as a floating-point value when a decimal point is present. The initial C backend may normalize both to `double`.

Invalid number examples:

```text
12.
.5
1.2.3
```

### 4.2 Strings

| Token Type | Pattern |
| --- | --- |
| `STRING` | double-quoted string |

Strings begin and end with `"`.

Supported escape sequences:

| Escape | Value |
| --- | --- |
| `\\` | backslash |
| `\"` | double quote |
| `\n` | newline |
| `\t` | tab |
| `\r` | carriage return |

Example:

```nova
"Hello"
"Line one\nLine two"
"She said \"Nova\""
```

Unterminated strings are lexer errors.

## 5. Operators

### 5.1 Arithmetic Operators

| Lexeme | Token Type |
| --- | --- |
| `+` | `PLUS` |
| `-` | `MINUS` |
| `*` | `STAR` |
| `/` | `SLASH` |
| `%` | `PERCENT` |

### 5.2 Assignment Operator

| Lexeme | Token Type |
| --- | --- |
| `=` | `EQUAL` |

### 5.3 Comparison Operators

| Lexeme | Token Type |
| --- | --- |
| `==` | `EQUAL_EQUAL` |
| `!=` | `BANG_EQUAL` |
| `<` | `LESS` |
| `<=` | `LESS_EQUAL` |
| `>` | `GREATER` |
| `>=` | `GREATER_EQUAL` |

The lexer must prefer the longest valid operator. For example, `==` is one `EQUAL_EQUAL` token, not two `EQUAL` tokens.

## 6. Delimiters and Punctuation

| Lexeme | Token Type |
| --- | --- |
| `(` | `LEFT_PAREN` |
| `)` | `RIGHT_PAREN` |
| `[` | `LEFT_BRACKET` |
| `]` | `RIGHT_BRACKET` |
| `,` | `COMMA` |

`LEFT_BRACKET` and `RIGHT_BRACKET` are reserved frontend tokens in v0.1. The parser should not accept collection literals until collections become part of the language.

## 7. Layout Tokens

Nova uses newlines and indentation as syntax.

| Token Type | Meaning |
| --- | --- |
| `NEWLINE` | logical line break |
| `INDENT` | block indentation increased |
| `DEDENT` | block indentation decreased |
| `EOF` | end of file |

Rules:

- Emit `NEWLINE` at the end of each logical statement line.
- Ignore blank lines.
- Ignore comment-only lines.
- Emit `INDENT` when the next non-empty line has greater indentation than the current block.
- Emit one or more `DEDENT` tokens when indentation decreases.
- Emit final `DEDENT` tokens before `EOF` until the indentation stack returns to zero.
- Reject tabs used for indentation in v0.1.

## 8. Comments and Whitespace

Line comments start with `#` and continue to the end of the line.

```nova
# This is a comment
say "Hello" # This is also a comment
```

Spaces inside a line separate tokens but are otherwise ignored.

Whitespace inside strings is preserved.

## 9. Lexer Errors

The lexer should report:

- unexpected character
- unterminated string
- invalid escape sequence
- invalid number literal
- tab indentation
- inconsistent dedent

Each error should include file, line, column, and a concise message.

Example:

```text
examples/main.nv:4:9: unterminated string literal
```

## 10. Token List

```text
AND
BANG_EQUAL
COMMA
DEDENT
ELSE
EOF
EQUAL
EQUAL_EQUAL
FALSE
FN
GO
GREATER
GREATER_EQUAL
IDENTIFIER
IF
IN
INDENT
LEFT_BRACKET
LEFT_PAREN
LESS
LESS_EQUAL
MINUS
NEWLINE
NOT
NUMBER
OR
ORELSE
PERCENT
PLUS
REPEAT
RETURN
RIGHT_BRACKET
RIGHT_PAREN
SAY
SLASH
STAR
STRING
TRUE
```

## 11. Example Tokenization

Source:

```nova
if age >= 18
    say "Adult"
orelse age >= 13
    say "Teen"
else
    say "Child"
```

Tokens:

```text
IF
IDENTIFIER("age")
GREATER_EQUAL
NUMBER(18)
NEWLINE
INDENT
SAY
STRING("Adult")
NEWLINE
DEDENT
ORELSE
IDENTIFIER("age")
GREATER_EQUAL
NUMBER(13)
NEWLINE
INDENT
SAY
STRING("Teen")
NEWLINE
DEDENT
ELSE
NEWLINE
INDENT
SAY
STRING("Child")
NEWLINE
DEDENT
EOF
```
