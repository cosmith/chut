#ifndef CHUT_DIAGNOSTICS_H
#define CHUT_DIAGNOSTICS_H

#include "bench.h"

void diag_sample(int32_t left, int32_t right);
void diag_packet(bool tone, bool short_write, uint32_t queued);
void diag_tick(uint32_t now, const bench_button_t *button, bool streaming,
               const bool mute[2], const int16_t volume[2]);

#endif
