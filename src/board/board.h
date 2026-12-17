// Everything the firmware needs from the hardware. The rest of the code only
// calls these, so it never names a pin, a timer or a HAL function, and it
// builds the same for every chip.
//
// board.cpp implements them on top of the CubeMX generated code. What differs
// between chips is in the chip_<name>.h files next to this one.
//
// To give the firmware something new from the hardware: add a function here,
// named for what it does and not for its pin, and implement it in board.cpp.
// See docs/add_a_peripheral.md.

#ifndef BOARD_H
#define BOARD_H

#include <stdbool.h>
#include <stdint.h>

#ifdef __cplusplus
extern "C" {
#endif

// clocks, pins and peripherals from CubeMX. Call once, first thing in main().
void board_init(void);

// milliseconds since start-up. Wraps after about 49 days.
uint32_t board_millis(void);

void board_status_led(bool on);

// Puts every output in its safe state and stops. Never returns. HAL failures
// end up here too (see Error_Handler in board.cpp).
void board_fail_safe(void);

#ifdef __cplusplus
}
#endif
#endif /* BOARD_H */
