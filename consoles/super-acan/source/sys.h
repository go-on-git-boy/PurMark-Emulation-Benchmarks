/* sys.h : Super A'can */
#define T_FLIGHT 2
#define T_RACE 2
#define T_CROWD 2
#define T_BATTLE 3
#define VERSION 1
#define EXPECT 0x7B87F23Cul
#define PH_FLIGHT 2
#define N_FLIGHT 52
#define N_FLAKES 60
#define N_CARS 28
#define N_TREES 70
#define N_CROWD 100
#define N_CRYS 24
#define N_ROBOTS 18
#define N_SPARKS 30
#define NEAR 1
#define FAR_ 240
#define NC 32
#define LS 1
#define SKY_T 0
#define FLOOR_T 1
#define WALL_T 5
#define shown() (shown_)
#define FILL(a,b,x) fill_(a,b,x)
#define LINE(x,b) line_(x,b)
#include "hw.h"
static u16 now(void) { return tick; }
