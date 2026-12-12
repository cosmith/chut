#ifndef CHUT_PTT_H
#define CHUT_PTT_H

#include <stdbool.h>
#include <stdint.h>

typedef enum { PTT_NONE, PTT_PRESS, PTT_RELEASE } ptt_report_t;

void ptt_reset(void);
// Called every millisecond. Requests persist until the USB transfer completes.
ptt_report_t ptt_tick(uint32_t now, bool raw_pressed);
void ptt_report_complete(uint32_t now, bool down);
bool ptt_held(void);
bool ptt_gate_open(void);

#endif
