/* plat.h : Sharp MZ-700, also the MZ-800 in the mode of the MZ-700. The picture is made of small blocks, four in a sign: 80 by 48 of them, two colours for each row of signs */
#ifndef PLAT
#define PLAT
#include <string.h>
#define PW 80
#define PH 48
#define HUDH 0
#include "draw1z.h"
#include "sprites.h"
#define MACHINE "MZ-700"
#define HZ 50
#define NS 40
#define HILLSTEP(i) (u8)((i)*6)
#define RL 29
#define COLS 7
#define ROWS 5
#define NMEN 24
#define NEAR 78
#define X(v) (((s16)(v)*5)>>4)
#define Y(v) (((s16)(v)*77)>>8)
#ifndef T_FLIGHT
#define T_FLIGHT 6
#define T_RACE 7
#define T_CROWD 8
#define T_BATTLE 12
#endif
u16 now(void); void show(void); void look(u8 k); void blank(void); void type(u8 x,u8 y,const char* t); void bar_(u8 n);
#define SKY(k) clear_to((k)==1?PH-RL:(k)==2?29:(k)==3?0:PH)
#define PAGE()
#define TEXT(x,y,c,t) type((x)+4,(y)+4,t)
#define HUD type(0,24,NAME[now_k]); bar_(0)
#define BAR(n) bar_(n)
#define IDLE
void song(u8); void hush(void); void voice(u8 n,u8 note,u8 loud);
#define drum(a)
#define VOICES 1
#include "block.h"
#endif
#ifndef EXPECT
#define EXPECT 0xCDF36F3CUL
#endif
