/* plat.h : Compucolor II. The picture is made of 64 by 31 letters without a sign in them: only their ground is seen, and it has a colour of its own in every place. Under it a line of letters */
#ifndef PLAT
#define PLAT
#include <string.h>
typedef unsigned char u8; typedef signed char s8; typedef unsigned int u16; typedef int s16;
#define W 64
#define H 32
#define SB 8
#define PAGES 16
#define HZ 60
#define MACHINE "COMPUCOLOR"
#define OWNDRAW
void poll(void);
#define ASK poll()
#ifndef T_FLIGHT
#define T_FLIGHT 28
#define T_RACE 24
#define T_CROWD 22
#define T_BATTLE 21
#endif
u16 now(void); void show(void); void type(u8 x,u8 y,const char* t); void look(u8 k); void gauge(u8 n); void song(u8 on); void hush(void);
#endif
#ifndef EXPECT
#define EXPECT 0x5A425385UL
#endif
