# Tasks and the Spike scheduler

Spike (`lib/Embedded-Library/spike/spike.hpp`) runs your functions on a schedule. It is not an
RTOS: tasks take turns, and one is never interrupted by another. Its own README covers every
feature. This page is what you need for this project.

## Add a task

1. Declare it in `src/app/app.hpp`:

   ```cpp
   Spike::Response task_sample();
   ```

2. Write it in `src/app/tasks.cpp`. Keep it thin: read inputs, call `src/logic/`, drive outputs.

   ```cpp
   Spike::Response task_sample() {
     app.reading = board_read_sensor();
     return Spike::Response::Continue();
   }
   ```

3. Give it a line in `src/app/schedule.hpp`:

   ```cpp
   ok &= bool(scheduler.add_task(task_sample, Rate::Hz100, Priority::NORMAL));
   ```

## The three choices

**How often**

| Rate | Meaning |
|---|---|
| `Rate::Hz1000`, `Hz500`, `Hz200`, `Hz100`, `Hz50`, `Hz10`, `Hz1` | repeats at that frequency |
| `Rate::CustomMs(ms)` | repeats every `ms` milliseconds |
| `Rate::OneShot(ms)` | runs once after `ms` |
| `Rate::Event()` | runs when something calls `trigger()`, usually an interrupt |

The clock is in whole milliseconds, so 1 kHz is the fastest.

**Priority**: `CRITICAL`, `HIGH`, `NORMAL`, `LOW`. When several tasks are due together the highest
goes first. Within a priority they run in the order they were added.

**What to return**

| Return | Meaning |
|---|---|
| `Response::Continue()` | carry on with the normal schedule |
| `Response::SleepMs(ms)` | call me again in `ms` |
| `Response::Disable()` | stop until re-enabled |

A fourth argument to `add_task` delays a task's first run by that many ms. Use it to keep tasks
with the same period off the same millisecond.

## The rules that come from having no RTOS

**A task must never wait.** No `HAL_Delay`, no blocking sends, no `while` waiting on a flag. While
one task runs, nothing else can. If a task needs time to pass, it returns `SleepMs` and remembers
where it was. `task_blink` in `src/app/tasks.cpp` is the smallest example, and anything done in
steps (a sequence of outputs with delays between) follows the same shape:

```cpp
Spike::Response task_sequence() {
  static int step = 0;
  switch (step) {
  case 0:
    board_valve(true);
    step = 1;
    return Spike::Response::SleepMs(150);
  case 1:
    board_valve(false);
    step = 0;
    return Spike::Response::Continue();
  }
  return Spike::Response::Continue();
}
```

**Tasks share data without locks.** Because they never interrupt each other, the `app` struct
needs no mutexes.

**Spike drops a run it could not start in time.** If a task is still a whole period late when it
finishes, Spike skips ahead and does not catch up. Code that counts time by counting how often it
was called will then run slow. If timing matters, measure time with `board_millis()` and act on how
much has really passed.

**Slow tasks delay fast ones.** A task that takes 3 ms makes every 1 ms task late by up to 3 ms.
Keep tasks short, and spread same-period tasks out with start delays.

## Interrupts

Only two Spike calls are safe inside an interrupt: `trigger(handle)` and `stop()`.

To run a task when an interrupt fires:

1. Register it with `Rate::Event()` and keep the handle `add_task` returns.
2. In the interrupt callback (in `src/board/board.cpp`), store what arrived and call
   `scheduler.trigger(handle)`.
3. The task runs on the scheduler's next pass.

Two things to design for:

- **Triggers merge.** Several interrupts before the task runs become one run. If each one carried
  data, the interrupt must put it in a queue and the task must empty the whole queue.
- **Data shared with an interrupt needs care.** A value the interrupt writes and a task reads
  should be a single word (`volatile uint32_t`), or a queue with one writer and one reader.

Register every task before switching on the interrupts that trigger them. `src/main.cpp` does this
by adding tasks before `board_init()`.
