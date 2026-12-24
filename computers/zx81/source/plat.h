/* plat.h : ZX81 with 16 KB of memory, SLOW mode. The picture is made of the computer's own signs with quarters of a letter: 64 by 44 blocks */
#ifndef PLAT
#define PLAT
#include <string.h>
typedef unsigned char u8; typedef signed char s8; typedef unsigned int u16; typedef int s16;
#define W 64
#define H 44
#define SB 8
#define FASTZ
#define PAGES 24
#define HZ 50
#define MACHINE "ZX81"
#ifndef T_FLIGHT
#define T_FLIGHT 28
#define T_RACE 35
#define T_CROWD 28
#define T_BATTLE 35
#endif
u16 now(void); void show(void); void type(u8 x,u8 y,const char* t); void look(u8 k); void gauge(u8 n);
#define song(a)
#define hush()
#endif
#ifndef EXPECT
#define EXPECT 0xD22692EDUL   /* the right check number of version 2 */
#endif
