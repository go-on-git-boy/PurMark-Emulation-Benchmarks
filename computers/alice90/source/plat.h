/* plat.h : Matra Alice 32 and 90. The picture is made of blocks, six in a sign of our own: 64 by 66 of them, 32 signs in the middle of the 40 */
#ifndef PLAT
#define PLAT
typedef unsigned char u8; typedef signed char s8; typedef unsigned int u16; typedef int s16;
#define W 64
#define H 66
#define SB 8
#define PAGES 24
#define HZ 60
#define MACHINE "ALICE 90"
#define OWNDRAW
#ifndef T_FLIGHT
#define T_FLIGHT 23
#define T_RACE 26
#define T_CROWD 19
#define T_BATTLE 19
#endif
u16 now(void); void show(void); void type(u8 x,u8 y,const char* t); void look(u8 k); void gauge(u8 n); void song(u8 on); void hush(void);
#endif
#ifndef EXPECT
#define EXPECT 0xB11C5DFBUL
#endif
