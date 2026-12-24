/* plat.h : Luxor ABC 80 with 16 KB. The picture is made of blocks, six in a sign: 78 by 69 of them */
#ifndef PLAT
#define PLAT
#include <string.h>
typedef unsigned char u8; typedef signed char s8; typedef unsigned int u16; typedef int s16;
#define W 78
#define H 69
#define SB 10
#define PAGES 24
#define HZ 50
#define MACHINE "ABC 80"
#ifndef T_FLIGHT
#define T_FLIGHT 28
#define T_RACE 28
#define T_CROWD 29
#define T_BATTLE 48
#endif
u16 now(void); void show(void); void type(u8 x,u8 y,const char* t); void look(u8 k); void gauge(u8 n); void song(u8 on); void hush(void);
#endif
#ifndef EXPECT
#define EXPECT 0x87ECF2B7UL
#endif
