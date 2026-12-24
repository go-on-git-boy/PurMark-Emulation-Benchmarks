/* plat.h : Amiga 500 (PAL), 512 KB of chip memory */
#ifndef PLAT
#define PLAT
#define MACHINE "AMIGA"
#define PSTEP 40
#define WSTEP 2
#ifndef T_FLIGHT
#define T_FLIGHT 20
#define T_RACE 12
#define T_CROWD 14
#define T_BATTLE 12
#endif
#include "plat4.h"
#endif
#ifndef EXPECT
#define EXPECT 0xFB7AE7F6UL   /* the right check number of version 1 */
#endif
