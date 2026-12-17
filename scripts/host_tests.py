"""Builds and runs the logic tests on the PC. Needs gcc and g++ on PATH.

    python scripts/host_tests.py

Everything in src/logic/ is plain C or C++ with no hardware in it, so the exact files that go on
the board are compiled here. Each test/host/test_*.cpp becomes its own program, linked with all of
src/logic/.
"""

import shutil
import subprocess
import sys
from pathlib import Path

PROJECT = Path(__file__).resolve().parent.parent
BUILD = PROJECT / ".pio" / "host_tests"
INCLUDES = [PROJECT / "include", PROJECT / "src" / "logic"]
FLAGS = ["-O1", "-g", "-Wall", "-Wextra"] + [f"-I{path}" for path in INCLUDES]


def run(command):
    result = subprocess.run([str(part) for part in command], capture_output=True, text=True)
    if result.returncode != 0:
        print(result.stdout + result.stderr)
        raise SystemExit(f"failed: {' '.join(str(part) for part in command[:3])} ...")
    if result.stderr.strip():
        print(result.stderr)


def compile_one(compilers, source):
    target = BUILD / (source.stem + ".o")
    if source.suffix == ".c":
        run([compilers["c"], "-std=gnu11", *FLAGS, "-c", source, "-o", target])
    else:
        run([compilers["c++"], "-std=gnu++17", *FLAGS, "-c", source, "-o", target])
    return target


def main():
    compilers = {"c": shutil.which("gcc"), "c++": shutil.which("g++")}
    if not all(compilers.values()):
        raise SystemExit("gcc and g++ are needed on PATH to run the host tests")
    BUILD.mkdir(parents=True, exist_ok=True)

    logic = sorted((PROJECT / "src" / "logic").glob("*.c")) + sorted((PROJECT / "src" / "logic").glob("*.cpp"))
    logic_objects = [compile_one(compilers, source) for source in logic]

    tests = sorted((PROJECT / "test" / "host").glob("test_*.cpp"))
    if not tests:
        raise SystemExit("no tests found in test/host/ (files must be named test_*.cpp)")

    worst = 0
    for test in tests:
        program = BUILD / (test.stem + (".exe" if sys.platform == "win32" else ""))
        run([compilers["c++"], *logic_objects, compile_one(compilers, test), "-o", program])
        print(f"--- {test.stem}", flush=True)
        worst = max(worst, subprocess.run([str(program)]).returncode)
    return worst


if __name__ == "__main__":
    sys.exit(main())
