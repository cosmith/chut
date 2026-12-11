// Host tests for the same state machine and output queue used on the RP2350.
#include <assert.h>
#include <stdio.h>
#include "audio_queue.h"
#include "config.h"
#include "ptt.h"

static void test_usb_stall(uint32_t start) {
    ptt_reset();
    assert(ptt_tick(start, true) == PTT_NONE);
    uint32_t now = start + DEBOUNCE_MS;
    assert(ptt_tick(now, true) == PTT_PRESS);
    now += 80;  // failed or delayed press
    assert(ptt_tick(now, true) == PTT_PRESS);
    assert(!ptt_gate_open() && !ptt_held());
    ptt_report_complete(now, true);
    assert(ptt_held());
    ptt_tick(now + GATE_OPEN_DELAY_MS - 1, true);
    assert(!ptt_gate_open());
    now += GATE_OPEN_DELAY_MS;
    ptt_tick(now, false);
    assert(ptt_gate_open());
    now += DEBOUNCE_MS;
    ptt_tick(now, false);
    now += RELEASE_TAIL_MS;
    ptt_tick(now - 1, false);
    assert(ptt_gate_open());
    ptt_tick(now, false);
    assert(!ptt_gate_open());
    now += FADE_OUT_MS + KEYUP_EXTRA_MS;
    assert(ptt_tick(now - 1, false) == PTT_NONE);
    assert(ptt_tick(now, false) == PTT_RELEASE);

    // Re-press while the endpoint is busy past the original guard deadline.
    assert(ptt_tick(now + 10, true) == PTT_RELEASE);
    now += REPRESS_GUARD_MS + 100;
    assert(ptt_tick(now, true) == PTT_RELEASE);
    assert(ptt_held() && !ptt_gate_open());
    ptt_report_complete(now, false);
    assert(!ptt_held());
    assert(ptt_tick(now + REPRESS_GUARD_MS - 1, true) == PTT_NONE);
    assert(ptt_tick(now + REPRESS_GUARD_MS, true) == PTT_PRESS);
}

static void test_idle_and_reset(void) {
    ptt_reset();
    uint32_t now = 25u * 86400000u;
    ptt_tick(now, true);
    now += DEBOUNCE_MS;
    assert(ptt_tick(now, true) == PTT_PRESS);
    // Release before the press was acknowledged.
    ptt_tick(now + 1, false);
    now += 1 + DEBOUNCE_MS;
    assert(ptt_tick(now, false) == PTT_NONE);
    ptt_report_complete(now, true);
    assert(ptt_tick(now + 1, false) == PTT_RELEASE);
    assert(!ptt_gate_open());
    ptt_report_complete(now + 2, false);
    now += 25u * 86400000u;
    ptt_tick(now, true);
    now += DEBOUNCE_MS;
    assert(ptt_tick(now, true) == PTT_PRESS);
    ptt_report_complete(now, true);
    ptt_tick(now + GATE_OPEN_DELAY_MS, true);
    assert(ptt_gate_open());
    ptt_reset();
    assert(!ptt_gate_open() && !ptt_held());
    assert(ptt_tick(now + GATE_OPEN_DELAY_MS + 1, true) == PTT_NONE);
}

static void test_audio_restart(void) {
    audio_queue_t q = {0};
    int16_t packet[SAMPLES_PER_MS];
    audio_queue_reset(&q, true);
    audio_queue_push(&q, 123);
    audio_queue_reset(&q, false);
    for (unsigned i = 0; i < OUT_RING * 2; ++i) audio_queue_push(&q, 456);
    assert(q.wr == q.rd);
    // TinyUSB primes the endpoint before notifying us that the stream opened.
    audio_queue_packet(&q, packet);
    for (unsigned i = 0; i < SAMPLES_PER_MS; ++i) assert(packet[i] == 0);
    audio_queue_reset(&q, true);
    audio_queue_push(&q, -321);
    audio_queue_packet(&q, packet);
    assert(packet[0] == -321);
    for (unsigned i = 1; i < SAMPLES_PER_MS; ++i) assert(packet[i] == 0);
    audio_queue_push(&q, 789);
    audio_queue_reset(&q, true);  // host mute
    audio_queue_packet(&q, packet);
    for (unsigned i = 0; i < SAMPLES_PER_MS; ++i) assert(packet[i] == 0);
}

int main(void) {
    test_usb_stall(1000);
    test_usb_stall(UINT32_MAX - 100);
    test_usb_stall(UINT32_MAX - 1000);
    test_idle_and_reset();
    test_audio_restart();
    puts("Push-to-talk and audio queue tests passed");
}
