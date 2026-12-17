# Add a pin or a peripheral

The rule: the HAL is only ever called from `src/board/board.cpp`. Everything else asks for what it
wants through a function in `src/board/board.h`, named for what it does, not for its pin.

A worked example: adding a button.

## 1. Add it in CubeMX

Open `cubemx/<chip>/<chip>.ioc`. Set the pin to `GPIO_Input`, and give it the label `button`
(right-click the pin, Enter User Label). Press **GENERATE CODE**.

CubeMX has now added `button_Pin` and `button_GPIO_Port` to the generated `main.h`. With more than
one chip, do the same in each `.ioc`, with the same label.

## 2. Add its init call, if it is a new peripheral

A new GPIO pin needs nothing: `MX_GPIO_Init()` is already called.

A new peripheral (a UART, a timer, CAN) gets its own generated files and its own init function.
Open `src/board/chip_<chip>.h`, include the new header and add the call, in the order CubeMX's own
`main()` uses:

```c
#include "usart.h"

static inline void chip_peripherals_init(void) {
  MX_GPIO_Init();
  MX_USART2_UART_Init();
}
```

If the chips differ in which peripheral they use (USART1 on one, USART3 on another), give it one
name in each chip file, and use that name in `board.cpp`:

```c
#define CHIP_SERIAL huart2
```

## 3. Give the firmware a way to ask for it

In `src/board/board.h`:

```c
// true while the button is held down
bool board_button_pressed(void);
```

In `src/board/board.cpp`:

```cpp
bool board_button_pressed(void) {
  return HAL_GPIO_ReadPin(button_GPIO_Port, button_Pin) == GPIO_PIN_RESET;
}
```

Whether "pressed" is a high or a low level is a fact about the hardware, so it is decided here and
nowhere else.

## 4. Use it from a task

```cpp
Spike::Response task_button() {
  app.button_down = board_button_pressed();
  return Spike::Response::Continue();
}
```

Register the task in `src/app/schedule.hpp`.

## Interrupts

Enable the interrupt in CubeMX (NVIC tab) and regenerate. The generated `stm32xxxx_it.c` then
calls into the HAL, and the HAL calls a **callback** you provide. Write that callback in
`board.cpp`, inside its `extern "C"` block:

```cpp
void HAL_GPIO_EXTI_Falling_Callback(uint16_t pin) {
  if (pin == button_Pin && on_button != nullptr) {
    on_button();
  }
}
```

Keep it short: note what happened, wake a task, return. See
[tasks_and_spike.md](tasks_and_spike.md) for waking a task from an interrupt.

## Never

- Call a blocking HAL function from a task (`HAL_Delay`, `HAL_UART_Transmit`, `HAL_SPI_Transmit`
  without `_IT` or `_DMA`). It stops every other task until it returns.
- Edit anything under `cubemx/`. If the generated code is wrong, the `.ioc` is wrong.
- Include a HAL header outside `src/board/`.
