/* sys.h : WonderSwan and WonderSwan Color, 75.47 pictures a second */
#define HZ 75
#define SECS "41.7"
#define BEAT 9
#ifdef WSC
#define T_FLIGHT 1
#define T_RACE 1
#define T_CROWD 1
#define T_BATTLE 2
#define EXPECT 0xACF15078ul
#define N_FLIGHT 16
#define N_FLAKES 24
#define N_CARS 10
#define N_TREES 28
#define N_CROWD 28
#define N_CRYS 6
#define N_ROBOTS 14
#define N_SPARKS 20
#else
#define T_FLIGHT 1
#define T_RACE 1
#define T_CROWD 1
#define T_BATTLE 2
#define EXPECT 0xF1289CE8ul
#define N_FLIGHT 12
#define N_FLAKES 20
#define N_CARS 8
#define N_TREES 24
#define N_CROWD 24
#define N_CRYS 6
#define N_ROBOTS 14
#define N_SPARKS 16
#endif
#define VERSION 1
#define PH_FLIGHT 2
#define NEAR 1
#define FAR_ 240
#define NC 28
#define LS 1
#define CELL_W 8
#define CELL_H 8
#define SKY_T 0
#define FLOOR_T 1
#define WALL_T 5
#define shown() (shown_)
#define FILL(a,b,x) fill_(a,b,(u8)-(x))
#define LINE(x,b) (*lp++=(u8)-(x),*lq++=(b)?88:0)
#include "hw.h"
static u16 now(void) { u16 a; do a=tick; while (a!=tick); return a; }
