/* plat.h : PEL Orao. The picture is made of 64 by 56 blocks of four by four points, under it a line of letters.
   The Orao has no clock. So the time a step takes was measured once (T_*) and is added to the count after every step; now() itself waits for one 250th of a second */
#ifndef PLAT
#define PLAT
typedef unsigned char u8; typedef signed char s8; typedef unsigned int u16; typedef int s16;
#define W 64
#define H 56
#define SB 8
#define PAGES 16
#define HZ 250
#define MACHINE "ORAO"
#define OWNDRAW
#ifndef T_FLIGHT
#define T_FLIGHT 91
#define T_RACE 104
#define T_CROWD 88
#define T_BATTLE 84
#endif
u16 now(void); void show(void); void type(u8 x,u8 y,const char* t); void look(u8 k); void gauge(u8 n); void song(u8 on); void hush(void);
#endif
#ifndef EXPECT
#define EXPECT 0xE7C260F8UL
#endif
