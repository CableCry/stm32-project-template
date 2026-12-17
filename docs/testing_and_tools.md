# Testing and editor tools

## Tests on the PC

```bash
python scripts/host_tests.py
```

Needs `gcc` and `g++` on PATH. It compiles everything in `src/logic/` with the PC's compiler and
runs each `test/host/test_*.cpp` as its own program. These are the exact files that go on the
board, which works because `src/logic/` has no hardware in it.

**To add a test**, add a function to an existing file and a line to its table in `main()`, or copy
`test/host/test_logic.cpp` to a new `test_<something>.cpp`.

**What belongs in `src/logic/`**: anything that can be written as "given these inputs, produce
these outputs". Control loops, state machines, decoding a message, unit conversion. Pass time in as
a number instead of reading a clock. If a function has to call `board_...`, it belongs in
`src/app/`.

The more of the firmware that lives in `src/logic/`, the more of it is tested before it reaches
hardware.

## Code formatting (clang-format)

The style is in `.clang-format`: LLVM style, 2 spaces, 80 columns.

```bash
python scripts/format.py
```

```bash
python scripts/format.py --check
```

The first rewrites files in place. The second changes nothing and fails if a file is not
formatted, which is the one to use in CI. Only `src/`, `include/` and `test/` are touched.
`cubemx/` has its own `.clang-format` that switches formatting off, so "format on save" in an
editor cannot rewrite generated code either.

Most editors format on save once clang-format is installed. For a table lined up by hand, wrap it
in `// clang-format off` and `// clang-format on`.

## Code completion (clangd)

`.clangd` is set up for the firmware and for the PC tests. clangd needs to know the real compiler
flags, which it reads from `compile_commands.json`. Make that once, and again after adding files
or changing `platformio.ini`:

```bash
pio run -e example_c092 -t compiledb
```

The file is not committed, because it holds paths from your machine. With more than one chip, the
env you generate it for is the one the editor sees.

In VS Code, use the **clangd** extension and switch off the Microsoft C/C++ extension's
IntelliSense for this folder, or the two will both report errors.

## Debugging

```bash
pio debug -e example_c092
```

or the debug button in the PlatformIO VS Code extension. Breakpoints work in `src/` and in the
generated code. Remember that a breakpoint stops the whole processor: outputs stay as they were
while it is stopped.
