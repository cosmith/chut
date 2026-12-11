#ifndef CHUT_AUDIO_QUEUE_H
#define CHUT_AUDIO_QUEUE_H

#include <stdbool.h>
#include <stdint.h>
#include <string.h>
#include "mic.h"

#define SAMPLES_PER_MS (MIC_SAMPLE_RATE / 1000u)
#define OUT_RING 2048u  // power of two

typedef struct {
    int16_t samples[OUT_RING];
    uint32_t wr, rd;
    bool streaming;
} audio_queue_t;

static inline void audio_queue_reset(audio_queue_t *q, bool streaming) {
    q->streaming = streaming;
    q->rd = q->wr = 0;
}

static inline void audio_queue_push(audio_queue_t *q, int16_t sample) {
    if (q->streaming && q->wr - q->rd < OUT_RING) {
        q->samples[q->wr++ & (OUT_RING - 1u)] = sample;
    }
}

static inline void audio_queue_packet(audio_queue_t *q, int16_t packet[SAMPLES_PER_MS]) {
    // TinyUSB primes the first packet BEFORE the interface-open callback.
    uint32_t available = q->streaming ? q->wr - q->rd : 0;
    if (available > 8u * SAMPLES_PER_MS) {
        available = 3u * SAMPLES_PER_MS;
        q->rd = q->wr - available;
    }
    uint32_t count = available < SAMPLES_PER_MS ? available : SAMPLES_PER_MS;
    for (uint32_t i = 0; i < count; ++i) {
        packet[i] = q->samples[q->rd++ & (OUT_RING - 1u)];
    }
    memset(packet + count, 0, (SAMPLES_PER_MS - count) * sizeof(*packet));
}

#endif
