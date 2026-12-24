/* sys.h : TurboGrafx-CD / PC Engine CD, with the Super CD-ROM's memory */
#define T_FLIGHT 1
#define T_RACE 2
#define T_CROWD 2
#define T_BATTLE 3
#define VERSION 1
#define EXPECT 0xC20ECEA6ul
#define PH_FLIGHT 2
#define N_FLIGHT 14
#define N_FLAKES 20
#define N_CARS 20
#define N_TREES 56
#define N_CROWD 52
#define N_CRYS 16
#define N_ROBOTS 19
#define N_SPARKS 24
#define NEAR 1
#define FAR_ 240
#define NC 32
#define LS 1
#define CELL_W 16
#define CELL_H 16
#define SKY_T 0
#define FLOOR_T 1
#define WALL_T 5
#define shown() (shown_)
#define FILL(a,b,x) fill_(a,b,(u8)-(x))
#define LINE(x,b) (*lp++=(u8)-(x),*lq++=(b)?1:0)
#include "hw.h"
static u16 now(void) { u16 a; do a=tick; while (a!=tick); return a; }
