/* sys.h : Neo Geo Pocket Color and Neo Geo Pocket, 60 pictures a second */
#ifdef COLOR
#define EXPECT 0x3281BACBul
#else
#define EXPECT 0x3281BACBul
#endif
#define T_FLIGHT 1
#define T_RACE 1
#define T_CROWD 1
#define T_BATTLE 3
#define N_FLIGHT 15
#define N_FLAKES 17
#define N_CARS 8
#define N_TREES 22
#define N_CROWD 24
#define N_CRYS 10
#define N_ROBOTS 20
#define N_SPARKS 16
#define VERSION 2
#define PH_FLIGHT 2
#define NEAR 1
#define FAR_ 240
#define NC 20
#define LS 1
#define CELL_W 8
#define CELL_H 8
#define SKY_T 0
#define FLOOR_T 1
#define WALL_T 5
#define TY0 1
#define shown() (shown_)
#define FILL(a,b,x) fill_(a,b,(u8)-(x))
#define LINE(x,b) (*lp++=(u8)-(x),*lp++=(b)?80:0)
#include "hw.h"
static u16 now(void) { u16 a; do a=tick; while (a!=tick); return a; }
