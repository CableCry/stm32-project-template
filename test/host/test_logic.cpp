// Tests for src/logic/, run on the PC with: python scripts/host_tests.py
//
// Every file here named test_*.cpp becomes its own test program, linked with
// everything in src/logic/. Copy this file to start a new one.

#include <cstdint>
#include <cstdio>

#include "blink.h"
#include "config.h"

static int failures = 0;
static int checks = 0;

#define CHECK(condition)                                                       \
  do {                                                                         \
    checks++;                                                                  \
    if (!(condition)) {                                                        \
      failures++;                                                              \
      std::printf("  FAILED %s:%d  %s\n", __FILE__, __LINE__, #condition);     \
    }                                                                          \
  } while (0)

static void blink_alternates_with_the_right_times() {
  blink_t blink;
  blink_init(&blink, 100, 900);
  CHECK(!blink.led_on);

  CHECK(blink_step(&blink) == 100);
  CHECK(blink.led_on);
  CHECK(blink_step(&blink) == 900);
  CHECK(!blink.led_on);
  CHECK(blink_step(&blink) == 100);
  CHECK(blink.led_on);
}

static void blink_never_asks_for_a_zero_wait() {
  // a wait of 0 would make the task that calls it run flat out
  blink_t blink;
  blink_init(&blink, 0, 0);
  CHECK(blink_step(&blink) >= 1);
  CHECK(blink_step(&blink) >= 1);
}

static void configured_times_are_usable() {
  CHECK(BLINK_ON_MS > 0);
  CHECK(BLINK_OFF_MS > 0);
}

int main() {
  struct {
    const char *name;
    void (*run)();
  } tests[] = {
      {"blink_alternates_with_the_right_times",
       blink_alternates_with_the_right_times},
      {"blink_never_asks_for_a_zero_wait", blink_never_asks_for_a_zero_wait},
      {"configured_times_are_usable", configured_times_are_usable},
  };

  int count = 0;
  for (auto &test : tests) {
    int before = failures;
    test.run();
    std::printf("%s %s\n", failures == before ? "ok    " : "FAILED", test.name);
    count++;
  }
  std::printf("\n%d tests, %d checks, %d failed\n", count, checks, failures);
  return failures == 0 ? 0 : 1;
}
