/* plat.h : Nascom 2 with 32 KB or more. The picture is made of the block signs, six in each: 96 by 45 of them, under it a line of letters */
#ifndef PLAT
#define PLAT
#include <string.h>
#define PW 96
#define PH 45
#define HUDH 0
#include "draw1z.h"
#include "sprites.h"
#define MACHINE "NASCOM 2"
#define HZ 109
#define NS 48
#define HILLSTEP(i) (u8)((i)*16/3)
#define RL 27
#define COLS 7
#define ROWS 5
#define NMEN 24
#define NEAR 78
#define X(v) (((s16)(v)*3)>>3)
#define Y(v) (((s16)(v)*72)>>8)
#ifndef T_FLIGHT
#define T_FLIGHT 12
#define T_RACE 16
#define T_CROWD 20
#define T_BATTLE 24
#endif
u16 now(void); void show(void); void look(u8 k); void blank(void); void type(u8 x,u8 y,const char* t); void bar_(u8 n);
#define SKY(k) clear_to((k)==1?PH-RL:(k)==2?27:(k)==3?0:PH)
#define PAGE()
#define TEXT(x,y,c,t) type((x)+8,y,t)
#define HUD type(0,15,NAME[now_k]); bar_(0)
#define BAR(n) bar_(n)
#define IDLE
void poll(void);
#define ASK poll()
#define song(a)
#define hush()
#include "block.h"
#endif
#ifndef EXPECT
#define EXPECT 0xCE2750FEUL
#endif
