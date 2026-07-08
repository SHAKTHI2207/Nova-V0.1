from __future__ import annotations

import argparse
import subprocess
import sys
from pathlib import Path

from compiler import __version__
from compiler.compiler import NovaCompiler


def build_command() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="nova")
    subparsers = parser.add_subparsers(dest="command")

    build_parser = subparsers.add_parser("build", help="Compile a Nova source file to C")
    build_parser.add_argument("source", help="Path to the Nova source file")

    run_parser = subparsers.add_parser("run", help="Compile and execute a Nova source file")
    run_parser.add_argument("source", help="Path to the Nova source file")

    check_parser = subparsers.add_parser("check", help="Validate a Nova source file without building")
    check_parser.add_argument("source", help="Path to the Nova source file")

    subparsers.add_parser("version", help="Show the Nova version")
    subparsers.add_parser("help", help="Show help")
    return parser


def print_banner() -> None:
    print("╔════════════════════════════════════╗")
    print("║            Nova 0.1.0             ║")
    print("║     Simple. Readable. Compiled.   ║")
    print("╚════════════════════════════════════╝")
    print()
    print("Usage:")
    print("  nova run <file.nv>")
    print("  nova build <file.nv>")
    print("  nova check <file.nv>")
    print("  nova version")
    print("  nova help")


def main(argv: list[str] | None = None) -> int:
    if argv is None:
        argv = sys.argv[1:]

    if not argv:
        print_banner()
        return 0

    if argv[0] in {"-h", "--help", "help"}:
        build_command().print_help()
        return 0

    if argv[0] == "version":
        print(f"Nova {__version__} Bootstrap")
        return 0

    parser = build_command()
    args = parser.parse_args(argv)

    if args.command is None:
        print_banner()
        return 0

    source_path = Path(args.source)
    if not source_path.exists():
        print(f"error: source file '{source_path}' not found", file=sys.stderr)
        return 1

    compiler = NovaCompiler()

    if args.command == "check":
        compiler.validate_file(source_path)
        print(f"Checked {source_path}")
        return 0

    generated_c = compiler.compile_file(source_path)
    output_path = source_path.with_suffix(".c")
    output_path.write_text(generated_c)

    if args.command == "build":
        print(f"Built {source_path} -> {output_path}")
        return 0

    if args.command == "run":
        binary_path = source_path.with_suffix("")
        compile_result = subprocess.run(["cc", str(output_path), "-o", str(binary_path)], capture_output=True, text=True)
        if compile_result.returncode != 0:
            print(compile_result.stderr, file=sys.stderr)
            return compile_result.returncode
        run_result = subprocess.run([str(binary_path)], capture_output=True, text=True)
        if run_result.returncode != 0:
            print(run_result.stderr, file=sys.stderr)
            return run_result.returncode
        print(run_result.stdout, end="")
        return 0

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
