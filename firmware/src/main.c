// Chut USB microphone. The bench build has no keyboard or shortcut state.

#include <math.h>
#include <stddef.h>

#include "pico/stdlib.h"
#include "pico/bootrom.h"
#include "hardware/clocks.h"
#include "tusb.h"

#include "config.h"
#include "mic.h"
#include "audio_queue.h"
#if CHUT_BENCH
#include "diagnostics.h"
static bench_button_t button;
#else
#include "ptt.h"
#endif

// ---------------------------------------------------------------------------
// Output ring: processed 16-bit samples waiting to go out over USB
// ---------------------------------------------------------------------------
static audio_queue_t output;
static int16_t usb_packet[SAMPLES_PER_MS];

// ---------------------------------------------------------------------------
// Host-controlled audio state (macOS input volume and mute)
// ---------------------------------------------------------------------------
#define VOL_MIN_DB  (-60)
#define VOL_MAX_DB  (30)
static bool     host_mute[2];                 // [0] master, [1] channel 1
static int16_t  host_volume[2];               // 1/256 dB
static uint32_t samp_freq = MIC_SAMPLE_RATE;
static uint8_t  clk_valid = 1;
static float    gain_lin, host_gain;

static void update_gain(void) {
    float db = (host_volume[0] + host_volume[1]) / 256.0f;
    host_gain = powf(10.0f, db / 20.0f);
    gain_lin = host_gain * powf(10.0f, BASE_GAIN_DB / 20.0f);
}

// ---------------------------------------------------------------------------
// DSP: high-pass biquad, gain, gate envelope
// ---------------------------------------------------------------------------
static float hp_b0, hp_b1, hp_b2, hp_a1, hp_a2;
static float hp_x1, hp_x2, hp_y1, hp_y2;

static void highpass_init(float fc, float fs) {
    // RBJ cookbook, Butterworth Q
    const float q = 0.70710678f;
    float w0 = 2.0f * (float)M_PI * fc / fs;
    float cw = cosf(w0), alpha = sinf(w0) / (2.0f * q);
    float a0 = 1.0f + alpha;
    hp_b0 = (1.0f + cw) / 2.0f / a0;
    hp_b1 = -(1.0f + cw) / a0;
    hp_b2 = (1.0f + cw) / 2.0f / a0;
    hp_a1 = -2.0f * cw / a0;
    hp_a2 = (1.0f - alpha) / a0;
}

static inline float highpass(float x) {
    float y = hp_b0 * x + hp_b1 * hp_x1 + hp_b2 * hp_x2 - hp_a1 * hp_y1 - hp_a2 * hp_y2;
    hp_x2 = hp_x1; hp_x1 = x;
    hp_y2 = hp_y1; hp_y1 = y;
    return y;
}

#if !CHUT_BENCH
static float env;                  // gate envelope, 0..1

static const float env_step_in  = 1.0f / (FADE_IN_MS  * SAMPLES_PER_MS);
static const float env_step_out = 1.0f / (FADE_OUT_MS * SAMPLES_PER_MS);

#endif

static void process_audio(void) {
#if CHUT_BENCH
    const float env = button.pressed ? 1.0f : 0.0f;
#else
    float env_target = ptt_gate_open() ? 1.0f : 0.0f;
#endif
    static int32_t l[64], r[64];
    uint32_t n;
    if ((n = mic_read(l, r, 64)) > 0) {
        for (uint32_t i = 0; i < n; i++) {
#if CHUT_BENCH
            diag_sample(l[i], r[i]);
#endif
            int32_t raw;
#if MIC_CHANNEL == MIC_LEFT
            raw = l[i];
#elif MIC_CHANNEL == MIC_RIGHT
            raw = r[i];
#else
            raw = (l[i] + r[i]) / 2;
#endif
            float x = highpass((float)raw * (1.0f / 8388608.0f));

#if !CHUT_BENCH
            if (env < env_target)      { env += env_step_in;  if (env > env_target) env = env_target; }
            else if (env > env_target) { env -= env_step_out; if (env < env_target) env = env_target; }

#endif
            float y = x * gain_lin * env;
            if (host_mute[0] || host_mute[1]) y = 0.0f;
            if (y > 0.99997f) y = 0.99997f;
            if (y < -1.0f) y = -1.0f;

            audio_queue_push(&output, (int16_t)(y * 32767.0f));
        }
    }
}

// ---------------------------------------------------------------------------
// Button, shortcut and gate state machine (runs every millisecond)
// ---------------------------------------------------------------------------
#ifdef PICO_DEFAULT_LED_PIN
#ifdef PICO_DEFAULT_LED_PIN_INVERTED
#define LED_ON_LEVEL 0
#else
#define LED_ON_LEVEL 1
#endif
static void led_set(bool on) {
    gpio_put(PICO_DEFAULT_LED_PIN, on ? LED_ON_LEVEL : !LED_ON_LEVEL);
#if PIN_LED_EXT >= 0
    gpio_put(PIN_LED_EXT, on);              // external LED behind the window, active high
#endif
}
#else
static void led_set(bool on) {
#if PIN_LED_EXT >= 0
    gpio_put(PIN_LED_EXT, on);
#else
    (void)on;
#endif
}
#endif

