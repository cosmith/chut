#include <math.h>
#include <stdio.h>
#include "hardware/clocks.h"
#include "tusb.h"
#include "diagnostics.h"

typedef struct {
    int32_t min, max;
    uint64_t squares;
} level_t;

static struct {
    level_t left, right;
    uint32_t frames, packets, tones, short_writes, under, over;
} stats;

static void measure(level_t *l, int32_t x) {
    if (!stats.frames || x < l->min) l->min = x;
    if (!stats.frames || x > l->max) l->max = x;
    l->squares += (int64_t)x * x;
}

void diag_sample(int32_t left, int32_t right) {
    measure(&stats.left, left);
    measure(&stats.right, right);
    stats.frames++;
}

void diag_packet(bool tone, bool short_write, uint32_t queued) {
    stats.packets++;
    stats.tones += tone;
    stats.short_writes += short_write;
    stats.under += queued < SAMPLES_PER_MS;
    stats.over += queued > 8u * SAMPLES_PER_MS;
}

static unsigned rms(level_t l) {
    return stats.frames ? (unsigned)sqrtf((float)l.squares / stats.frames) : 0;
}

void diag_tick(uint32_t now, const bench_button_t *b, bool streaming,
               const bool mute[2], const int16_t volume[2]) {
    static uint32_t last;
    if (now - last < 500) return;
    if (tud_cdc_connected()) {
        char line[320];
        int n = snprintf(line, sizeof(line),
            "ms=%u dt=%u raw=%d btn=%d down=%u up=%u sys=%u dma=%u "
            "L=%d,%d,%u R=%d,%d,%u stream=%d pkt=%u tone=%u short=%u "
            "under=%u over=%u mute=%d,%d vol256=%d,%d\r\n",
            now, now - last, b->raw, b->pressed, b->presses, b->releases,
            clock_get_hz(clk_sys), stats.frames,
            stats.left.min, stats.left.max, rms(stats.left),
            stats.right.min, stats.right.max, rms(stats.right),
            streaming, stats.packets, stats.tones, stats.short_writes,
            stats.under, stats.over, mute[0], mute[1], volume[0], volume[1]);
        if (n > 0 && (unsigned)n < sizeof(line) && tud_cdc_write_available() >= (unsigned)n) {
            tud_cdc_write(line, n);
            tud_cdc_write_flush();
        }
    }
    last = now;
    memset(&stats, 0, sizeof(stats));
}
