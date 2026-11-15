// I2S capture from the ICS-43434 into a ring buffer, via PIO and DMA.
#ifndef PTT_MIC_H
#define PTT_MIC_H

#include <stdint.h>
#include <stdbool.h>

#define MIC_SAMPLE_RATE 48000u

// Start clocks and capture. Call once.
void mic_init(void);

// Read up to max_frames stereo frames (left, right) captured since the last
// call. Each value is the mic's 24-bit sample, sign-extended to int32.
// Returns the number of frames written.
uint32_t mic_read(int32_t *left, int32_t *right, uint32_t max_frames);

#endif
