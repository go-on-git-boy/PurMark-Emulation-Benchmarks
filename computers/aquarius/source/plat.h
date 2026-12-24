/* plat.h : Mattel Aquarius with 32 KB more memory. The picture is made of the small blocks, six in a sign: 80 by 72 of them, two colours for each row of signs.
   The Aquarius has no clock that a program could count on in the middle of its work. So the time a step takes was measured once (WORK) and is added to the count after every step; now() itself waits for one 250th of a second */
#ifndef PLAT
#define PLAT
#include <string.h>
#define PW 80
#define PH 72
#define HUDH 0
#include "draw1z.h"
#include "sprites.h"
#define MACHINE "AQUARIUS"
#define HZ 250
#define NS 40
#define HILLSTEP(i) (u8)((i)*6)
#define RL 42
#define COLS 7
#define ROWS 5
#define NMEN 24
#define NEAR 78
#define X(v) (((s16)(v)*5)>>4)
#define Y(v) (((s16)(v)*115)>>8)
#ifndef T_FLIGHT
#define T_FLIGHT 37
#define T_RACE 45
#define T_CROWD 48
#define T_BATTLE 62
#endif
u16 now(void); void show(void); void look(u8 k); void blank(void); void type(u8 x,u8 y,const char* t); void bar_(u8 n);
#define SKY(k) clear_to((k)==1?PH-RL:(k)==2?42:(k)==3?0:PH)
#define PAGE()
#define TEXT(x,y,c,t) type((x)+4,(y)+4,t)
#define HUD type(1,0,NAME[now_k]); bar_(0)
#define BAR(n) bar_(n)
#define IDLE
void song(u8); void hush(void); void music(void); void voice(u8 n,u8 note,u8 loud);
#define drum(a)
#define VOICES 1
#include "block.h"
#endif
#ifndef EXPECT
#define EXPECT 0xC1AD2D03UL
#endif
