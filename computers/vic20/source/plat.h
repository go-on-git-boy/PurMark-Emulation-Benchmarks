/* plat.h : Commodore VIC-20 with all its memory (35 KB more). The picture is made of 200 letters of 8 by 16 points */
#ifndef PLAT
#define PLAT
#define PW 160
#define PH 160
#define HUDH 16
#define STRIDE 20
#define MACHINE "VIC-20"
#define HZ 50
#define NS 20
#define HILLSTEP(i) (u8)((i)*13)
#define PAGES20
#define MOVE
#define RL 96
#define COLS 11
#define ROWS 8
#define NMEN 48
#define NEAR 78
#define BRICKS 255
#define X(v) ((s16)((v)*5)>>3)
#define Y(v) (v)
#ifndef T_FLIGHT
#define T_FLIGHT 23
#define T_RACE 21
#define T_CROWD 27
#define T_BATTLE 18
#endif
#include "draw6502.h"
extern const u8 font8[];
#define SKY(k) clear_to((k)==1?PH-RL:(k)==2?96:(k)==3?0:PH)
#define PAGE() clear_to(PH+HUDH)
enum { C_GRID=1,C_SHIP=1,C_RIDGE=1,C_BAR=1,C_HILL=P25,C_HILL2=P25,C_GRASS1=P50,C_GRASS2=P75,C_EDGE1=1,C_EDGE2=0,C_ROAD=0,C_MARK=1,C_TOP=1,C_BLOCK=P50,C_CEIL=0,C_FLOOR=P12,C_WALL1=P50,C_WALL2=P75,C_WALL3=PH1,C_WALL4=P25,C_WALL5=P50,C_WALL6=PH2,C_AIR=0,C_T0=1,C_T1=1,C_T2=1,C_T3=1,C_T4=1 };
#define VOICES 3
#endif
#ifndef EXPECT
#define EXPECT 0x8B8F859FUL   /* the right check number of version 2 */
#endif
