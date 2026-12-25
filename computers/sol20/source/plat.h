/* plat.h : Processor Technology Sol-20, 16 KB. The picture is made of 64 by 42 blocks, three on top of each other in one letter of the 16 lines of 64, under it a line of letters */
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
#define MACHINE "SOL-20"
#define OWNDRAW
void poll(void);
#define ASK poll()
#ifndef T_FLIGHT
#define T_FLIGHT 26
#define T_RACE 26
#define T_CROWD 22
#define T_BATTLE 24
#endif
u16 now(void); void show(void); void type(u8 x,u8 y,const char* t); void look(u8 k); void gauge(u8 n); void song(u8 on); void hush(void);
#endif
#ifndef EXPECT
#define EXPECT 0x55E2B0FEUL
#endif
