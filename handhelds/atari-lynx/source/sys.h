/* sys.h : Atari Lynx, 59.9 pictures a second */
#define T_FLIGHT 2
#define T_RACE 2
#define T_CROWD 2
#define T_BATTLE 4
#define INL inline __attribute__((always_inline))
#define VERSION 2
#define EXPECT 0xD3F34840ul
#define PH_FLIGHT 1
#define N_FLIGHT 21
#define N_FLAKES 28
#define N_CARS 11
#define N_TREES 16
#define N_CROWD 48
#define N_CRYS 12
#define N_ROBOTS 31
#define N_SPARKS 22
#define NEAR 1
#define FAR_ 240
#define NC 40
#define LS 1
#define HORIZ 47
#define ZB(x) ((x)>>2)
#define SMALLPAGE
#define OWNTEXT
#define OWN_CELLS
#define obj obj
#define shown() (shown_)
#define FILL(a,b,x) fill_(a,(u8)(x))
#define LINE(x,b) line_((u8)(x),(b)?1:0)
#include "hw.h"
static u16 now(void) { u16 a; do a=tick; while (a!=tick); return a; }
