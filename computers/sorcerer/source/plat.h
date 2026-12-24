/* plat.h : Exidy Sorcerer with 32 KB or more. The picture is made of our own signs with six blocks each: 128 by 87 of them, under it a line of letters */
#ifndef PLAT
#define PLAT
#include <string.h>
#define PW 128
#define PH 87
#define HUDH 0
#include "draw1z.h"
#include "sprites.h"
#define MACHINE "SORCERER"
#define HZ 100
#define NS 64
#define HILLSTEP(i) (u8)((i)*4)
#define RL 52
#define COLS 7
#define ROWS 5
#define NMEN 24
#define NEAR 78
#define X(v) ((s16)(v)>>1)
#define Y(v) (((s16)(v)*139)>>8)
#ifndef T_FLIGHT
#define T_FLIGHT 36
#define T_RACE 43
#define T_CROWD 45
#define T_BATTLE 67
#endif
u16 now(void); void show(void); void look(u8 k); void blank(void); void type(u8 x,u8 y,const char* t); void bar_(u8 n);
#define SKY(k) clear_to((k)==1?PH-RL:(k)==2?52:(k)==3?0:PH)
#define PAGE()
#define TEXT(x,y,c,t) type((x)+16,1+(y)*2-((y)>1)-((y)>7)-((y)>12),t)
#define HUD type(0,29,NAME[now_k]); bar_(0)
#define BAR(n) bar_(n)
#define IDLE
#define song(a)
#define hush()
#include "block.h"
#endif
#ifndef EXPECT
#define EXPECT 0xA327FB7CUL
#endif
