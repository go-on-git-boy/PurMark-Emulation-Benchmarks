/* plat.h : Sinclair ZX80 with 16 KB. The picture is made of the computer's own signs with quarters of a letter: 64 by 44 blocks.
   The processor of the ZX80 makes the television picture itself, and while it calculates there is none. So now() shows the picture once (a 50th of a second),
   and every step shows it five times. The time a step takes to calculate was measured once (T_*) and is added to the count */
#ifndef PLAT
#define PLAT
#include <string.h>
typedef unsigned char u8; typedef signed char s8; typedef unsigned int u16; typedef int s16;
#define W 64
#define H 44
#define SB 8
#define PAGES 24
#define HZ 50
#define MACHINE "ZX80"
#ifndef T_FLIGHT
#define T_FLIGHT 23
#define T_RACE 20
#define T_CROWD 25
#define T_BATTLE 22
#endif
#define FIELDS 5
#define OWNPICTURE
u16 now(void); void show(void); void type(u8 x,u8 y,const char* t); void look(u8 k); void gauge(u8 n);
#define song(a)
#define hush()
#endif
#ifndef EXPECT
#define EXPECT 0x7E9291E3UL
#endif
