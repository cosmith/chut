#include "ptt.h"
#include "config.h"

// Physical switch and audio timing are independent of keyboard transport.
static enum { IDLE, ACTIVE, TAIL, CLOSING } state;
static bool last_raw, pressed, gate, armed;
static uint32_t raw_since, pressed_at, phase_start;

// A queued down report might have reached the Mac even if its completion
// never arrives. Keep the obligation to send all-keys-up until confirmed.
static bool down_sent, releasing, guard;
static uint32_t release_at, guard_at;

void ptt_reset(void) {
    state = IDLE;
    last_raw = pressed = gate = armed = false;
    down_sent = releasing = guard = false;
}

void ptt_resume(uint32_t now) {
    ptt_reset();
    releasing = true;
    release_at = now;
}

bool ptt_held(void) {
    return pressed;
}

bool ptt_gate_open(void) {
    return !GATE_AUDIO || gate;
}

void ptt_press_sent(void) {
    down_sent = true;
}

void ptt_release_complete(uint32_t now) {
    if (!releasing) return;
    releasing = down_sent = false;
    guard = true;
    guard_at = now;
}

ptt_report_t ptt_tick(uint32_t now, bool raw_pressed) {
    // Don't synthesize a press for a button already down at USB mount/wake.
    if (!raw_pressed) armed = true;
    if (raw_pressed != last_raw) {
        last_raw = raw_pressed;
        raw_since = now;
    }
    if (armed && now - raw_since >= DEBOUNCE_MS) pressed = raw_pressed;
    if (guard && now - guard_at >= REPRESS_GUARD_MS) guard = false;

    switch (state) {
    case IDLE:
        if (pressed) {
            pressed_at = now;
            state = ACTIVE;
        }
        break;
    case ACTIVE:
        if (now - pressed_at >= GATE_OPEN_DELAY_MS) gate = true;
        if (!pressed) {
            phase_start = now;
            state = TAIL;
        }
        break;
    case TAIL:
        if (pressed) {
            state = ACTIVE;
        } else if (now - phase_start >= RELEASE_TAIL_MS) {
            gate = false;
            phase_start = now;
            state = CLOSING;
        }
        break;
    case CLOSING:
        if (pressed) {
            state = ACTIVE;
        } else if (now - phase_start >= FADE_OUT_MS + KEYUP_EXTRA_MS) {
            state = IDLE;
            if (down_sent && !releasing) {
                releasing = true;
                release_at = now;
            }
        }
        break;
    }

    if (releasing) {
        if (now - release_at >= HID_RELEASE_TIMEOUT_MS) return PTT_RECOVER;
        return PTT_RELEASE;
    }
    return pressed && !down_sent && !guard ? PTT_PRESS : PTT_NONE;
}
