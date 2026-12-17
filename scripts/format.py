"""Formats our code with clang-format, using the rules in .clang-format.

    python scripts/format.py            rewrite files in place
    python scripts/format.py --check    change nothing, fail if a file is not formatted

Only src/, include/ and test/ are touched. cubemx/ and lib/ are never formatted: they are not ours.

clang-format is found on PATH, in the CLANG_FORMAT environment variable, or inside the VS Code
C/C++ extension if that is installed.
"""

import os
import shutil
import subprocess
import sys
from pathlib import Path

PROJECT = Path(__file__).resolve().parent.parent
FOLDERS = ["src", "include", "test"]
SUFFIXES = {".c", ".h", ".cpp", ".hpp"}


def find_clang_format():
    named = os.environ.get("CLANG_FORMAT")
    if named and Path(named).exists():
        return named
    on_path = shutil.which("clang-format")
    if on_path:
        return on_path
    bundled = sorted((Path.home() / ".vscode" / "extensions").glob("ms-vscode.cpptools-*/LLVM/bin/clang-format*"))
    if bundled:
        return str(bundled[-1])
    raise SystemExit("clang-format not found. Install LLVM, or set CLANG_FORMAT to the program")


def main():
    check = "--check" in sys.argv[1:]
    files = [path for folder in FOLDERS for path in sorted((PROJECT / folder).rglob("*"))
             if path.suffix in SUFFIXES]
    command = [find_clang_format(), "--style=file"]
    command += ["--dry-run", "--Werror"] if check else ["-i"]
    result = subprocess.run(command + [str(path) for path in files], cwd=PROJECT)
    if result.returncode == 0:
        print(f"{len(files)} files {'are formatted' if check else 'formatted'}")
    return result.returncode


if __name__ == "__main__":
    sys.exit(main())
