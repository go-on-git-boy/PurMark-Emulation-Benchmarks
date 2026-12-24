/* sys.h : GameKing */
#define HZ 60
#define T_FLIGHT 2
#define T_RACE 2
#define T_CROWD 2
#define T_BATTLE 3
#define INL inline __attribute__((always_inline))
#define LOCAL static
#define VERSION 1
#define EXPECT 0x96CD94CFul
#define PH_FLIGHT 1
#define N_FLIGHT 16
#define N_FLAKES 8
#define N_CARS 8
#define N_TREES 16
#define N_CROWD 18
#define N_CRYS 5
#define N_ROBOTS 16
#define N_SPARKS 10
#define NEAR 1
#define FAR_ 240
#define NC 48
#define LS 4
#define HORIZ 64
#define ZB(x) ((x)>>2)
#define OWNTEXT
#define OWN_CELLS
#define obj obj
#define shown() (shown_)
#define FILL(a,b,x) fill_(a,b,-(s16)(x))
#define LINE(x,b) line_(x,b)
#include "hw.h"
static u16 now(void) { u16 a; do a=tick; while (a!=tick); return a; }
