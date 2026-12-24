/* plat.h : Amiga 500 (PAL), 512 KB of chip memory */
#ifndef PLAT
#define PLAT
#define MACHINE "AMIGA"
#define PSTEP 40
#define WSTEP 2
#ifndef T_FLIGHT
#define T_FLIGHT 17
#define T_RACE 11
#define T_CROWD 12
#define T_BATTLE 10
#endif
#define BLITTER 14400
#define DRAWN blit_wait()
void blit_wait(void);
#include "plat4.h"
#endif
#ifndef EXPECT
#define EXPECT 0x18255209UL   /* the right check number of version 2 */
#endif
