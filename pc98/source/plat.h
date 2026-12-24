/* plat.h : NEC PC-98 with a 386, 16 colours, 640 by 200 points: every point is two beside each other, so that two colours mix */
#ifndef PLAT
#define PLAT
#define MACHINE "PC-98"
#define HZ 56
#ifndef T_FLIGHT
#define T_FLIGHT 19
#define T_RACE 17
#define T_CROWD 17
#define T_BATTLE 19
#endif
#include "x86.h"
#endif
#ifndef EXPECT
#define EXPECT 0x1A0B4D78UL   /* the right check number of version 1 */
#endif
