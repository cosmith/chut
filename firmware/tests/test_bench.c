#include <assert.h>
#include <stdio.h>
#include "bench.h"

static void test_press(bench_button_t *b, uint32_t now) {
    int16_t packet[SAMPLES_PER_MS] = {0};
    assert(!bench_tick(b, now - 2, true));
    assert(!bench_tick(b, now - 1, false));
    assert(!bench_tick(b, now, true));
    assert(!bench_tick(b, now + DEBOUNCE_MS - 1, true));
    now += DEBOUNCE_MS;
    assert(bench_tick(b, now, true) && b->pressed);
    assert(!bench_tick(b, now + 1, true));
    for (unsigned ms = 0; ms < TONE_MS; ms++) {
        memset(packet, 0, sizeof(packet)); // no I2S data
        assert(bench_packet(b, now + ms, false, 1, packet));
        assert(packet[0] == 0 && packet[12] == 8192);
        for (unsigned i = 1; i < 24; i++) {
            assert(packet[i] > 0 && packet[i + 24] == -packet[i]);
        }
    }
    assert(!bench_packet(b, now + 1, true, 1, packet));
    for (unsigned i = 0; i < SAMPLES_PER_MS; i++) assert(!packet[i]);
    assert(bench_packet(b, now + 2, false, 0.5f, packet));
    assert(packet[12] == 4096);
    packet[0] = 123;
    assert(!bench_packet(b, now + TONE_MS, false, 1, packet));
    assert(packet[0] == 123);
    assert(!bench_tick(b, now + 2000, false));
    assert(bench_tick(b, now + 2000 + DEBOUNCE_MS, false) && !b->pressed);
    assert(!bench_packet(b, now + 2006, false, 1, packet));
    for (unsigned i = 0; i < SAMPLES_PER_MS; i++) assert(!packet[i]);
}

int main(void) {
    bench_button_t b = {0};
    test_press(&b, UINT32_MAX - 100);
    test_press(&b, 4900);
    assert(b.presses == 2 && b.releases == 2);
    puts("Bench button and USB tone tests passed");
}
