/* plat.h : Osborne 1. The picture is made of the computer's own signs with quarters of a letter: 96 by 46 blocks, under it a line of letters */
#ifndef PLAT
#define PLAT
#include <string.h>
typedef unsigned char u8; typedef signed char s8; typedef unsigned int u16; typedef int s16;
#define W 96
#define H 46
#define SB 12
#define PAGES 24
#define HZ 60
#define MACHINE "OSBORNE 1"
#ifndef T_FLIGHT
#define T_FLIGHT 26
#define T_RACE 25
#define T_CROWD 38
#define T_BATTLE 35
#endif
void poll(void);
#define ASK poll()
u16 now(void); void show(void); void type(u8 x,u8 y,const char* t); void look(u8 k); void gauge(u8 n);
void song(u8 on); void hush(void);
#endif
#ifndef EXPECT
#define EXPECT 0x4B68C4C2UL
#endif
