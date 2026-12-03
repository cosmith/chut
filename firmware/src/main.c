// Sotto: push-to-talk USB mic.
//
// The device is a USB microphone plus a USB keyboard. While the button is
// held it holds the dictation shortcut down and its audio is live; otherwise
// it sends silence. See config.h for pins, the shortcut and timings.

#include <math.h>
#include <string.h>

#include "pico/stdlib.h"
#include "pico/bootrom.h"
#include "hardware/clocks.h"
#include "tusb.h"

#include "config.h"
#include "mic.h"

// ---------------------------------------------------------------------------
// Output ring: processed 16-bit samples waiting to go out over USB
// ---------------------------------------------------------------------------
#define SAMPLES_PER_MS  (MIC_SAMPLE_RATE / 1000u)   // 48
#define OUT_RING        2048u                       // power of two
static int16_t  out_ring[OUT_RING];
static uint32_t out_wr, out_rd;
static int16_t  usb_packet[SAMPLES_PER_MS];
static bool     streaming;

static inline uint32_t out_fill(void) { return out_wr - out_rd; }

// ---------------------------------------------------------------------------
// Host-controlled audio state (macOS input volume and mute)
// ---------------------------------------------------------------------------
#define VOL_MIN_DB  (-60)
#define VOL_MAX_DB  (30)
static bool     host_mute[2];                 // [0] master, [1] channel 1
static int16_t  host_volume[2];               // 1/256 dB
static uint32_t samp_freq = MIC_SAMPLE_RATE;
static uint8_t  clk_valid = 1;
static float    gain_lin = 1.0f;

