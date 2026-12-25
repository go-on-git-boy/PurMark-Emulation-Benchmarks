/* plat.h : Philips VG 5000 with 16 KB. The picture is made of blocks, six in a sign of our own: 78 by 69 of them */
#ifndef PLAT
#define PLAT
#include <string.h>
typedef unsigned char u8; typedef signed char s8; typedef unsigned int u16; typedef int s16;
#define W 78
#define H 69
#define SB 10
#define PAGES 24
#define HZ 50
#define MACHINE "VG 5000"
#ifndef T_FLIGHT
#define T_FLIGHT 23
#define T_RACE 24
#define T_CROWD 24
#define T_BATTLE 41
#endif
u16 now(void); void show(void); void type(u8 x,u8 y,const char* t); void look(u8 k); void gauge(u8 n); void song(u8 on); void hush(void);
#endif
#ifndef EXPECT
#define EXPECT 0x18EE1B0DUL
#endif