static bool button_raw(void) { return !gpio_get(PIN_BUTTON); }   // pressed = pulled to GND

static void discard_audio(void);

#if CHUT_BENCH
static void ui_tick(uint32_t now) {
    if (bench_tick(&button, now, button_raw())) {
        led_set(button.pressed);
        if (output.streaming) discard_audio();
    }
    diag_tick(now, &button, output.streaming, host_mute, host_volume);
}
#else
static void ui_tick(uint32_t now) {
    ptt_report_t report = ptt_tick(now, button_raw());
    if (report != PTT_NONE && tud_hid_ready()) {
        bool down = report == PTT_PRESS;
        uint8_t keys[6] = {down ? HOTKEY_KEYCODE : 0};
        // A busy endpoint or failed transfer leaves the request pending.
        tud_hid_keyboard_report(0, down ? HOTKEY_MODIFIERS : 0, keys);
    }
    led_set(tud_mounted() ? ptt_held() : ((now / 500u) & 1u));
}

void tud_hid_report_complete_cb(uint8_t instance, uint8_t const *report, uint16_t len) {
    (void)instance;
    // The only input report is a keyboard report without a report ID.
    if (len == sizeof(hid_keyboard_report_t)) {
        bool down = report[offsetof(hid_keyboard_report_t, keycode)] != 0;
        ptt_report_complete(to_ms_since_boot(get_absolute_time()), down);
    }
}

#endif

static void reset_session(void) {
#if !CHUT_BENCH
    ptt_reset();
    env = 0.0f;
#endif
    audio_queue_reset(&output, false);
}

void tud_mount_cb(void) { reset_session(); }
void tud_umount_cb(void) { reset_session(); }

static void discard_audio(void) {
    audio_queue_reset(&output, output.streaming);
    tud_audio_clear_ep_in_ff();
}

void tud_resume_cb(void) {
    // Drop samples accumulated during sleep, but preserve any pending key-up.
    discard_audio();
}

// ---------------------------------------------------------------------------
// Main
// ---------------------------------------------------------------------------
int main(void) {
    // RP2350 default 150 MHz / (24 + 106/256) gives exactly 6.144 MHz.

    gpio_init(PIN_BUTTON);
    gpio_set_dir(PIN_BUTTON, GPIO_IN);
    gpio_pull_up(PIN_BUTTON);
#if PIN_LED_EXT >= 0
    gpio_init(PIN_LED_EXT);
    gpio_set_dir(PIN_LED_EXT, GPIO_OUT);
#endif
#ifdef PICO_DEFAULT_LED_PIN
    gpio_init(PICO_DEFAULT_LED_PIN);
    gpio_set_dir(PICO_DEFAULT_LED_PIN, GPIO_OUT);
    led_set(false);
#endif

#if !CHUT_BENCH
    // Holding the button while plugging in reboots into the USB bootloader,
    // so the firmware can be updated once the BOOT button is inside the shell.
    sleep_ms(50);
    if (button_raw()) {
        sleep_ms(500);
        if (button_raw()) reset_usb_boot(0, 0);
    }

#endif
    highpass_init(HIGHPASS_HZ, (float)MIC_SAMPLE_RATE);
    update_gain();
    mic_init();
    tud_init(BOARD_TUD_RHPORT);

    uint32_t last_ms = to_ms_since_boot(get_absolute_time());

    while (true) {
        tud_task();
        process_audio();

        uint32_t now = to_ms_since_boot(get_absolute_time());
        if (now != last_ms) {
            last_ms = now;
            ui_tick(now);
        }
    }
}

// ---------------------------------------------------------------------------
// USB audio callbacks
// ---------------------------------------------------------------------------

// Called before each 1 ms isochronous packet: send 48 samples.
bool tud_audio_tx_done_pre_load_cb(uint8_t rhport, uint8_t func_id, uint8_t ep_in, uint8_t cur_alt_setting) {
    (void)rhport; (void)func_id; (void)ep_in; (void)cur_alt_setting;

#if CHUT_BENCH
    uint32_t queued = output.wr - output.rd;
#endif
    audio_queue_packet(&output, usb_packet);
#if CHUT_BENCH
    bool tone = bench_packet(&button, to_ms_since_boot(get_absolute_time()),
                             host_mute[0] || host_mute[1], host_gain, usb_packet);
    bool short_write = tud_audio_write(usb_packet, sizeof(usb_packet)) != sizeof(usb_packet);
    diag_packet(tone, short_write, queued);
#else
    tud_audio_write(usb_packet, sizeof(usb_packet));
#endif
    return true;
}

bool tud_audio_set_itf_cb(uint8_t rhport, tusb_control_request_t const *p_request) {
    (void)rhport;
    uint8_t itf = TU_U16_LOW(p_request->wIndex);
    uint8_t alt = TU_U16_LOW(p_request->wValue);
    if (itf == 1) {
        audio_queue_reset(&output, alt != 0);
    }
    return true;
}

