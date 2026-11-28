// User settings for the push-to-talk mic. Change these, rebuild, reflash.
#ifndef PTT_CONFIG_H
#define PTT_CONFIG_H

#include "class/hid/hid.h"

// ---------------------------------------------------------------------------
// Pins (GPIO numbers). XIAO RP2350 pad labels in brackets.
// BCLK and WS must be consecutive GPIOs (WS = BCLK + 1).
// ---------------------------------------------------------------------------
#define PIN_I2S_BCLK   0   // [D6] to mic BCLK
#define PIN_I2S_WS     1   // [D7] to mic LRCL / WS
#define PIN_I2S_DATA   2   // [D8] to mic DOUT
#define PIN_BUTTON     4   // [D9] to switch; other switch leg to GND
#define PIN_LED_EXT    3   // [D10] to the 3 mm LED behind the window (via a resistor), LED cathode to GND.
                           // Set to -1 if no external LED is fitted.

// Which mic slot to use. One ICS-43434 with SEL tied to GND is LEFT.
// A second mic with SEL tied to 3V3 shares the same three I2S wires as RIGHT.
#define MIC_LEFT   0
#define MIC_RIGHT  1
#define MIC_BOTH   2       // average of both mics
#define MIC_CHANNEL MIC_LEFT

// ---------------------------------------------------------------------------
// Shortcut held down while you talk. Default: Ctrl+Option+Shift+Cmd+R, set
// as the ChatGPT Mac app's dictation shortcut ("hold to dictate"). All four
// modifiers, so no app has it bound to anything else.
// ---------------------------------------------------------------------------
#define HOTKEY_MODIFIERS  (KEYBOARD_MODIFIER_LEFTCTRL | KEYBOARD_MODIFIER_LEFTALT | KEYBOARD_MODIFIER_LEFTSHIFT | KEYBOARD_MODIFIER_LEFTGUI)
#define HOTKEY_KEYCODE    HID_KEY_R

// ---------------------------------------------------------------------------
// Timing (milliseconds)
// ---------------------------------------------------------------------------
#define DEBOUNCE_MS         5    // button must be stable this long
#define GATE_OPEN_DELAY_MS  30   // audio stays muted this long after the press (hides the click)
#define FADE_IN_MS          10
#define RELEASE_TAIL_MS     250  // audio stays live after release so the last word isn't cut
#define FADE_OUT_MS         20
#define KEYUP_EXTRA_MS      30   // shortcut released this long after the fade-out ends
// After the shortcut is released, a new press waits until this much time has
// passed, so two quick presses can't look like ChatGPT's double-tap
// "hands-free" gesture.
#define REPRESS_GUARD_MS    350

// ---------------------------------------------------------------------------
// Audio
// ---------------------------------------------------------------------------
// When 1, the mic sends silence unless the button is held (plus the tail).
#define GATE_AUDIO          1
// Fixed gain on top of the macOS input volume slider, in dB.
#define BASE_GAIN_DB        12.0f
// High-pass filter corner, against handling noise and close-talk rumble.
#define HIGHPASS_HZ         100.0f

#endif
