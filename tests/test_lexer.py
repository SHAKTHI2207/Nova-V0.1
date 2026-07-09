import unittest

from compiler.frontend.lexer import Lexer, LexerError


class LexerTests(unittest.TestCase):
    def test_hello_program_tokens(self):
        source = 'say "Hello Nova"\nage = 20\nif age >= 18\n    say "Adult"\n'

        tokens = Lexer(source).scan_tokens()

        self.assertEqual(
            [token.display() for token in tokens],
            [
                "SAY",
                'STRING("Hello Nova")',
                "NEWLINE",
                "IDENTIFIER(age)",
                "EQUAL",
                "NUMBER(20)",
                "NEWLINE",
                "IF",
                "IDENTIFIER(age)",
                "GREATER_EQUAL",
                "NUMBER(18)",
                "NEWLINE",
                "INDENT",
                "SAY",
                'STRING("Adult")',
                "NEWLINE",
                "DEDENT",
                "EOF",
            ],
        )

    def test_orelse_branch_tokens(self):
        source = 'if true\n    say "yes"\norelse false\n    say "no"\n'

        tokens = Lexer(source).scan_tokens()

        self.assertEqual(
            [token.display() for token in tokens],
            [
                "IF",
                "TRUE",
                "NEWLINE",
                "INDENT",
                "SAY",
                'STRING("yes")',
                "NEWLINE",
                "DEDENT",
                "ORELSE",
                "FALSE",
                "NEWLINE",
                "INDENT",
                "SAY",
                'STRING("no")',
                "NEWLINE",
                "DEDENT",
                "EOF",
            ],
        )

    def test_while_loop_keyword_is_tokenized(self):
        source = 'while count < 5\n    say count\n'

        tokens = Lexer(source).scan_tokens()

        self.assertIn("WHILE", [token.display() for token in tokens])

    def test_comments_and_blank_lines_are_ignored(self):
        source = '# full-line comment\n\nsay "Hi" # inline comment\n'

        tokens = Lexer(source).scan_tokens()

        self.assertEqual(
            [token.display() for token in tokens],
            ["SAY", 'STRING("Hi")', "NEWLINE", "EOF"],
        )

    def test_string_escapes_preserve_display_and_literal(self):
        source = 'say "Line one\\nLine two"\n'

        tokens = Lexer(source).scan_tokens()

        self.assertEqual(tokens[1].display(), 'STRING("Line one\\nLine two")')
        self.assertEqual(tokens[1].literal, "Line one\nLine two")

    def test_rejects_tab_indentation(self):
        source = 'if true\n\tsay "bad"\n'

        with self.assertRaises(LexerError):
            Lexer(source).scan_tokens()


if __name__ == "__main__":
    unittest.main()
