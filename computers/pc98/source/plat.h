/* plat.h : NEC PC-98 with a 386, 16 colours, 640 by 200 points: every point is two beside each other, so that two colours mix */
#ifndef PLAT
#define PLAT
#define MACHINE "PC-98"
#define HZ 56
#ifndef T_FLIGHT
#define T_FLIGHT 19
#define T_RACE 16
#define T_CROWD 19
#define T_BATTLE 19
#endif
#include "x86.h"
#endif
#ifndef EXPECT
#define EXPECT 0xD463AF13UL   /* the right check number of version 2 */
#endif
