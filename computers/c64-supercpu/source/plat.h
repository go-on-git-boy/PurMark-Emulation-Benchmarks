/* plat.h : Commodore 64 with a SuperCPU (65816 at 20 MHz). The picture is put together in memory, a bit a point, and copied to one of two pictures of the VIC, whose fields of 8 by 8 points have two colours each */
#ifndef PLAT
#define PLAT
#define PW 256
#define PH 160
#define HUDH 12
#define STRIDE 32
#define MACHINE "SUPERCPU"
#define HZ 50
#define NS 32
#define HILLSTEP(i) (u8)((i)*8)
#define RL 96
#define COLS 9
#define ROWS 7
#define NMEN 48
#define NEAR 78
#define X(v) (v)
#define Y(v) (v)
#ifndef T_FLIGHT
#define T_FLIGHT 3
#define T_RACE 3
#define T_CROWD 3
#define T_BATTLE 3
#endif
#include "draw6502.h"
extern const u8 font8[];
#define SKY(k) clear_to((k)==1?PH-RL:(k)==2?96:(k)==3?0:PH)
#define PAGE() clear_to(PH+HUDH)
enum { C_GRID=1,C_SHIP=1,C_RIDGE=1,C_BAR=1,C_HILL=P25,C_HILL2=P25,C_GRASS1=P50,C_GRASS2=P75,C_EDGE1=1,C_EDGE2=0,C_ROAD=0,C_MARK=1,C_TOP=1,C_BLOCK=P50,C_CEIL=0,C_FLOOR=P12,C_WALL1=P50,C_WALL2=P75,C_WALL3=PH1,C_WALL4=P25,C_WALL5=P50,C_WALL6=PH2,C_AIR=0,C_T0=1,C_T1=1,C_T2=1,C_T3=1,C_T4=1 };
#define VOICES 3
#endif
#ifndef EXPECT
#define EXPECT 0x68B96126UL
#endif
