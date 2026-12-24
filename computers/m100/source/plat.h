/* plat.h : TRS-80 Model 100. The picture is made of 64 by 56 blocks, two points wide, in the middle of the display, under it a line of letters */
#ifndef PLAT
#define PLAT
#include <string.h>
typedef unsigned char u8; typedef signed char s8; typedef unsigned int u16; typedef int s16;
#define W 64
#define H 56
#define SB 8
#define PAGES 8
#define PAGE8
#define HZ 64
#define MACHINE "MODEL 100"
#define OWNDRAW
void poll(void);
#define ASK poll()
#ifndef T_FLIGHT
#define T_FLIGHT 30
#define T_RACE 32
#define T_CROWD 26
#define T_BATTLE 26
#endif
u16 now(void); void show(void); void type(u8 x,u8 y,const char* t); void look(u8 k); void gauge(u8 n); void song(u8 on); void hush(void);
#endif
#ifndef EXPECT
#define EXPECT 0x2A0D8405UL
#endif
