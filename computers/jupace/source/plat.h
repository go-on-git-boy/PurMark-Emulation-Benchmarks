/* plat.h : Jupiter Ace with 16 KB more memory. The picture is made of signs with quarters of a letter: 64 by 46 blocks */
#ifndef PLAT
#define PLAT
#include <string.h>
typedef unsigned char u8; typedef signed char s8; typedef unsigned int u16; typedef int s16;
#define W 64
#define H 46
#define SB 8
#define PAGES 24
#define HZ 50
#define MACHINE "JUPITER ACE"
#ifndef T_FLIGHT
#define T_FLIGHT 25
#define T_RACE 20
#define T_CROWD 23
#define T_BATTLE 28
#endif
u16 now(void); void show(void); void type(u8 x,u8 y,const char* t); void look(u8 k); void gauge(u8 n); void song(u8 on); void hush(void);
#endif
#ifndef EXPECT
#define EXPECT 0xCB73BAABUL
#endif
