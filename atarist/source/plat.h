/* plat.h : Atari ST with a colour screen, 512 KB of memory */
#ifndef PLAT
#define PLAT
#define MACHINE "ATARI ST"
#define PSTEP 2
#define WSTEP 8
#ifndef T_FLIGHT
#define T_FLIGHT 17
#define T_RACE 10
#define T_CROWD 12
#define T_BATTLE 10
#endif
#include "plat4.h"
#endif
#ifndef EXPECT
#define EXPECT 0x39E53CBAUL   /* the right check number of version 1 */
#endif
