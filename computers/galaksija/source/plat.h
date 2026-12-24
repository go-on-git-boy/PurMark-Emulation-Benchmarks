/* plat.h : Galaksija with 6 KB. The picture is made of the computer's own signs with six blocks: 64 by 45 */
#ifndef PLAT
#define PLAT
#include <string.h>
typedef unsigned char u8; typedef signed char s8; typedef unsigned int u16; typedef int s16;
#define W 64
#define H 45
#define SB 8
#define PAGES 16
#define HZ 50
#define MACHINE "GALAKSIJA"
#ifndef T_FLIGHT
#define T_FLIGHT 17
#define T_RACE 17
#define T_CROWD 17
#define T_BATTLE 21
#endif
u16 now(void); void show(void); void type(u8 x,u8 y,const char* t); void look(u8 k); void gauge(u8 n);
#define song(a)
#define hush()
#endif
#ifndef EXPECT
#define EXPECT 0x3F95   /* the right check number of version 2 */
#endif
