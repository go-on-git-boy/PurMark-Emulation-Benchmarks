/* plat.h : Hitachi Basic Master Jr.. The picture is made of 64 by 44 blocks of four by four points, under it a line of letters. The two pages use our letters, 32 by 24 */
#ifndef PLAT
#define PLAT
typedef unsigned char u8; typedef signed char s8; typedef unsigned int u16; typedef int s16;
#define W 64
#define H 44
#define SB 8
#define PAGES 16
#define HZ 60
#define MACHINE "BASIC MASTER JR"
#define OWNDRAW
#ifndef T_FLIGHT
#define T_FLIGHT 36
#define T_RACE 36
#define T_CROWD 29
#define T_BATTLE 30
#endif
u16 now(void); void show(void); void type(u8 x,u8 y,const char* t); void look(u8 k); void gauge(u8 n); void song(u8 on); void hush(void);
#endif
#ifndef EXPECT
#define EXPECT 0xFC2BD418UL
#endif
