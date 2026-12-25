/* plat.h : Ohio Scientific Challenger 1P. The picture is made of 64 by 56 blocks, four in each sign of the 32 by 32, under it a line of letters */
#ifndef PLAT
#define PLAT
typedef unsigned char u8; typedef signed char s8; typedef unsigned int u16; typedef int s16;
#define W 64
#define H 56
#define SB 8
#define PAGES 16
#define HZ 30
#define MACHINE "OHIO C1P"
#define OWNDRAW
void poll(void);
#define ASK poll()
#ifndef T_FLIGHT
#define T_FLIGHT 11
#define T_RACE 12
#define T_CROWD 10
#define T_BATTLE 10
#endif
u16 now(void); void show(void); void type(u8 x,u8 y,const char* t); void look(u8 k); void gauge(u8 n); void song(u8 on); void hush(void);
#endif
#ifndef EXPECT
#define EXPECT 0x934CDC59UL
#endif
