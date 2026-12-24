/* plat.h : DOS, a PC with a 386, VGA (320 by 200, 256 colours) and an AdLib card. The picture is put together in memory and copied */
#ifndef PLAT
#define PLAT
#define MACHINE "DOS"
#define HZ 100
#ifndef T_FLIGHT
#define T_FLIGHT 9
#define T_RACE 6
#define T_CROWD 9
#define T_BATTLE 10
#endif
#include "x86.h"
#endif
#ifndef EXPECT
#define EXPECT 0xE9DEFE70UL   /* the right check number of version 2 */
#endif
