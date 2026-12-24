/* plat.h : Philips P2000T. The picture is made of the teletext blocks, six in a letter: 78 by 66 of them, the colour for each row of letters */
#ifndef PLAT
#define PLAT
#include <string.h>
#define PW 80
#define PH 66
#define HUDH 0
#include "draw1z.h"
#include "sprites.h"
#define MACHINE "P2000T"
#define HZ 50
#define NS 40
#define HILLSTEP(i) (u8)((i)*6)
#define RL 40
#define COLS 11
#define ROWS 8
#define NMEN 48
#define NEAR 78
#define BRICKS 255   /* too few blocks for them */
#define X(v) (((s16)(v)*5)>>4)
#define Y(v) (((s16)(v)*106)>>8)
#ifndef T_FLIGHT
#define T_FLIGHT 15
#define T_RACE 14
#define T_CROWD 15
#define T_BATTLE 20
#endif
u16 now(void); void show(void); void look(u8 k); void blank(void); void type(u8 x,u8 y,u8 c,const char* t); void bar_(u8 n);
#define SKY(k) clear_to((k)==1?PH-RL:(k)==2?40:(k)==3?0:PH)
#define PAGE()
#define TEXT(x,y,c,t) type((x)+3,(y)+4,c,t)
#define HUD type(1,23,1,NAME[now_k]); bar_(0)
#define BAR(n) bar_(n)
#define IDLE
void song(u8); void hush(void); void voice(u8 n,u8 note,u8 loud);
#define drum(a)
#define VOICES 2
#include "block.h"
#endif
#ifndef EXPECT
#define EXPECT 0x7A478053UL   /* the right check number of version 2 */
#endif
