/* plat.h : Kaypro II. Its letters are all it has: a letter stands for two blocks, one above the other: 80 by 46 blocks, under it a line of letters */
#ifndef PLAT
#define PLAT
#include <string.h>
typedef unsigned char u8; typedef signed char s8; typedef unsigned int u16; typedef int s16;
#define W 80
#define H 46
#define SB 10
#define PAGES 24
#define HZ 60
#define MACHINE "KAYPRO II"
#ifndef T_FLIGHT
#define T_FLIGHT 38
#define T_RACE 35
#define T_CROWD 47
#define T_BATTLE 49
#endif
void poll(void);
#define ASK poll()
u16 now(void); void show(void); void type(u8 x,u8 y,const char* t); void look(u8 k); void gauge(u8 n);
#define song(a)
#define hush()
#endif
#ifndef EXPECT
#define EXPECT 0x48F2CC9FUL
#endif
