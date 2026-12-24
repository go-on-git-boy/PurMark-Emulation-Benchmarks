/* plat.h : NEC PC-8001 with 32 KB. The picture is made of small blocks, eight in a sign: 160 by 96 of them, one colour on black for each row of signs.
   The PC-8001 has no clock that a program could use for this. So the time a step takes was measured once (WORK) and is added to the count after every step; now() itself waits for one 250th of a second */
#ifndef PLAT
#define PLAT
#include <string.h>
#define PW 160
#define PH 96
#define HUDH 0
#include "draw1z.h"
#include "sprites.h"
#define MACHINE "PC-8001"
#define HZ 250
#define NS 20
#define HILLSTEP(i) (u8)((i)*13)
#define RL 58
#define COLS 7
#define ROWS 5
#define NMEN 24
#define NEAR 78
#define X(v) (((s16)(v)*5)>>3)
#define Y(v) (((s16)(v)*77)>>7)
#ifndef T_FLIGHT
#define T_FLIGHT 63
#define T_RACE 68
#define T_CROWD 76
#define T_BATTLE 56
#endif
u16 now(void); void show(void); void look(u8 k); void blank(void); void type(u8 x,u8 y,const char* t); void name_(const char* t); void bar_(u8 n);
#define SKY(k) clear_to((k)==1?PH-RL:(k)==2?58:(k)==3?0:PH)
#define PAGE()
#define TEXT(x,y,c,t) type((x)+4,(y)+2,t)
#define HUD name_(NAME[now_k])
#define BAR(n) bar_(n)
#define IDLE
void song(u8); void hush(void); void music(void); void voice(u8 n,u8 note,u8 loud); void drum(u8 a);
#define VOICES 1
enum { C_GRID=1,C_SHIP=1,C_RIDGE=1,C_BAR=1,C_HILL=P25,C_HILL2=P25,C_GRASS1=P50,C_GRASS2=P75,C_EDGE1=1,C_EDGE2=0,C_ROAD=0,C_MARK=1,C_TOP=1,C_BLOCK=P50,C_CEIL=0,C_FLOOR=P12,C_WALL1=P50,C_WALL2=P75,C_WALL3=PH1,C_WALL4=P25,C_WALL5=P50,C_WALL6=PH2,C_T0=1,C_T1=1,C_T2=1,C_T3=1,C_T4=1 };
#endif
#ifndef EXPECT
#define EXPECT 0xB944D055UL
#endif
