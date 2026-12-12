#ifndef CHUT_BENCH_H
#define CHUT_BENCH_H

#include "audio_queue.h"
#include "config.h"

#define TONE_MS 250u

typedef struct {
    bool raw, pressed;
    uint32_t changed_at, pressed_at, presses, releases;
} bench_button_t;

static inline bool bench_tick(bench_button_t *b, uint32_t now, bool raw) {
    if (b->raw != raw) {
        b->raw = raw;
        b->changed_at = now;
    }
    if (b->pressed == raw || now - b->changed_at < DEBOUNCE_MS) return false;
    b->pressed = raw;
    if (raw) {
        b->pressed_at = now;
        b->presses++;
    } else {
        b->releases++;
    }
    return true;
}

// One complete 1 kHz cycle per USB frame, peak -12 dBFS at unity host gain.
// Wall time keeps the tone from replaying if the host opens the stream late.
static inline bool bench_packet(const bench_button_t *b, uint32_t now, bool muted,
                                float host_gain, int16_t packet[SAMPLES_PER_MS]) {
    _Static_assert(SAMPLES_PER_MS == 48, "tone requires 48 kHz");
    static const int16_t sine[] = {
        0,1069,2120,3135,4096,4987,5793,6499,7094,7568,7913,8122,
        8192,8122,7913,7568,7094,6499,5793,4987,4096,3135,2120,1069
    };
    if (!b->pressed || muted) {
        memset(packet, 0, SAMPLES_PER_MS * sizeof(*packet));
        return false;
    }
    if (now - b->pressed_at >= TONE_MS) return false;
    // Limit diagnostic tone level even if both host controls boost the mic.
    if (host_gain > 1.0f) host_gain = 1.0f;
    for (unsigned i = 0; i < SAMPLES_PER_MS / 2; i++) {
        packet[i] = (int16_t)(sine[i] * host_gain);
        packet[i + SAMPLES_PER_MS / 2] = -packet[i];
    }
    return true;
}
#endif
