#include "mic.h"
#include "config.h"

#include "hardware/dma.h"
#include "hardware/pio.h"
#include "i2s_in.pio.h"

// Ring of raw 32-bit I2S words (left, right, left, right, ...). DMA wraps
// its write address over this buffer, so it must be aligned to its size.
#define RING_WORDS      1024u
#define RING_SIZE_BITS  12      // log2(RING_WORDS * 4 bytes)

static uint32_t ring[RING_WORDS] __attribute__((aligned(RING_WORDS * 4)));

static PIO  mic_pio = pio0;
static uint mic_sm;
static int  dma_a, dma_b;
static uint32_t read_idx;

// Two DMA channels take turns filling the whole ring and trigger each other,
// so capture never stops. Both wrap to the start of the ring when done.
static void setup_dma(int ch, int chain_to) {
    dma_channel_config c = dma_channel_get_default_config(ch);
    channel_config_set_transfer_data_size(&c, DMA_SIZE_32);
    channel_config_set_read_increment(&c, false);
    channel_config_set_write_increment(&c, true);
    channel_config_set_ring(&c, true, RING_SIZE_BITS);
    channel_config_set_dreq(&c, pio_get_dreq(mic_pio, mic_sm, false));
    channel_config_set_chain_to(&c, chain_to);
    dma_channel_configure(ch, &c, ring, &mic_pio->rxf[mic_sm], RING_WORDS, false);
}

void mic_init(void) {
    uint offset = pio_add_program(mic_pio, &i2s_in_program);
    mic_sm = pio_claim_unused_sm(mic_pio, true);
    i2s_in_program_init(mic_pio, mic_sm, offset, PIN_I2S_BCLK, PIN_I2S_DATA,
                        2.0f * 64.0f * (float)MIC_SAMPLE_RATE);

    dma_a = dma_claim_unused_channel(true);
    dma_b = dma_claim_unused_channel(true);
    setup_dma(dma_a, dma_b);
    setup_dma(dma_b, dma_a);

    read_idx = 0;
    dma_channel_start(dma_a);
    pio_sm_set_enabled(mic_pio, mic_sm, true);
}

static uint32_t write_index(void) {
    int ch = dma_channel_is_busy(dma_a) ? dma_a : dma_b;
    uint32_t addr = dma_hw->ch[ch].write_addr;
    return ((addr - (uint32_t)ring) / 4u) & (RING_WORDS - 1u);
}

uint32_t mic_read(int32_t *left, int32_t *right, uint32_t max_frames) {
    uint32_t avail_words = (write_index() - read_idx) & (RING_WORDS - 1u);
    uint32_t frames = avail_words / 2u;
    if (frames > max_frames) frames = max_frames;

    for (uint32_t i = 0; i < frames; i++) {
        left[i]  = ((int32_t)ring[read_idx]) >> 8;
        right[i] = ((int32_t)ring[(read_idx + 1u) & (RING_WORDS - 1u)]) >> 8;
        read_idx = (read_idx + 2u) & (RING_WORDS - 1u);
    }
    return frames;
}
