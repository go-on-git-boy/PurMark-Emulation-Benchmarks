/* plat.h : Heathkit H89 with its terminal of 80 by 24 letters at 9600 bits a second. The picture is made of 64 by 48 blocks, three on top of each other in one letter */
#ifndef PLAT
#define PLAT
#include <string.h>
typedef unsigned char u8; typedef signed char s8; typedef unsigned int u16; typedef int s16;
#define W 64
#define H 48
#define SB 8
#define PAGES 16
#define HZ 62
#define MACHINE "HEATHKIT H89"
#define OWNDRAW
#ifndef T_FLIGHT
#define T_FLIGHT 40
#define T_RACE 48
#define T_CROWD 36
#define T_BATTLE 68
#endif
u16 now(void); void show(void); void type(u8 x,u8 y,const char* t); void look(u8 k); void gauge(u8 n); void song(u8 on); void hush(void);
#endif
#ifndef EXPECT
#define EXPECT 0xFA02C187UL
#endif
