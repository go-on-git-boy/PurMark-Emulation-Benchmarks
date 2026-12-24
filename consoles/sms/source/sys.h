/* sys.h : Master System and Game Gear */
#define T_RACE 4
#ifdef GG
#define T_FLIGHT 2
#define T_CROWD 2
#define T_BATTLE 6
#else
#define T_FLIGHT 3
#define T_CROWD 3
#define T_BATTLE 10
#endif
#define VERSION 2
#define LOCAL static
#define PH_FLIGHT 1
#define CELL_W 8
#define CELL_H 16
#define MIRRORED
#define NEAR 1
#define FAR_ 240
#ifdef GG
#define NC_ 20
#else
#define NC_ 32
#endif
#define NC (W/8)
#define LS 2
#ifdef GG
#define CX 6
#define CY 3
#define EXPECT 0x1A3A76D6ul
#define N_FLIGHT 20
#define N_FLAKES 31
#define N_CARS 12
#define N_TREES 36
#define N_CROWD 25
#define N_CRYS 9
#else
#define CX 0
#define CY 0
#define EXPECT 0x83309A0Ful
#define N_FLIGHT 23
#define N_FLAKES 41
#define N_CARS 12
#define N_TREES 36
#define N_CROWD 36
#define N_CRYS 12
#endif
#ifdef GG
#define N_ROBOTS 14
#define N_SPARKS 10
#else
#define N_ROBOTS 22
#define N_SPARKS 22
#endif
#define SKY_T 0
#define FLOOR_T 1
#define WALL_T 5
#define shown() (shown_)
#define FILL(a,b,x) fill_((b)-(a),(u8)(x))
#define LINE(x,b) (*lp++=(u8)(x),*lp++=(b)?0xFF:0xFD)
#include "hw.h"
static u16 now(void) { u16 a; do a=tick; while (a!=tick); return a; }
