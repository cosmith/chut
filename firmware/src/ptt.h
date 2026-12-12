#ifndef CHUT_PTT_H
#define CHUT_PTT_H

#include <stdbool.h>
#include <stdint.h>

typedef enum { PTT_NONE, PTT_PRESS, PTT_RELEASE, PTT_RECOVER } ptt_report_t;

void ptt_reset(void);
void ptt_resume(uint32_t now);
ptt_report_t ptt_tick(uint32_t now, bool raw_pressed);
// Record an accepted press immediately. Only the release needs confirmation.
void ptt_press_sent(void);
void ptt_release_complete(uint32_t now);
bool ptt_held(void);
bool ptt_gate_open(void);

#endif
