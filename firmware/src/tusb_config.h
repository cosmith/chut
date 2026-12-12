#ifndef _TUSB_CONFIG_H_
#define _TUSB_CONFIG_H_

#ifdef __cplusplus
extern "C" {
#endif

#ifndef BOARD_TUD_RHPORT
#define BOARD_TUD_RHPORT      0
#endif

#ifndef CFG_TUSB_MCU
#error CFG_TUSB_MCU must be defined
#endif

#ifndef CFG_TUSB_OS
#define CFG_TUSB_OS                 OPT_OS_NONE
#endif
#define CFG_TUSB_DEBUG              0
#define CFG_TUD_ENABLED             1
#define CFG_TUD_MAX_SPEED           OPT_MODE_FULL_SPEED

#define CFG_TUSB_MEM_SECTION
#define CFG_TUSB_MEM_ALIGN          __attribute__ ((aligned(4)))

#define CFG_TUD_ENDPOINT0_SIZE      64

// UAC2 with either diagnostics or the Hex keyboard
#define CFG_TUD_AUDIO               1
#if CHUT_BENCH
#define CFG_TUD_HID                 0
#define CFG_TUD_CDC                 1
#define CFG_TUD_CDC_TX_BUFSIZE      512
#define CFG_TUD_CDC_RX_BUFSIZE      64
#else
#define CFG_TUD_HID                 1
#define CFG_TUD_CDC                 0
#define CFG_TUD_HID_EP_BUFSIZE      16
#endif
#define CFG_TUD_MSC                 0
#define CFG_TUD_MIDI                0
#define CFG_TUD_VENDOR              0

// The application supplies exactly one packet per IN callback.
#define CFG_TUD_AUDIO_EP_IN_FLOW_CONTROL 0
#define EPNUM_AUDIO_IN 0x81
// Audio: 48 kHz, 16-bit, mono
#define CFG_TUD_AUDIO_FUNC_1_SAMPLE_RATE              48000
#define CFG_TUD_AUDIO_FUNC_1_DESC_LEN                 TUD_AUDIO_MIC_ONE_CH_DESC_LEN
#define CFG_TUD_AUDIO_FUNC_1_N_AS_INT                 1
#define CFG_TUD_AUDIO_FUNC_1_CTRL_BUF_SZ              64
#define CFG_TUD_AUDIO_ENABLE_EP_IN                    1
#define CFG_TUD_AUDIO_FUNC_1_N_BYTES_PER_SAMPLE_TX    2
#define CFG_TUD_AUDIO_FUNC_1_N_CHANNELS_TX            1
#define CFG_TUD_AUDIO_EP_SZ_IN                        TUD_AUDIO_EP_SIZE(CFG_TUD_AUDIO_FUNC_1_SAMPLE_RATE, CFG_TUD_AUDIO_FUNC_1_N_BYTES_PER_SAMPLE_TX, CFG_TUD_AUDIO_FUNC_1_N_CHANNELS_TX)
#define CFG_TUD_AUDIO_FUNC_1_EP_IN_SZ_MAX             CFG_TUD_AUDIO_EP_SZ_IN
#define CFG_TUD_AUDIO_FUNC_1_EP_IN_SW_BUF_SZ          (4 * CFG_TUD_AUDIO_EP_SZ_IN)

#ifdef __cplusplus
}
#endif

#endif
