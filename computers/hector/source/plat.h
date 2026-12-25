/* plat.h : Hector 2HR, 2HR+, HRX, MX. The picture is put together in the memory and copied to the screen, 224 by 172 points in three colours on black */
#ifndef PLAT
#define PLAT
#include <string.h>
#define PW 224
#define PH 160
#define HUDH 12
#include "draw1z.h"
#include "sprites.h"
#define MACHINE "HECTOR"
#define HZ 50
#define NS 28
#define HILLSTEP(i) (u8)((i)*9)
#define RL 96
#define COLS 7
#define ROWS 5
#define NMEN 24
#define NEAR 78
#define X(v) ((s16)((v)*7)>>3)
#define Y(v) (v)
#define T_FLIGHT 12
#define T_RACE 15
#define T_CROWD 15
#define T_BATTLE 14
extern volatile u16 tick; u16 now(void); void show(void); void look(u8 k); void blank(void);
#define SKY(k) clear_to((k)==1?PH-RL:(k)==2?96:(k)==3?0:PH)
void paper(void); void type(u8 x,u8 y,const char* t);
#define PAGE() paper()
#define TEXT(x,y,c,t) type(x,y,t)
#define IDLE
enum { C_GRID=1,C_SHIP=1,C_RIDGE=1,C_BAR=1,C_HILL=P25,C_HILL2=P25,C_GRASS1=P50,C_GRASS2=P75,C_EDGE1=1,C_EDGE2=0,C_ROAD=0,C_MARK=1,C_TOP=1,C_BLOCK=P50,C_CEIL=0,C_FLOOR=P12,C_WALL1=P50,C_WALL2=P75,C_WALL3=PH1,C_WALL4=P25,C_WALL5=P50,C_WALL6=PH2,C_T0=1,C_T1=1,C_T2=1,C_T3=1,C_T4=1 };
void hudtext(const char*); void song(u8); void hush(void);
#define VOICES 1
void drum(u8); void voice(u8 n,u8 note,u8 loud);
#endif
#ifndef EXPECT
#define EXPECT 0x46AA7452UL   /* the right check number of version 1 */
#endif
