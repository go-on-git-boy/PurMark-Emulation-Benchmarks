/* plat.h : Atari ST with a colour screen, 512 KB of memory */
#ifndef PLAT
#define PLAT
#define MACHINE "ATARI ST"
#define PSTEP 2
#define WSTEP 8
#ifndef T_FLIGHT
#define T_FLIGHT 14
#define T_RACE 9
#define T_CROWD 12
#define T_BATTLE 10
#endif
#define MOVED_MEN 106992
#include "plat4.h"
#endif
#ifndef EXPECT
#define EXPECT 0x09247FADUL   /* the right check number of version 2 */
#endif
