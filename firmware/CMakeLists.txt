cmake_minimum_required(VERSION 3.13)

# Seeed XIAO RP2350. Override with -DPICO_BOARD=... for another board.
if (NOT DEFINED PICO_BOARD)
    set(PICO_BOARD seeed_xiao_rp2350)
endif()

include(pico_sdk_import.cmake)

project(chut C CXX ASM)
set(CMAKE_C_STANDARD 11)

pico_sdk_init()

add_executable(chut
    src/main.c
    src/mic.c
    src/ptt.c
    src/usb_descriptors.c
)

pico_generate_pio_header(chut ${CMAKE_CURRENT_LIST_DIR}/src/i2s_in.pio)

target_include_directories(chut PRIVATE ${CMAKE_CURRENT_LIST_DIR}/src)

target_link_libraries(chut PRIVATE
    pico_stdlib
    pico_unique_id
    hardware_pio
    hardware_dma
    hardware_clocks
    tinyusb_device
)

# USB is used for audio and keyboard, and the default UART pins carry I2S.
pico_enable_stdio_usb(chut 0)
pico_enable_stdio_uart(chut 0)

pico_add_extra_outputs(chut)
