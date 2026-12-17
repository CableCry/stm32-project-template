# How it works: CubeMX as a library

## The problem this solves

STM32CubeMX generates the pin setup, clock setup and HAL for a chip. Normally you then write your
code *inside* the files it generated, between `USER CODE BEGIN` and `USER CODE END` comments. That
has three costs:

- Regenerating can throw away code that was not exactly between the markers.
- Your logic ends up spread through generated files, mixed with code you did not write.
- Moving to another chip means carrying your code out of one generated project into another.

Here, CubeMX's output is treated as a **library**: a folder we compile but never open. Our code
lives somewhere else and calls into it.

## The two halves

```
cubemx/<chip>/     owned by CubeMX. Generated from the .ioc. Never edited by hand.
src/, include/     owned by us. Never touched by CubeMX.
```

Because neither side writes into the other's folder, regenerating can never overwrite our code,
and nothing we do can be broken by a regenerate.

## How the build joins them

PlatformIO builds the project, with **no framework selected**. A framework (`stm32cube`,
`arduino`) would bring its own copy of the HAL, and two HALs would clash. Without one, the only
HAL is the one CubeMX generated.

`scripts/cubemx_lib.py` runs at the start of every build and does the joining:

1. **It reads the Makefile CubeMX wrote** in `cubemx/<chip>/`. That Makefile lists exactly what
   belongs to the generated project: the source files, the include folders, the `-D` defines, the
   FPU flags and the linker script. Using it as the list means adding a peripheral in CubeMX and
   regenerating is all it takes for the build to pick it up.
2. **It compiles those files as they are**, with warnings switched off for them (they are not ours
   to fix).
3. **It makes the include folders and defines visible to our code too**, so `src/board/` can
   include `main.h`, `gpio.h` and the HAL.
4. **It hands the linker script to the linker.**

`platformio.ini` tells it which Makefile to use, one line per chip:

```ini
custom_cubemx_makefile = cubemx/example_c092/Makefile
```

## The two renames

CubeMX's `main.c` contains things we need (`SystemClock_Config`) and two things we must replace.
Neither is edited. They are renamed **while compiling**, with `-D` flags applied to that one file:

| In CubeMX's main.c | Compiled as | Why |
|---|---|---|
| `main()` | `cubemx_main()` | So the program starts in our `src/main.cpp`. Theirs is never called. |
| `Error_Handler()` | `cubemx_Error_Handler()` | Theirs stops the processor and leaves the outputs as they were. Ours, in `src/board/board.cpp`, puts the outputs in a safe state first. Every HAL file that calls `Error_Handler()` now reaches ours. |

Since CubeMX's `main()` no longer runs, something else has to do what it did. That is
`board_init()` in `src/board/board.cpp`, which calls the same generated functions in the same
order: `HAL_Init()`, `SystemClock_Config()`, then each `MX_..._Init()`.

## Why the files are linked one by one, not as an archive

"Library" here means "code we do not edit", not a `.a` file. The generated objects are linked
directly. The reason is how linkers treat archives: a file inside one is only used if something is
still missing. The startup code defines every interrupt handler as a weak default, so nothing is
ever missing, and the linker would leave the real handlers in `stm32xxxx_it.c` out. Linking the
objects directly avoids that.

## Where the chip-specific parts live

| What | Where |
|---|---|
| Pins, clocks, peripherals | `cubemx/<chip>/<chip>.ioc`, edited in CubeMX |
| CPU type, flash and RAM size, debugger settings | `boards/<chip>.json` |
| Which CubeMX headers and `MX_` calls the chip has | `src/board/chip_<chip>.h` |
| Which chip a build is for | the `[env:<chip>]` section in `platformio.ini` |

Everything else is the same for every chip. `src/board/board.cpp` is the only file that calls the
HAL, and it reaches pins through the names CubeMX makes from pin labels (`led_Pin`,
`led_GPIO_Port`). Keeping the labels the same on every chip is what lets one `board.cpp` serve all
of them.

## The layers

```
src/main.cpp          start-up
src/app/              tasks: collect inputs, call the logic, drive outputs
src/logic/            the logic: plain C, no hardware, tested on the PC
src/board/board.h     what the firmware can ask of the hardware
src/board/board.cpp   how, using the HAL
cubemx/<chip>/        the HAL and the generated setup
```

Each layer only calls the one below it. `src/logic/` calls nothing at all, which is why it can be
compiled and tested on a PC.

## What is committed

The generated code under `cubemx/` **is committed**. A fresh clone builds without CubeMX
installed, and a diff after regenerating shows exactly what CubeMX changed.

## Regenerating

After changing a `.ioc`, either press GENERATE CODE in CubeMX, or:

```bash
python scripts/cubemx_generate.py
```

Both do the same thing. The script is useful for checking that the `.ioc` and the committed code
still match.
