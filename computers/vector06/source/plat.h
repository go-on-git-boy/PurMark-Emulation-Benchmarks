/* plat.h : Vector-06C. The picture is made of 64 by 56 blocks of 4 by 4 points; the other three bit planes hold colours for bands of lines */
#ifndef PLAT
#define PLAT
#include <string.h>
typedef unsigned char u8; typedef signed char s8; typedef unsigned int u16; typedef int s16;
#define W 64
#define H 56
#define SB 8
#define PAGES 16
#define HZ 50
#define MACHINE "VECTOR-06C"
#define OWNDRAW
#ifndef T_FLIGHT
#define T_FLIGHT 16
#define T_RACE 17
#define T_CROWD 12
#define T_BATTLE 13
#endif
u16 now(void); void show(void); void type(u8 x,u8 y,const char* t); void look(u8 k); void gauge(u8 n); void song(u8 on); void hush(void);
#endif
#ifndef EXPECT
#define EXPECT 0xF58E89C1UL
#endif
