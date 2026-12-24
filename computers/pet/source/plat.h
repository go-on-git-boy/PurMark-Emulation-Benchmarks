/* plat.h : Commodore PET 8032 (80 letters a line, 32 KB). The picture is made of the computer's own signs with quarters of a letter: 160 by 48 blocks */
#ifndef PLAT
#define PLAT
#define PW 160
#define PH 48
#define HUDH 0
#define STRIDE 20
#define MACHINE "COMMODORE PET"
#define HZ 50
#define NS 20
#define HILLSTEP(i) (u8)((i)*13)
#define RL 29
#define COLS 11
#define ROWS 8
#define NMEN 48
#define NEAR 78
#define BRICKS 255
#define X(v) ((s16)((v)*5)>>3)
#define Y(v) (((s16)(v)*77)>>8)
#ifndef T_FLIGHT
#define T_FLIGHT 27
#define T_RACE 16
#define T_CROWD 21
#define T_BATTLE 16
#endif
#include "draw6502.h"
#define SKY(k) clear_to((k)==1?PH-RL:(k)==2?29:(k)==3?0:PH)
#define PAGE()
void type(u8 x,u8 y,const char* t); void __fastcall__ bar_(u8 n);
#define TEXT(x,y,c,t) type((x)+24,(y)+4,t)
#define HUD type(0,24,NAME[now_k]); bar_(0)
#define BAR(n) bar_(n)
enum { C_GRID=1,C_SHIP=1,C_RIDGE=1,C_BAR=1,C_HILL=P25,C_HILL2=P25,C_GRASS1=P50,C_GRASS2=P75,C_EDGE1=1,C_EDGE2=0,C_ROAD=0,C_MARK=1,C_TOP=1,C_BLOCK=P50,C_CEIL=0,C_FLOOR=P12,C_WALL1=P50,C_WALL2=P75,C_WALL3=PH1,C_WALL4=P25,C_WALL5=P50,C_WALL6=PH2,C_AIR=0,C_T0=1,C_T1=1,C_T2=1,C_T3=1,C_T4=1 };
#define VOICES 2
#endif
#ifndef EXPECT
#define EXPECT 0xF7DFF095UL   /* the right check number of version 2 */
#endif
