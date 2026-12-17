# PlatformIO pre-script: builds the CubeMX output as a library next to our code.
#
# CubeMX owns everything under cubemx/<chip>/ and we never edit it. The Makefile
# CubeMX writes there is the list of what belongs to the library: its source
# files, include folders, defines, CPU flags and linker script. This script
# reads that Makefile, so regenerating from the .ioc is all it takes to pick up
# a new peripheral.
#
# Two renames are made while compiling, never to the files. CubeMX's main() is
# compiled as cubemx_main, so the program starts in src/main.cpp, and its
# Error_Handler() as cubemx_Error_Handler, so HAL failures reach the one in
# src/board/board.cpp that puts the outputs in a safe state. Our board file
# calls the generated HAL_Init / SystemClock_Config / MX_*_Init functions itself.
#
# platformio.ini says which Makefile to use:  custom_cubemx_makefile = ...

import os
import re

Import("env")  # noqa: F821  (provided by PlatformIO/SCons)

# `pio run -t compiledb` then lists the toolchain's own headers too, so clangd finds <cstdint> and
# friends without extra setup (see .clangd)
env.Replace(COMPILATIONDB_INCLUDE_TOOLCHAIN=True)  # noqa: F821

makefile_option = env.GetProjectOption("custom_cubemx_makefile", "")  # noqa: F821
if not makefile_option:
    # host builds (the native test env) have no CubeMX library
    Return()  # noqa: F821

project_dir = env.subst("$PROJECT_DIR")  # noqa: F821
makefile = os.path.join(project_dir, makefile_option)
makefile_dir = os.path.dirname(makefile)

if not os.path.isfile(makefile):
    raise SystemExit(
        "cubemx_lib: %s not found. Generate the code first: "
        "python scripts/cubemx_generate.py" % makefile)


def read_variables(path):
    """NAME = value pairs of a Makefile, with backslash continuations joined."""
    text = open(path, encoding="utf-8", errors="replace").read()
    text = re.sub(r"\\\r?\n", " ", text)
    found = {}
    for line in text.splitlines():
        match = re.match(r"^([A-Za-z_][\w-]*)\s*[:+]?=\s*(.*)$", line)
        if match:
            found.setdefault(match.group(1), match.group(2).strip())
    return found


def in_makefile_dir(relative):
    return os.path.normpath(os.path.join(makefile_dir, relative))


variables = read_variables(makefile)

sources = variables.get("C_SOURCES", "").split() + variables.get("ASM_SOURCES", "").split()
includes = [in_makefile_dir(flag[2:]) for flag in variables.get("C_INCLUDES", "").split()
            if flag.startswith("-I")]
defines = [flag[2:] for flag in variables.get("C_DEFS", "").split() if flag.startswith("-D")]
# -mfpu and -mfloat-abi have to match in every object and at link time. The
# CPU itself comes from the PlatformIO board file (boards/*.json).
machine_flags = variables.get("FPU", "").split() + variables.get("FLOAT-ABI", "").split()
linker_script = in_makefile_dir(variables["LDSCRIPT"])

if not sources:
    raise SystemExit("cubemx_lib: no C_SOURCES in %s" % makefile)

# Seen by our code too: board files include main.h, gpio.h and the HAL.
env.Append(  # noqa: F821
    CPPPATH=includes,
    CPPDEFINES=defines,
    CCFLAGS=machine_flags + ["$CUBEMX_ONLY_FLAGS"],
    ASFLAGS=machine_flags,
    LINKFLAGS=machine_flags + ["-specs=nano.specs", "-specs=nosys.specs"],
)
env.Replace(LDSCRIPT_PATH=linker_script, CUBEMX_ONLY_FLAGS=[])  # noqa: F821

# Compiled one by one as plain objects, not an archive: the linker only takes
# an archive member when something is missing, and it would never pick the
# real interrupt handlers over the weak defaults in the startup file.
objects = []
for source in sources:
    path = in_makefile_dir(source)
    name = os.path.splitext(os.path.basename(path))[0]
    only_here = ["-w"]  # generated code and the HAL: their warnings are not ours to fix
    if os.path.basename(path) == "main.c":
        only_here += ["-Dmain=cubemx_main", "-DError_Handler=cubemx_Error_Handler"]
    objects.append(env.Object(  # noqa: F821
        target=os.path.join("$BUILD_DIR", "cubemx", name),
        source=path,
        CUBEMX_ONLY_FLAGS=only_here))

env.Append(PIOBUILDFILES=objects)  # noqa: F821

print("cubemx_lib: %d files from %s" % (len(sources), os.path.relpath(makefile_dir, project_dir)))
