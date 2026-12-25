/* plat.h : SWTPC 6800 with a terminal of 80 by 24 letters at 9600 bits a second. The picture is made of 64 by 48 blocks, three on top of each other in one letter */
#ifndef PLAT
#define PLAT
typedef unsigned char u8; typedef signed char s8; typedef unsigned int u16; typedef int s16;
#define W 64
#define H 48
#define SB 8
#define PAGES 16
#define HZ 60
#define MACHINE "SWTPC 6800"
#define OWNDRAW
#ifndef T_FLIGHT
#define T_FLIGHT 29
#define T_RACE 35
#define T_CROWD 28
#define T_BATTLE 50
#endif
u16 now(void); void show(void); void type(u8 x,u8 y,const char* t); void look(u8 k); void gauge(u8 n); void song(u8 on); void hush(void);
#endif
#ifndef EXPECT
#define EXPECT 0xFFCDF0EAUL
#endif
