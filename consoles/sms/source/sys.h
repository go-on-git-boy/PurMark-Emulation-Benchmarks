/* sys.h : Master System and Game Gear */
#define T_FLIGHT 2
#define T_RACE 4
#define T_CROWD 2
#ifdef GG
#define T_BATTLE 6
#else
#define T_BATTLE 10
#endif
#define VERSION 1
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
#define EXPECT 0x57327193ul
#define N_FLIGHT 9
#define N_FLAKES 14
#define N_CARS 6
#define N_TREES 18
#define N_CROWD 14
#define N_CRYS 5
#else
#define CX 0
#define CY 0
#define EXPECT 0x61B94188ul
#define N_FLIGHT 10
#define N_FLAKES 18
#define N_CARS 6
#define N_TREES 18
#define N_CROWD 18
#define N_CRYS 6
#endif
#ifdef GG
#define N_ROBOTS 8
#define N_SPARKS 6
#else
#define N_ROBOTS 12
#define N_SPARKS 12
#endif
#define SKY_T 0
#define FLOOR_T 1
#define WALL_T 5
#define shown() (shown_)
#define FILL(a,b,x) fill_((b)-(a),(u8)(x))
#define LINE(x,b) (*lp++=(u8)(x),*lp++=(b)?0xFF:0xFD)
#include "hw.h"
static u16 now(void) { u16 a; do a=tick; while (a!=tick); return a; }
