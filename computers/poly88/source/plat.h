/* plat.h : PolyMorphic Systems Poly-88 with its picture card (16 lines of 64 signs at F800) and 16 KB from 2000 on. The picture is made of 64 by 42 blocks, three on top of each other in one sign, under it a line of letters */
#ifndef PLAT
#define PLAT
#include <string.h>
typedef unsigned char u8; typedef signed char s8; typedef unsigned int u16; typedef int s16;
#define W 64
#define H 42
#define SB 8
#define PAGES 8
#define PAGE8
#define HZ 55
#define MACHINE "POLY-88"
#define OWNDRAW
void poll(void);
#define ASK poll()
#ifndef T_FLIGHT
#define T_FLIGHT 27
#define T_RACE 28
#define T_CROWD 23
#define T_BATTLE 25
#endif
u16 now(void); void show(void); void type(u8 x,u8 y,const char* t); void look(u8 k); void gauge(u8 n); void song(u8 on); void hush(void);
#endif
#ifndef EXPECT
#define EXPECT 0x49C96865UL
#endif
