// Start-up. The schedule (which task runs how often) is in
// src/app/schedule.hpp, what the tasks do is in src/app/tasks.cpp, the logic is
// in src/logic/, the numbers are in include/config.h and the hardware is in
// src/board/.

#include "spike.hpp"

#include "app.hpp"
#include "board.h"
#include "schedule.hpp"

namespace {

AppScheduler scheduler(board_millis);

} // namespace

int main() {
  // every task is registered before any interrupt that could wake one is
  // switched on, which is what Spike asks for
  bool ok = add_app_tasks(scheduler);

  board_init();
  if (!ok) {
    board_fail_safe();
  }
  app_init();

  scheduler.run(); // never returns
  board_fail_safe();
}
