// The schedule: which task runs how often, in what order, and when it first
// starts.
//
// Kept in one place so src/main.cpp and the PC tests run exactly the same
// table. To add a task: declare it in app.hpp, write it in tasks.cpp, add a
// line here.

#ifndef SCHEDULE_HPP
#define SCHEDULE_HPP

#include "spike.hpp"

#include "app.hpp"
#include "config.h"

// the number is the most tasks it can hold
using AppScheduler = Spike::Scheduler<8>;

// Adds every task. Returns false if one did not register: more tasks than the
// scheduler holds, the same function added twice, or a period of zero.
inline bool add_app_tasks(AppScheduler &scheduler) {
  using Priority = Spike::Task::Priority;
  using Rate = Spike::Rate;

  // Tasks due at the same moment run highest priority first, and in this
  // order within a priority. Spike runs one task at a time and never
  // interrupts it, so every task must return quickly.
  bool ok = true;
  ok &= bool(scheduler.add_task(task_counter, Rate::CustomMs(COUNTER_PERIOD_MS),
                                Priority::HIGH));
  ok &= bool(scheduler.add_task(task_blink, Rate::CustomMs(1), Priority::LOW));
  return ok;
}

#endif
