// USB descriptors: a composite device with a UAC2 microphone and either diagnostics or a keyboard.
#include <string.h>

#include "tusb.h"
#include "pico/unique_id.h"

// Test VID from TinyUSB examples; fine for a personal device.
#define USB_VID   0xCafe
#if CHUT_BENCH
#define USB_PID   0x4D32
#define PRODUCT   "Chut Test"
#define AUX_LEN   TUD_CDC_DESC_LEN
#else
#define USB_PID   0x4D31
#define PRODUCT   "Chut"
#define AUX_LEN   TUD_HID_DESC_LEN
#endif
#define USB_BCD   0x0200

enum {
    ITF_NUM_AUDIO_CONTROL = 0,
    ITF_NUM_AUDIO_STREAMING,
#if CHUT_BENCH
    ITF_NUM_CDC,
    ITF_NUM_CDC_DATA,
#else
    ITF_NUM_HID,
#endif
    ITF_NUM_TOTAL
};

#define EPNUM_AUDIO_IN  0x81
#define EPNUM_HID_IN    0x82

enum {
    STRID_LANGID = 0,
    STRID_MANUFACTURER,
    STRID_PRODUCT,
    STRID_SERIAL,
    STRID_AUDIO,
    STRID_AUX,
};

static tusb_desc_device_t const desc_device = {
    .bLength            = sizeof(tusb_desc_device_t),
    .bDescriptorType    = TUSB_DESC_DEVICE,
    .bcdUSB             = USB_BCD,
    // Interface Association Descriptor is needed for the audio function
    .bDeviceClass       = TUSB_CLASS_MISC,
    .bDeviceSubClass    = MISC_SUBCLASS_COMMON,
    .bDeviceProtocol    = MISC_PROTOCOL_IAD,
    .bMaxPacketSize0    = CFG_TUD_ENDPOINT0_SIZE,
    .idVendor           = USB_VID,
    .idProduct          = USB_PID,
    .bcdDevice          = 0x0100,
    .iManufacturer      = STRID_MANUFACTURER,
    .iProduct           = STRID_PRODUCT,
    .iSerialNumber      = STRID_SERIAL,
    .bNumConfigurations = 1,
};

uint8_t const *tud_descriptor_device_cb(void) {
    return (uint8_t const *)&desc_device;
}

#if CFG_TUD_HID
static uint8_t const desc_hid_report[] = {
    TUD_HID_REPORT_DESC_KEYBOARD()
};

uint8_t const *tud_hid_descriptor_report_cb(uint8_t instance) {
    (void)instance;
    return desc_hid_report;
}

#endif

#define CONFIG_TOTAL_LEN (TUD_CONFIG_DESC_LEN + TUD_AUDIO_MIC_ONE_CH_DESC_LEN + AUX_LEN)

static uint8_t const desc_configuration[] = {
    TUD_CONFIG_DESCRIPTOR(1, ITF_NUM_TOTAL, 0, CONFIG_TOTAL_LEN, 0x00, 100),

    TUD_AUDIO_MIC_ONE_CH_DESCRIPTOR(ITF_NUM_AUDIO_CONTROL, STRID_AUDIO,
                                    CFG_TUD_AUDIO_FUNC_1_N_BYTES_PER_SAMPLE_TX,
                                    CFG_TUD_AUDIO_FUNC_1_N_BYTES_PER_SAMPLE_TX * 8,
                                    EPNUM_AUDIO_IN, CFG_TUD_AUDIO_EP_SZ_IN),

#if CHUT_BENCH
    TUD_CDC_DESCRIPTOR(ITF_NUM_CDC, STRID_AUX, 0x82, 8, 0x03, 0x83, 64),
#else
    TUD_HID_DESCRIPTOR(ITF_NUM_HID, STRID_AUX, HID_ITF_PROTOCOL_KEYBOARD,
                       sizeof(desc_hid_report), EPNUM_HID_IN,
                       CFG_TUD_HID_EP_BUFSIZE, 5),
#endif
};

_Static_assert(sizeof(desc_configuration) == CONFIG_TOTAL_LEN, "USB descriptor length");

uint8_t const *tud_descriptor_configuration_cb(uint8_t index) {
    (void)index;
    return desc_configuration;
}

static char const *string_desc_arr[] = {
    [STRID_MANUFACTURER] = "DIY",
    [STRID_PRODUCT]      = PRODUCT,
    [STRID_AUDIO]        = PRODUCT,
#if CHUT_BENCH
    [STRID_AUX]          = "Chut Diagnostics",
#else
    [STRID_AUX]          = "Chut Button",
#endif
};

static uint16_t desc_str[32 + 1];

uint16_t const *tud_descriptor_string_cb(uint8_t index, uint16_t langid) {
    (void)langid;
    size_t count;
    char serial[2 * PICO_UNIQUE_BOARD_ID_SIZE_BYTES + 1];
    char const *str;

    if (index == STRID_LANGID) {
        desc_str[1] = 0x0409;   // English (US)
        count = 1;
    } else {
        if (index == STRID_SERIAL) {
            pico_get_unique_board_id_string(serial, sizeof(serial));
            str = serial;
        } else {
            if (index >= sizeof(string_desc_arr) / sizeof(string_desc_arr[0])) return NULL;
            str = string_desc_arr[index];
            if (!str) return NULL;
        }
        count = strlen(str);
        if (count > 32) count = 32;
        for (size_t i = 0; i < count; i++) desc_str[1 + i] = (uint16_t)str[i];
    }

    desc_str[0] = (uint16_t)((TUSB_DESC_STRING << 8) | (2 * count + 2));
    return desc_str;
}
