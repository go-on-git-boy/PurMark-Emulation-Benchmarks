/* plat.h : Commodore Plus/4 (and C16 with 64 KB). The picture is put together in memory and copied into the screen's 8 KB */
#ifndef PLAT
#define PLAT
#define PW 256
#define PH 160
#define HUDH 16
#define STRIDE 32
#define MACHINE "PLUS/4"
#define HZ 50
#define NS 32
#define RL 96
#define COLS 11
#define ROWS 8
#define NMEN 48
#define NEAR 78
#define BRICKS 30
#define X(v) (v)
#define Y(v) (v)
#ifndef T_FLIGHT
#define T_FLIGHT 22
#define T_RACE 23
#define T_CROWD 22
#define T_BATTLE 24
#endif
#define MEN 20
#include "draw6502.h"
extern const u8 font8[];
#define SKY(k) clear_to((k)==1?PH-RL:(k)==2?96:(k)==3?0:PH)
#define PAGE() clear_to(PH+HUDH)
enum { C_GRID=1,C_SHIP=1,C_RIDGE=1,C_BAR=1,C_HILL=P25,C_HILL2=P25,C_GRASS1=P50,C_GRASS2=P75,C_EDGE1=1,C_EDGE2=0,C_ROAD=0,C_MARK=1,C_TOP=1,C_BLOCK=P50,C_CEIL=0,C_FLOOR=P12,C_WALL1=P50,C_WALL2=P75,C_WALL3=PH1,C_WALL4=P25,C_WALL5=P50,C_WALL6=PH2,C_AIR=0,C_T0=1,C_T1=1,C_T2=1,C_T3=1,C_T4=1 };
#define VOICES 3
#endif
#ifndef EXPECT
#define EXPECT 0x4919485FUL   /* the right check number of version 2 */
#endif
