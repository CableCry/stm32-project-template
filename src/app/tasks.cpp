#include "app.hpp"

#include "board.h"
#include "config.h"

App app;

void app_init() {
  blink_init(&app.blink, BLINK_ON_MS, BLINK_OFF_MS);
}

// Example of a task that does something in timed steps. It never waits: it
// does one step, then tells Spike how long to leave it alone.
Spike::Response task_blink() {
  uint32_t wait_ms = blink_step(&app.blink);
  board_status_led(app.blink.led_on);
  return Spike::Response::SleepMs(wait_ms);
}

// Example of a plain periodic task: runs, returns, and Spike calls it again
// one period later.
Spike::Response task_counter() {
  app.counter++;
  return Spike::Response::Continue();
}
