Nova CLI Contract (v0.3)
========================

Top-level commands:

- `nova` — start interactive REPL
- `nova run <file.nv>` — compile and execute a Nova source file
- `nova build <file.nv>` — compile a Nova source file to C
- `nova check <file.nv>` — validate a Nova source file without building
- `nova version` — print the Nova version
- `nova help` — show CLI help

REPL interactive commands (aliases supported):

- `/help` or `/?` — show help
- `/version` or `/ver` — version
- `/modules` or `/m` — list loaded modules
- `/library <module>` — inspect a module
- `/clear` or `/c` — clear workspace state
- `/history` or `/hs` — show REPL history
- `/exit` or `/quit` — leave the REPL

Behavioral contract:

- `nova` with no arguments must start the REPL and preserve session state across evaluations.
- CLI commands must return exit codes: `0` success, non-zero error for failures.
- Errors printed from CLI should use the Nova error engine formatting (no raw Python tracebacks).
