cmake_minimum_required(VERSION 3.13)

# Seeed XIAO RP2350. Override with -DPICO_BOARD=... for another board.
if (NOT DEFINED PICO_BOARD)
    set(PICO_BOARD seeed_xiao_rp2350)
endif()

include(pico_sdk_import.cmake)

project(chut C CXX ASM)
set(CMAKE_C_STANDARD 11)

pico_sdk_init()

option(CHUT_BENCH "Build the keyboard-free Chut Test image" ON)

add_executable(chut
    src/main.c
    src/mic.c
    src/usb_descriptors.c
)

if (CHUT_BENCH)
    target_compile_definitions(chut PRIVATE CHUT_BENCH=1)
    target_sources(chut PRIVATE src/diagnostics.c)
    set_target_properties(chut PROPERTIES OUTPUT_NAME chut-test)
else()
    target_compile_definitions(chut PRIVATE CHUT_BENCH=0)
    target_sources(chut PRIVATE src/ptt.c)
    target_link_libraries(chut PRIVATE hardware_watchdog)
endif()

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

# TinyUSB owns the USB interfaces, and the default UART pins carry I2S.
pico_enable_stdio_usb(chut 0)
pico_enable_stdio_uart(chut 0)

pico_add_extra_outputs(chut)
