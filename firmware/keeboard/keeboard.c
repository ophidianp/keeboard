// Copyright 2026 Pavan Nemani
// SPDX-License-Identifier: GPL-2.0-or-later

#include "quantum.h"

// The knob's press switch has its own pin (GP28 to GND).
// It is reported as matrix position [0, 14], so VIA can remap it.
#define KNOB_PIN GP28
#define KNOB_ROW 0
#define KNOB_COL 14
#define KNOB_DEBOUNCE 10

void keyboard_post_init_kb(void) {
    gpio_set_pin_input_high(KNOB_PIN);
    keyboard_post_init_user();
}

void housekeeping_task_kb(void) {
    static bool     pressed = false;
    static uint16_t timer   = 0;

    bool now = !gpio_read_pin(KNOB_PIN);
    if (now == pressed) {
        timer = timer_read();
    } else if (timer_elapsed(timer) >= KNOB_DEBOUNCE) {
        pressed = now;
        action_exec(MAKE_KEYEVENT(KNOB_ROW, KNOB_COL, pressed));
    }
}