/* plat.h : VTech Laser 200, 210, 310, VZ200, VZ300. The picture has 128 by 56 points, every line in one of two colours; the pages are in the letters of the picture chip */
#ifndef PLAT
#define PLAT
#include <string.h>
#define PW 128
#define PH 56
#define HUDH 0
#include "draw1z.h"
#include "sprites.h"
#define MACHINE "VTECH LASER"
#define HZ 50
#define NS 64
#define HILLSTEP(i) (u8)((i)*4)
#define RL 34
#define COLS 7
#define ROWS 5
#define NMEN 24
#define NEAR 78
#define X(v) ((s16)(v)>>1)
#define Y(v) (((s16)(v)*45)>>7)
#ifndef T_FLIGHT
#define T_FLIGHT 9
#define T_RACE 12
#define T_CROWD 12
#define T_BATTLE 20
#endif
u16 now(void); void show(void); void look(u8 k); void blank(void); void type(u8 x,u8 y,const char* t); void name_(const char* t); void bar_(u8 n);
#define SKY(k) clear_to((k)==1?PH-RL:(k)==2?33:(k)==3?0:PH)
#define PAGE()
#define TEXT(x,y,c,t) type(x,y,t)
#define HUD name_(NAME[now_k])
#define BAR(n) bar_(n)
#define IDLE
void song(u8); void hush(void); void voice(u8 n,u8 note,u8 loud);
#define VOICES 1
#define drum(a)
enum { C_GRID=1,C_SHIP=1,C_RIDGE=1,C_BAR=1,C_HILL=P25,C_HILL2=P25,C_GRASS1=P50,C_GRASS2=P75,C_EDGE1=1,C_EDGE2=0,C_ROAD=0,C_MARK=1,C_TOP=1,C_BLOCK=P50,C_CEIL=0,C_FLOOR=P12,C_WALL1=P50,C_WALL2=P75,C_WALL3=PH1,C_WALL4=P25,C_WALL5=P50,C_WALL6=PH2,C_T0=1,C_T1=1,C_T2=1,C_T3=1,C_T4=1 };
#endif
#ifndef EXPECT
#define EXPECT 0x335838B3UL
#endif
