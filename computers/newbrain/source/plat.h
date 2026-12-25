/* plat.h : Grundy NewBrain. The picture is made of 40 by 23 letters, and every letter stands for two by two blocks: signs that look like them, such as / or [ or #. Under it a line of letters */
#ifndef PLAT
#define PLAT
#include <string.h>
typedef unsigned char u8; typedef signed char s8; typedef unsigned int u16; typedef int s16;
#define W 80
#define H 46
#define SB 10
#define PAGES 24
#define HZ 50
#define MACHINE "NEWBRAIN"
#ifndef T_FLIGHT
#define T_FLIGHT 20
#define T_RACE 19
#define T_CROWD 24
#define T_BATTLE 25
#endif
void poll(void);
#define ASK poll()
u16 now(void); void show(void); void type(u8 x,u8 y,const char* t); void look(u8 k); void gauge(u8 n);
void song(u8 on); void hush(void);
#endif
#ifndef EXPECT
#define EXPECT 0x558660C3UL
#endif
