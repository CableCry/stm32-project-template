// Example chip: STM32C092RCT6 on a NUCLEO-C092RC.
// Generated code: cubemx/example_c092/ (example_c092.ioc).
//
// status LED   PA5 (LD1 on the Nucleo), labelled "led" in CubeMX
// clock        12 MHz from the internal oscillator
//
// One file like this per chip. It names the CubeMX headers the chip has and
// lists its MX_ init calls. Keep the pin labels in CubeMX the same on every
// chip ("led" here): board.cpp uses the names CubeMX makes from them
// (led_Pin, led_GPIO_Port), which is how one board.cpp serves all chips.

#ifndef CHIP_EXAMPLE_C092_H
#define CHIP_EXAMPLE_C092_H

#include "main.h"
#include "gpio.h"

// The same calls, in the same order, as the main() CubeMX generated in
// cubemx/example_c092/Core/Src/main.c. After adding a peripheral in CubeMX,
// add its MX_ call here.
static inline void chip_peripherals_init(void) {
  MX_GPIO_Init();
}

#endif /* CHIP_EXAMPLE_C092_H */
