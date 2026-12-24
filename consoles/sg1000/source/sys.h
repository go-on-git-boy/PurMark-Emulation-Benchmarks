/* sys.h : SG-1000 */
#define T_FLIGHT 4
#define T_RACE 4
#define T_CROWD 2
#define T_BATTLE 10
#define VERSION 1
#define LOCAL static
#define EXPECT 0xB06A31C7ul
#define PH_FLIGHT 1
#define MAX 24
#define N_FLIGHT 10
#define N_FLAKES 12
#define N_CARS 4
#define N_TREES 8
#define N_CROWD 16
#define N_CRYS 4
#define N_ROBOTS 12
#define N_SPARKS 10
#define NEAR 1
#define FAR_ 240
#define NC_ 32
#define NC 32
#define LS 1
#define BENDS /* the road has three shapes only: this console can't move lines */
#define SKY_T 0
#define FLOOR_T 1
#define WALL_T 5
#define shown() (shown_)
#define FILL(a,b,x)
#define LINE(x,b) (*lp++=(b))
#include "hw.h"
static u16 now(void) { u16 a; do a=tick; while (a!=tick); return a; }