static void update_gain(void) {
    float db = BASE_GAIN_DB + (host_volume[0] + host_volume[1]) / 256.0f;
    gain_lin = powf(10.0f, db / 20.0f);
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

static float env;                  // gate envelope, 0..1
static float env_target;
static const float env_step_in  = 1.0f / (FADE_IN_MS  * SAMPLES_PER_MS);
static const float env_step_out = 1.0f / (FADE_OUT_MS * SAMPLES_PER_MS);

static void process_audio(void) {
    static int32_t l[64], r[64];
    uint32_t n;
    while ((n = mic_read(l, r, 64)) > 0) {
        for (uint32_t i = 0; i < n; i++) {
            int32_t raw;
#if MIC_CHANNEL == MIC_LEFT
            raw = l[i];
#elif MIC_CHANNEL == MIC_RIGHT
            raw = r[i];
#else
            raw = (l[i] + r[i]) / 2;
#endif
            float x = highpass((float)raw * (1.0f / 8388608.0f));

            if (env < env_target)      { env += env_step_in;  if (env > env_target) env = env_target; }
            else if (env > env_target) { env -= env_step_out; if (env < env_target) env = env_target; }

            float y = x * gain_lin * env;
            if (host_mute[0] || host_mute[1]) y = 0.0f;
            if (y > 0.99997f) y = 0.99997f;
            if (y < -1.0f) y = -1.0f;

            // Drop samples if USB isn't taking them (stream closed)
            if (out_fill() < OUT_RING) out_ring[out_wr++ & (OUT_RING - 1u)] = (int16_t)(y * 32767.0f);
        }
    }
}

// ---------------------------------------------------------------------------
// Button, shortcut and gate state machine (runs every millisecond)
// ---------------------------------------------------------------------------
typedef enum { ST_IDLE, ST_ACTIVE, ST_TAIL, ST_CLOSING } state_t;

static state_t  state = ST_IDLE;
static bool     btn_stable, btn_last_raw;
static uint32_t btn_since;
static uint32_t open_at, tail_end, close_end, keyup_at;
static bool     key_down, key_sent;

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

static void ui_tick(uint32_t now) {
    bool raw = button_raw();
    if (raw != btn_last_raw) { btn_last_raw = raw; btn_since = now; }
    if (now - btn_since >= DEBOUNCE_MS) btn_stable = raw;

    switch (state) {
    case ST_IDLE:
        if (btn_stable && (int32_t)(now - (keyup_at + REPRESS_GUARD_MS)) >= 0) {
            key_down = true;
            open_at = now + GATE_OPEN_DELAY_MS;
            state = ST_ACTIVE;
        }
        break;
    case ST_ACTIVE:
        if ((int32_t)(now - open_at) >= 0) env_target = 1.0f;
        if (!btn_stable) { tail_end = now + RELEASE_TAIL_MS; state = ST_TAIL; }
        break;
    case ST_TAIL:
        if (btn_stable) { state = ST_ACTIVE; break; }
        if ((int32_t)(now - tail_end) >= 0) {
            env_target = 0.0f;
            close_end = now + FADE_OUT_MS + KEYUP_EXTRA_MS;
            state = ST_CLOSING;
        }
        break;
    case ST_CLOSING:
        if (btn_stable) { state = ST_ACTIVE; break; }
        if ((int32_t)(now - close_end) >= 0) {
            key_down = false;
            keyup_at = now;
            state = ST_IDLE;
        }
        break;
    }

#if !GATE_AUDIO
    env_target = 1.0f;
#endif

    // LED: on while the shortcut is held; slow blink while not connected
    if (!tud_mounted()) led_set((now / 500u) & 1u);
    else led_set(key_down);
}

static void hid_tick(void) {
    if (key_sent == key_down || !tud_hid_ready()) return;
    uint8_t keys[6] = {0};
    if (key_down) keys[0] = HOTKEY_KEYCODE;
    if (tud_hid_keyboard_report(0, key_down ? HOTKEY_MODIFIERS : 0, keys)) key_sent = key_down;
}

// ---------------------------------------------------------------------------
// Main
// ---------------------------------------------------------------------------
int main(void) {
    // 153.6 MHz divides exactly to the 6.144 MHz I2S state machine clock,
    // so the mic runs at exactly 48 kHz from the same crystal as USB.
    set_sys_clock_khz(153600, false);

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

    // Holding the button while plugging in reboots into the USB bootloader,
    // so the firmware can be updated once the BOOT button is inside the shell.
    sleep_ms(50);
    if (button_raw()) {
        sleep_ms(500);
        if (button_raw()) reset_usb_boot(0, 0);
    }

    highpass_init(HIGHPASS_HZ, (float)MIC_SAMPLE_RATE);
    update_gain();
    mic_init();
    tud_init(BOARD_TUD_RHPORT);

    uint32_t last_ms = to_ms_since_boot(get_absolute_time());
    keyup_at = last_ms - REPRESS_GUARD_MS;

    while (true) {
        tud_task();
        process_audio();

        uint32_t now = to_ms_since_boot(get_absolute_time());
        if (now != last_ms) {
            last_ms = now;
            ui_tick(now);
        }
        hid_tick();
    }
}

// ---------------------------------------------------------------------------
// USB audio callbacks
// ---------------------------------------------------------------------------

// Called before each 1 ms isochronous packet: send 48 samples.
bool tud_audio_tx_done_pre_load_cb(uint8_t rhport, uint8_t func_id, uint8_t ep_in, uint8_t cur_alt_setting) {
    (void)rhport; (void)func_id; (void)ep_in; (void)cur_alt_setting;

    // Keep latency bounded: if too much has piled up, skip ahead.
    if (out_fill() > 8u * SAMPLES_PER_MS) out_rd = out_wr - 3u * SAMPLES_PER_MS;

    uint32_t avail = out_fill();
    for (uint32_t i = 0; i < SAMPLES_PER_MS; i++) {
        usb_packet[i] = (i < avail) ? out_ring[(out_rd + i) & (OUT_RING - 1u)] : 0;
    }
    out_rd += (avail < SAMPLES_PER_MS) ? avail : SAMPLES_PER_MS;

    tud_audio_write(usb_packet, sizeof(usb_packet));
    return true;
}

bool tud_audio_set_itf_cb(uint8_t rhport, tusb_control_request_t const *p_request) {
    (void)rhport;
    uint8_t itf = TU_U16_LOW(p_request->wIndex);
    uint8_t alt = TU_U16_LOW(p_request->wValue);
    if (itf == 1) {
        streaming = (alt != 0);
        out_rd = out_wr;   // start fresh
    }
    return true;
}

bool tud_audio_set_itf_close_EP_cb(uint8_t rhport, tusb_control_request_t const *p_request) {
    (void)rhport; (void)p_request;
    streaming = false;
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
