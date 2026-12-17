// Example logic module: an on/off pattern for a status LED.
//
// Everything in src/logic/ is plain C with no hardware in it. It takes plain
// inputs and gives plain outputs, so the same file runs on every chip and in
// the tests on the PC (test/host/). Put your maths and state machines here, and
// replace this example with your own.

#ifndef BLINK_H
#define BLINK_H

#include <stdbool.h>
#include <stdint.h>

#ifdef __cplusplus
extern "C" {
#endif

typedef struct {
  uint32_t on_ms;
  uint32_t off_ms;
  bool led_on; // what the LED should be doing right now
} blink_t;

// starts with the LED off, about to turn on
void blink_init(blink_t *blink, uint32_t on_ms, uint32_t off_ms);

// Flips the LED. Returns how many ms to wait before calling again. Nothing in
// here waits: the caller does, which on the board means Spike's SleepMs.
uint32_t blink_step(blink_t *blink);

#ifdef __cplusplus
}
#endif
#endif /* BLINK_H */
