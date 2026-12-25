/* plat.h : DAI Personal Computer. The picture is made of 64 by 56 blocks of the coarsest kind of points (88 a line), every line with a colour of its own. Under it a line of letters */
#ifndef PLAT
#define PLAT
#include <string.h>
typedef unsigned char u8; typedef signed char s8; typedef unsigned int u16; typedef int s16;
#define W 64
#define H 56
#define SB 8
#define PAGES 16
#define HZ 100
#define MACHINE "DAI"
#define OWNDRAW
#ifndef T_FLIGHT
#define T_FLIGHT 40
#define T_RACE 44
#define T_CROWD 31
#define T_BATTLE 32
#endif
u16 now(void); void show(void); void type(u8 x,u8 y,const char* t); void look(u8 k); void gauge(u8 n); void song(u8 on); void hush(void);
#endif
#ifndef EXPECT
#define EXPECT 0x8E7BF10BUL
#endif
