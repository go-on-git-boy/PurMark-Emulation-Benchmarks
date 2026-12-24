/* plat.h : Acorn Electron. The picture is put together in memory and copied to the screen, which has its bytes in small columns of 8 */
#ifndef PLAT
#define PLAT
#define PW 224
#define PH 160
#define HUDH 12
#define STRIDE 28
#define MACHINE "ELECTRON"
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
#ifndef T_FLIGHT
#define T_FLIGHT 14
#define T_RACE 16
#define T_CROWD 18
#define T_BATTLE 14
#endif
#include "draw6502.h"
extern const u8 font8[];
#define SKY(k) clear_to((k)==1?PH-RL:(k)==2?96:(k)==3?0:PH)
#define HUDLETTERS
#define PAGE() paper()
void paper(void); void type(u8 x,u8 y,const char* t);
#define TEXT(x,y,c,t) type((x)+4,(y)*15+12,t)
enum { C_GRID=1,C_SHIP=1,C_RIDGE=1,C_BAR=1,C_HILL=P25,C_HILL2=P25,C_GRASS1=P50,C_GRASS2=P75,C_EDGE1=1,C_EDGE2=0,C_ROAD=0,C_MARK=1,C_TOP=1,C_BLOCK=P50,C_CEIL=0,C_FLOOR=P12,C_WALL1=P50,C_WALL2=P75,C_WALL3=PH1,C_WALL4=P25,C_WALL5=P50,C_WALL6=PH2,C_AIR=0,C_T0=1,C_T1=1,C_T2=1,C_T3=1,C_T4=1 };
#define VOICES 1
#endif
#ifndef EXPECT
#define EXPECT 0xA88E0E73UL
#endif
