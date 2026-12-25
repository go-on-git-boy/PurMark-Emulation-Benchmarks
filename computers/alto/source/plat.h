/* plat.h : Xerox Alto II, screen of 606 by 808 points. The picture is made of 64 by 96 blocks of 8 by 8 points, under it a line of letters */
#ifndef PLAT
#define PLAT
#include <string.h>
typedef unsigned char u8; typedef signed char s8; typedef unsigned int u16; typedef int s16;
#define W 64
#define H 96
#define SB 8
#define PAGES 16
#define HZ 154		/* the clock counts 1,260,000 a second in MAME, taken in pieces of 8192 (a real Alto: 1,680,000, there the scenes would be a quarter shorter) */
#define MACHINE "XEROX ALTO"
#define OWNDRAW
#ifndef T_FLIGHT
#define T_FLIGHT 32
#define T_RACE 48
#define T_CROWD 34
#define T_BATTLE 45
#endif
u16 now(void); void show(void); void type(u8 x,u8 y,const char* t); void look(u8 k); void gauge(u8 n); void song(u8 on); void hush(void);
#endif
#ifndef EXPECT
#define EXPECT 0x24B01477UL
#endif
