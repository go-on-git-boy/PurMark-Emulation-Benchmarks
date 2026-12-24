/* plat.h : BK-0010 with its 16 KB for programs. A picture of 128 by 96 blocks is put together in memory and copied to the screen, two lines for each */
#ifndef PLAT
#define PLAT
typedef unsigned char u8; typedef signed char s8; typedef unsigned int u16; typedef int s16;
void* memset(void* p,int v,unsigned n);
#define W 128
#define H 96
#define SB 16
#define MARCH
#define PAGES 17
#define HZ 92          /* 3 MHz / 32768 */
#define MACHINE "BK-0010"
#ifndef T_FLIGHT
#define T_FLIGHT 74
#define T_RACE 92
#define T_CROWD 89
#define T_BATTLE 93
#endif
u16 now(void); void show(void); void type(u8 x,u8 y,const char* t); void look(u8 k); void gauge(u8 n);
#define song(a)
#define hush()
#endif
#ifndef EXPECT
#define EXPECT 0x2D20982FUL   /* the right check number of version 2 */
#endif
