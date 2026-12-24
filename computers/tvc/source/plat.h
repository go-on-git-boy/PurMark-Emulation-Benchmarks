/* plat.h : Videoton TV Computer. The picture is put together in the upper memory and copied to the screen in four colours */
#ifndef PLAT
#define PLAT
#include <string.h>
#include "draw1z.h"
#include "sprites.h"
#define MACHINE "VIDEOTON TVC"
#define HZ 50
#define NS 32
#define RL 96
#define COLS 7
#define ROWS 5
#define NMEN 24
#define NEAR 78
#define X(v) (v)
#define Y(v) (v)
#define T_FLIGHT 19
#define T_RACE 21
#define T_CROWD 23
#define T_BATTLE 24
extern volatile u16 tick; u16 now(void); void show(void); void look(u8 k); void blank(void);
#define SKY(k) clear_to((k)==1?PH-RL:(k)==2?96:(k)==3?0:PH)
#define PAGE() clear_to(PH+HUDH)
#define IDLE
enum { C_GRID=1,C_SHIP=1,C_RIDGE=1,C_BAR=1,C_HILL=P25,C_HILL2=P25,C_GRASS1=P50,C_GRASS2=P75,C_EDGE1=1,C_EDGE2=0,C_ROAD=0,C_MARK=1,C_TOP=1,C_BLOCK=P50,C_CEIL=0,C_FLOOR=P12,C_WALL1=P50,C_WALL2=P75,C_WALL3=PH1,C_WALL4=P25,C_WALL5=P50,C_WALL6=PH2,C_T0=1,C_T1=1,C_T2=1,C_T3=1,C_T4=1 };
void hudtext(const char*); void song(u8); void hush(void);
#define VOICES 2

#define drum(a)
 void voice(u8 n,u8 note,u8 loud);
#endif
#ifndef EXPECT
#define EXPECT 0x498C0A3BUL   /* the right check number of version 1 */
#endif
