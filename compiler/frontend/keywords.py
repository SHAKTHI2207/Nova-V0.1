from .token_type import TokenType


KEYWORDS = {
    "say": TokenType.SAY,
    "go": TokenType.GO,
    "if": TokenType.IF,
    "orelse": TokenType.ORELSE,
    "else": TokenType.ELSE,
    "repeat": TokenType.REPEAT,
    "while": TokenType.WHILE,
    "fn": TokenType.FN,
    "return": TokenType.RETURN,
    "true": TokenType.TRUE,
    "false": TokenType.FALSE,
    "and": TokenType.AND,
    "or": TokenType.OR,
    "not": TokenType.NOT,
    "in": TokenType.IN,
}

