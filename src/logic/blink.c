#include "blink.h"

void blink_init(blink_t *blink, uint32_t on_ms, uint32_t off_ms) {
  // a time of 0 would make the caller spin, so each state lasts at least 1 ms
  blink->on_ms = (on_ms > 0) ? on_ms : 1;
  blink->off_ms = (off_ms > 0) ? off_ms : 1;
  blink->led_on = false;
}

uint32_t blink_step(blink_t *blink) {
  blink->led_on = !blink->led_on;
  return blink->led_on ? blink->on_ms : blink->off_ms;
}
