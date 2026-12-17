// Every number the firmware can be tuned with. Change values here, not in the
// code. Plain #defines so both the C in src/logic/ and the C++ in src/app/ can
// use them.
//
// Pins are not here: they come from CubeMX and are used only in src/board/.

#ifndef CONFIG_H
#define CONFIG_H

// example: the status LED flashes on for a short time, then stays off
#define BLINK_ON_MS 100
#define BLINK_OFF_MS 900

// example: how often the counter task runs
#define COUNTER_PERIOD_MS 10

#endif /* CONFIG_H */
