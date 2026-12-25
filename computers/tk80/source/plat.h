/* plat.h : NEC TK-80 with the picture unit TK-80BS, 16 lines of 32 letters. The picture is made of 64 by 28 blocks, four in one letter, under it a line of letters */
#ifndef PLAT
#define PLAT
#include <string.h>
typedef unsigned char u8; typedef signed char s8; typedef unsigned int u16; typedef int s16;
#define W 64
#define H 28
#define SB 8
#define PAGES 15
#define HZ 60
#define MACHINE "NEC TK-80"
#define OWNDRAW
#ifndef T_FLIGHT
#define T_FLIGHT 46
#define T_RACE 41
#define T_CROWD 43
#define T_BATTLE 37
#endif
u16 now(void); void show(void); void type(u8 x,u8 y,const char* t); void look(u8 k); void gauge(u8 n); void song(u8 on); void hush(void);
#endif
#ifndef EXPECT
#define EXPECT 0x4C86768FUL
#endif
