/* plat.h : NEC PC-6001 with 32 KB. The picture has 128 by 80 points, each two lines high and in one of two colours for every line; the pages have 256 by 192 points */
#ifndef PLAT
#define PLAT
#include <string.h>
#define PW 128
#define PH 80
#define HUDH 0
#include "draw1z.h"
#include "sprites.h"
#define MACHINE "PC-6001"
#define HZ 50
#define NS 64
#define HILLSTEP(i) (u8)((i)*4)
#define RL 48
#define COLS 7
#define ROWS 5
#define NMEN 24
#define NEAR 78
#define X(v) ((s16)(v)>>1)
#define Y(v) ((s16)(v)>>1)
#ifndef T_FLIGHT
#define T_FLIGHT 8
#define T_RACE 11
#define T_CROWD 11
#define T_BATTLE 19
#endif
u16 now(void); void show(void); void look(u8 k); void blank(void); void type(u8 x,u8 y,const char* t); void name_(const char* t); void bar_(u8 n);
#define SKY(k) clear_to((k)==1?PH-RL:(k)==2?48:(k)==3?0:PH)
#define PAGE()
#define TEXT(x,y,c,t) type(x,y,t)
#define HUD name_(NAME[now_k])
#define BAR(n) bar_(n)
#define IDLE
void song(u8); void hush(void); void voice(u8 n,u8 note,u8 loud); void drum(u8 a);
#define VOICES 3
enum { C_GRID=1,C_SHIP=1,C_RIDGE=1,C_BAR=1,C_HILL=P25,C_HILL2=P25,C_GRASS1=P50,C_GRASS2=P75,C_EDGE1=1,C_EDGE2=0,C_ROAD=0,C_MARK=1,C_TOP=1,C_BLOCK=P50,C_CEIL=0,C_FLOOR=P12,C_WALL1=P50,C_WALL2=P75,C_WALL3=PH1,C_WALL4=P25,C_WALL5=P50,C_WALL6=PH2,C_T0=1,C_T1=1,C_T2=1,C_T3=1,C_T4=1 };
#endif
#ifndef EXPECT
#define EXPECT 0x7A30165FUL
#endif
