/* plat.h : KIM-1 with two cards by Micro Technology Unlimited: the K-1008 Visible Memory (320 by 200 points, 6000 to 7FFF) and the K-1016 with 16 KB (2000 to 5FFF).
   The picture is made of 64 by 45 blocks of four by four points, under it a line of letters. The clock is the timer of the second 6530 chip */
#ifndef PLAT
#define PLAT
typedef unsigned char u8; typedef signed char s8; typedef unsigned int u16; typedef int s16;
#define W 64
#define H 45
#define SB 8
#define PAGES 16
#define HZ 61
#define MACHINE "KIM-1"
#define OWNDRAW
void poll(void);
#define ASK poll()
#ifndef T_FLIGHT
#define T_FLIGHT 22
#define T_RACE 21
#define T_CROWD 19
#define T_BATTLE 19
#endif
u16 now(void); void show(void); void type(u8 x,u8 y,const char* t); void look(u8 k); void gauge(u8 n); void song(u8 on); void hush(void);
#endif
#ifndef EXPECT
#define EXPECT 0xBF2367C3UL
#endif