bool tud_audio_set_itf_close_EP_cb(uint8_t rhport, tusb_control_request_t const *p_request) {
    (void)rhport; (void)p_request;
    audio_queue_reset(&output, false);
    return true;
}

bool tud_audio_set_req_entity_cb(uint8_t rhport, tusb_control_request_t const *p_request, uint8_t *buf) {
    (void)rhport;
    uint8_t channel = TU_U16_LOW(p_request->wValue);
    uint8_t ctrl = TU_U16_HIGH(p_request->wValue);
    uint8_t entity = TU_U16_HIGH(p_request->wIndex);

    TU_VERIFY(p_request->bRequest == AUDIO_CS_REQ_CUR);
    if (entity != 2 || channel > 1) return false;   // feature unit only

    switch (ctrl) {
    case AUDIO_FU_CTRL_MUTE:
        TU_VERIFY(p_request->wLength == sizeof(audio_control_cur_1_t));
        host_mute[channel] = ((audio_control_cur_1_t *)buf)->bCur;
        if (host_mute[channel]) discard_audio();
        return true;
    case AUDIO_FU_CTRL_VOLUME: {
        TU_VERIFY(p_request->wLength == sizeof(audio_control_cur_2_t));
        int16_t v = (int16_t)((audio_control_cur_2_t *)buf)->bCur;
        if (v < VOL_MIN_DB * 256) v = VOL_MIN_DB * 256;
        if (v > VOL_MAX_DB * 256) v = VOL_MAX_DB * 256;
        host_volume[channel] = v;
        update_gain();
        return true;
    }
    default:
        return false;
    }
}

bool tud_audio_get_req_entity_cb(uint8_t rhport, tusb_control_request_t const *p_request) {
    uint8_t channel = TU_U16_LOW(p_request->wValue);
    uint8_t ctrl = TU_U16_HIGH(p_request->wValue);
    uint8_t entity = TU_U16_HIGH(p_request->wIndex);

    // Input terminal: connector
    if (entity == 1 && ctrl == AUDIO_TE_CTRL_CONNECTOR) {
        audio_desc_channel_cluster_t ret = {
            .bNrChannels = 1,
            .bmChannelConfig = (audio_channel_config_t)0,
            .iChannelNames = 0,
        };
        return tud_audio_buffer_and_schedule_control_xfer(rhport, p_request, &ret, sizeof(ret));
    }

    // Feature unit: mute and volume
    if (entity == 2 && channel <= 1) {
        if (ctrl == AUDIO_FU_CTRL_MUTE && p_request->bRequest == AUDIO_CS_REQ_CUR) {
            return tud_control_xfer(rhport, p_request, &host_mute[channel], 1);
        }
        if (ctrl == AUDIO_FU_CTRL_VOLUME) {
            if (p_request->bRequest == AUDIO_CS_REQ_CUR) {
                return tud_control_xfer(rhport, p_request, &host_volume[channel], sizeof(host_volume[channel]));
            }
            if (p_request->bRequest == AUDIO_CS_REQ_RANGE) {
                audio_control_range_2_n_t(1) range = {
                    .wNumSubRanges = 1,
                    .subrange[0] = { .bMin = VOL_MIN_DB * 256, .bMax = VOL_MAX_DB * 256, .bRes = 256 },
                };
                return tud_audio_buffer_and_schedule_control_xfer(rhport, p_request, &range, sizeof(range));
            }
        }
        return false;
    }

    // Clock source: sample rate and validity
    if (entity == 4) {
        if (ctrl == AUDIO_CS_CTRL_SAM_FREQ) {
            if (p_request->bRequest == AUDIO_CS_REQ_CUR) {
                return tud_control_xfer(rhport, p_request, &samp_freq, sizeof(samp_freq));
            }
            if (p_request->bRequest == AUDIO_CS_REQ_RANGE) {
                audio_control_range_4_n_t(1) range = {
                    .wNumSubRanges = 1,
                    .subrange[0] = { .bMin = MIC_SAMPLE_RATE, .bMax = MIC_SAMPLE_RATE, .bRes = 0 },
                };
                return tud_audio_buffer_and_schedule_control_xfer(rhport, p_request, &range, sizeof(range));
            }
        }
        if (ctrl == AUDIO_CS_CTRL_CLK_VALID && p_request->bRequest == AUDIO_CS_REQ_CUR) {
            return tud_control_xfer(rhport, p_request, &clk_valid, sizeof(clk_valid));
        }
        return false;
    }

    return false;
}

// ---------------------------------------------------------------------------
#if CFG_TUD_HID
// USB HID callbacks (keyboard; no reports from the host are used)
// ---------------------------------------------------------------------------
uint16_t tud_hid_get_report_cb(uint8_t instance, uint8_t report_id, hid_report_type_t report_type,
                               uint8_t *buffer, uint16_t reqlen) {
    (void)instance; (void)report_id; (void)report_type; (void)buffer; (void)reqlen;
    return 0;
}

void tud_hid_set_report_cb(uint8_t instance, uint8_t report_id, hid_report_type_t report_type,
                           uint8_t const *buffer, uint16_t bufsize) {
    (void)instance; (void)report_id; (void)report_type; (void)buffer; (void)bufsize;
}
#endif
