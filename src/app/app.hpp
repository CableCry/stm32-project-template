// The firmware's shared state and its tasks.
//
// Spike runs the tasks one at a time and never interrupts one with another, so
// they share this struct without locks. Only data an interrupt touches needs
// care (see docs/tasks_and_spike.md).
//
// Keep the tasks in tasks.cpp thin: collect inputs, call the logic in
// src/logic/, drive outputs through src/board/board.h.

#ifndef APP_HPP
#define APP_HPP

#include "spike.hpp"

#include "blink.h"

struct App {
  blink_t blink;        // example: status LED pattern
  uint32_t counter = 0; // example: something a periodic task updates
};

extern App app;

// call once, after board_init()
void app_init();

// the tasks, registered in schedule.hpp
Spike::Response task_blink();   // sleeps between LED changes
Spike::Response task_counter(); // every COUNTER_PERIOD_MS

#endif
