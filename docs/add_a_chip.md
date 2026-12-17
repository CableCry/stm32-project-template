# Add a chip

Use this to replace the example chip with your real one, or to add a second chip to a project that
must run on two. Pick a short lower-case name for it. `mychip` is used below.

## 1. Create the CubeMX project

Open STM32CubeMX and start a project for your chip or board. Set up pins and peripherals as usual,
and give every pin your code will use a **label** (right-click the pin, Enter User Label). If the
project already has another chip, use the same labels.

In the **Project Manager** tab:

| Setting | Value | Why |
|---|---|---|
| Project Name | `mychip` | becomes the folder name |
| Project Location | this project's `cubemx` folder | so everything lands in `cubemx/mychip/` |
| Toolchain / IDE | **Makefile** | the build reads that Makefile |
| Code Generator, "Copy only the necessary library files" | selected | keeps the HAL inside the folder |
| Code Generator, "Generate peripheral initialization as a pair of '.c/.h' files per peripheral" | ticked | gives `gpio.h`, `usart.h` and so on to include |
| Code Generator, "Keep User Code when re-generating" | ticked | harmless, we never add any |
| Advanced Settings, "Do Not Generate Function Call" / "Do not generate the main()" | **not** ticked | the build needs the generated `main.c` |

Press **GENERATE CODE**. You should now have `cubemx/mychip/mychip.ioc`, a `Makefile`, `Core/` and
`Drivers/` in that folder.

## 2. Describe the chip to PlatformIO

Copy `boards/example_c092.json` to `boards/mychip.json` and change:

| Field | Set to | Where to find it |
|---|---|---|
| `build.cpu` | `cortex-m0plus`, `cortex-m3`, `cortex-m4`, `cortex-m7`, ... | the `CPU = -mcpu=...` line of the generated Makefile |
| `build.mcu` | the part number in lower case, e.g. `stm32g474ret6` | CubeMX |
| `build.product_line` | e.g. `STM32G474xx` | the `-DSTM32...` in the Makefile's `C_DEFS` |
| `build.f_cpu` | the system clock in Hz followed by `L` | CubeMX clock tab |
| `upload.maximum_size` | flash size in bytes | the generated `.ld` file, `FLASH ... LENGTH` |
| `upload.maximum_ram_size` | RAM size in bytes | the generated `.ld` file, `RAM ... LENGTH` |
| `debug.openocd_target` | e.g. `stm32g4x`, `stm32h7x`, `stm32f4x` | the family |
| `debug.jlink_device`, `debug.svd_path` | the part | only matter for debugging |

The FPU settings are not here: they are read from the Makefile.

## 3. Tell the board layer about it

Copy `src/board/chip_example_c092.h` to `src/board/chip_mychip.h` and:

- Rename the include guard.
- Include the generated headers the chip has (`main.h`, `gpio.h`, `usart.h`, ...).
- Open `cubemx/mychip/Core/Src/main.c`, find the `MX_..._Init()` calls in `main()`, and put the
  same calls in the same order into `chip_peripherals_init()`.
- Update the comment at the top with the chip's pins.

In `src/board/board.cpp`, add the chip to the list at the top:

```cpp
#if defined(CHIP_EXAMPLE_C092)
#include "chip_example_c092.h"
#elif defined(CHIP_MYCHIP)
#include "chip_mychip.h"
#else
```

## 4. Add a build for it

In `platformio.ini`, copy the `[env:example_c092]` section:

```ini
[env:mychip]
board = mychip
custom_cubemx_makefile = cubemx/mychip/Makefile
build_flags =
    ${env.build_flags}
    -D CHIP_MYCHIP
```

To make it the one `pio run` builds with no arguments, set `default_envs = mychip`.

## 5. Build

```bash
pio run -e mychip
```

A missing pin label shows up here as `'led_Pin' was not declared`: add the label in CubeMX and
regenerate.

## 6. Remove the example chip, if you are replacing it

Delete `cubemx/example_c092/`, `boards/example_c092.json`, `src/board/chip_example_c092.h`, the
`[env:example_c092]` section, and its lines in `board.cpp`.

## Notes for particular chips

- **Dual-core parts (STM32H745, H755, H747, ...).** CubeMX generates one Makefile per core, in
  `cubemx/mychip/Makefile/CM7/Makefile` and `.../CM4/Makefile`. Point `custom_cubemx_makefile` at
  the core you are building for. The generated `main()` for the first core waits for the second
  one to start; since that `main()` is not used here, nothing waits, so the second core needs
  either its own program or its boot switched off in the option bytes.
- **Chips with a data cache (Cortex-M7).** Leave the cache off until you need it, and read ST's
  notes on DMA buffers and caching before turning it on.
- **A different clock crystal.** CubeMX writes the crystal frequency into the generated
  `..._hal_conf.h`, so nothing needs setting here.
