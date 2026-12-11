#include "ptt.h"
#include "config.h"

static enum { IDLE, ACTIVE, TAIL, CLOSING, RELEASING, GUARD } state;
static bool last_raw, pressed, gate;
static uint32_t raw_since, pressed_at, phase_start;

void ptt_reset(void) {
    state = IDLE;
    last_raw = pressed = gate = false;
}

bool ptt_held(void) {
    return state != IDLE && state != GUARD;
}

bool ptt_gate_open(void) {
    return !GATE_AUDIO || gate;
}

// TinyUSB permits one outstanding keyboard report. While it is busy or a
// transfer fails, keep requesting the same release, even if pressed again.
void ptt_report_complete(uint32_t now, bool down) {
    if (down) {
        pressed_at = now;
        state = pressed ? ACTIVE : RELEASING;
    } else {
        gate = false;
        phase_start = now;
        state = GUARD;
    }
}

ptt_report_t ptt_tick(uint32_t now, bool raw_pressed) {
    if (raw_pressed != last_raw) {
        last_raw = raw_pressed;
        raw_since = now;
    }
    if (now - raw_since >= DEBOUNCE_MS) pressed = raw_pressed;

    // Expire the guard even if the device sits unused for weeks.
    if (state == GUARD && now - phase_start >= REPRESS_GUARD_MS) state = IDLE;

    switch (state) {
    case IDLE:
        return pressed ? PTT_PRESS : PTT_NONE;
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
            state = RELEASING;
        }
        break;
    case RELEASING:
    case GUARD:
        break;
    }
    return state == RELEASING ? PTT_RELEASE : PTT_NONE;
}
