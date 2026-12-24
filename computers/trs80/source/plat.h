/* plat.h : TRS-80 Model I, III and 4. The picture is made of blocks, six in a letter: 128 by 45 of them, under it a line of letters */
#ifndef PLAT
#define PLAT
#include <string.h>
#define PW 128
#define PH 45
#define HUDH 0
#include "draw1z.h"
#include "sprites.h"
#define MACHINE "TRS-80"
#define HZ 120	/* the clock counts 3 or 4 at each interrupt: Model I has 40 a second, III and 4 have 30. So all T_ must be multiples of 12 */
#define NS 64
#define HILLSTEP(i) (u8)((i)*4)
#define RL 27
#define COLS 7
#define ROWS 5
#define NMEN 24
#define NEAR 78
#define X(v) ((s16)(v)>>1)
#define Y(v) (((s16)(v)*72)>>8)
#ifndef T_FLIGHT
#define T_FLIGHT 48
#define T_RACE 48
#define T_CROWD 48
#define T_BATTLE 84
#endif
u16 now(void); void show(void); void look(u8 k); void blank(void); void type(u8 x,u8 y,u8 c,const char* t); void bar_(u8 n);
#define SKY(k) clear_to((k)==1?PH-RL:(k)==2?27:(k)==3?0:PH)
#define PAGE()
#define TEXT(x,y,c,t) type((x)+16,y,c,t)
#define HUD type(0,15,1,NAME[now_k]); bar_(0)
#define BAR(n) bar_(n)
#define IDLE
void song(u8); void hush(void); void voice(u8 n,u8 note,u8 loud);
#define drum(a)
#define VOICES 1
#include "block.h"
#endif
#ifndef EXPECT
#define EXPECT 0xD6BC6DF8UL
#endif
