// Host tests for the same state machine and output queue used on the RP2350.
#include <assert.h>
#include <stdio.h>
#include "audio_queue.h"
#include "config.h"
#include "ptt.h"

static uint32_t press(uint32_t now) {
    assert(ptt_tick(now, true) == PTT_NONE);
    now += DEBOUNCE_MS;
    assert(ptt_tick(now, true) == PTT_PRESS);
    assert(ptt_held() && !ptt_gate_open());
    return now;
}

static uint32_t release(uint32_t now) {
    ptt_tick(now, false);
    now += DEBOUNCE_MS;
    assert(ptt_tick(now, false) == PTT_NONE);
    assert(!ptt_held() && ptt_gate_open());
    now += RELEASE_TAIL_MS;
    ptt_tick(now - 1, false);
    assert(ptt_gate_open());
    ptt_tick(now, false);
    assert(!ptt_gate_open());
    now += FADE_OUT_MS + KEYUP_EXTRA_MS;
    assert(ptt_tick(now - 1, false) == PTT_NONE);
    return now;
}

static void test_usb_stall(uint32_t start) {
    ptt_reset();
    assert(ptt_tick(start - 1, false) == PTT_NONE);
    uint32_t now = press(start);
    // Even an endpoint that never accepts a report cannot block the mic.
    assert(ptt_tick(now + GATE_OPEN_DELAY_MS - 1, true) == PTT_PRESS);
    assert(!ptt_gate_open());
    now += GATE_OPEN_DELAY_MS;
    assert(ptt_tick(now, true) == PTT_PRESS);
    assert(ptt_gate_open());
    ptt_press_sent();
    // Exactly one accepted press, even if its completion is lost.
    for (unsigned i = 1; i < 2000; i++) assert(ptt_tick(now + i, true) == PTT_NONE);
    now = release(now + 2000);
    assert(ptt_tick(now, false) == PTT_RELEASE);
    assert(!ptt_held() && !ptt_gate_open());
    assert(ptt_tick(now + HID_RELEASE_TIMEOUT_MS - 1, false) == PTT_RELEASE);
    assert(ptt_tick(now + HID_RELEASE_TIMEOUT_MS, false) == PTT_RECOVER);
}

static void test_repress(void) {
    ptt_reset();
    ptt_tick(0, false);
    uint32_t now = press(1000);
    ptt_press_sent();
    now = release(now + 2000);
    assert(ptt_tick(now, false) == PTT_RELEASE);
    assert(ptt_tick(now + 10, true) == PTT_RELEASE);
    now += REPRESS_GUARD_MS + 100;
    assert(ptt_tick(now, true) == PTT_RELEASE);
    ptt_release_complete(now);
    assert(ptt_tick(now + REPRESS_GUARD_MS - 1, true) == PTT_NONE);
    assert(ptt_tick(now + REPRESS_GUARD_MS, true) == PTT_PRESS);
    ptt_press_sent();
    now = release(now + 2000);
    assert(ptt_tick(now, false) == PTT_RELEASE);
    ptt_release_complete(now);
    now += 25u * 86400000u;
    assert(ptt_tick(now, false) == PTT_NONE);
    press(now + 1);
}

static void test_idle_and_reset(void) {
    ptt_reset();
    assert(ptt_tick(0, true) == PTT_NONE);
    assert(ptt_tick(500, true) == PTT_NONE);
    assert(!ptt_held() && !ptt_gate_open());
    ptt_tick(501, false);
    uint32_t now = press(1000);
    // A tap while the keyboard is unavailable must never send a late press.
    ptt_tick(now + 1, false);
    assert(ptt_tick(now + 1 + DEBOUNCE_MS, false) == PTT_NONE);
    assert(ptt_tick(now + 1000, false) == PTT_NONE);
    assert(ptt_tick(now + 2000, false) == PTT_NONE);
    now = press(now + 3000);
    ptt_press_sent();
    ptt_resume(now + 10);
    assert(ptt_tick(now + 11, true) == PTT_RELEASE);
    ptt_release_complete(now + 12);
    assert(ptt_tick(now + 1000, true) == PTT_NONE);
    assert(!ptt_gate_open() && !ptt_held());
    ptt_tick(now + 1001, false);
    press(now + 1100);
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
    test_repress();
    test_idle_and_reset();
    test_audio_restart();
    puts("Push-to-talk and audio queue tests passed");
}
