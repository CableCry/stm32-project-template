// The only file that touches the HAL. It sits on the CubeMX generated code in
// cubemx/<chip>/, which is compiled as it is and never edited
// (see scripts/cubemx_lib.py and docs/how_it_works.md).

#include "board.h"

// One line per chip. The -D CHIP_... comes from the chip's section in
// platformio.ini.
#if defined(CHIP_EXAMPLE_C092)
#include "chip_example_c092.h"
#else
#error "no chip selected: add -D CHIP_<NAME> to the env in platformio.ini"
#endif

// generated in cubemx/<chip>/.../main.c, which has no header for it
extern "C" void SystemClock_Config(void);

namespace {

void write_pin(GPIO_TypeDef *port, uint16_t pin, bool high) {
  HAL_GPIO_WritePin(port, pin, high ? GPIO_PIN_SET : GPIO_PIN_RESET);
}

} // namespace

extern "C" {

void board_init(void) {
  // the same three steps CubeMX's own main() starts with
  HAL_Init();
  SystemClock_Config();
  chip_peripherals_init();

  // outputs to their safe state before anything else runs
  board_status_led(false);
}

uint32_t board_millis(void) {
  return HAL_GetTick();
}

void board_status_led(bool on) {
  write_pin(led_GPIO_Port, led_Pin, on);
}

void board_fail_safe(void) {
  __disable_irq();
  // Put every output that can do harm in its safe state here: motors
  // stopped, relays released, heaters off.
  board_status_led(true);
  for (;;) {
  }
}

// CubeMX's own Error_Handler only stops the processor, leaving the outputs as
// they were. scripts/cubemx_lib.py compiles that one under another name, so
// every HAL failure lands here instead.
void Error_Handler(void) {
  board_fail_safe();
}

} // extern "C"
