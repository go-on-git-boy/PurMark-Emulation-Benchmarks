/* sys.h : Gamate. The console's clock comes 135.3 times a second; the counting here is made 60 times a second out of that */
#define T_FLIGHT 8
#define T_RACE 8
#define T_CROWD 8
#define T_BATTLE 15
#define INL inline __attribute__((always_inline))
#define LOCAL static
#define VERSION 1
#define EXPECT 0x5F819F7Bul
#define PH_FLIGHT 1
#define N_FLIGHT 12
#define N_FLAKES 9
#define N_CARS 8
#define N_TREES 13
#define N_CROWD 19
#define N_CRYS 6
#define N_ROBOTS 14
#define N_SPARKS 10
#define NEAR 1
#define FAR_ 240
#define NC 40
#define LS 2
#define HORIZ 68
#define ZB(x) ((x)>>2)
#define OWNTEXT
#define OWN_CELLS
#define obj obj
#define shown() (shown_)
#define FILL(a,b,x) fill_(a,b,(u8)-(x))
#define LINE(x,b) line_((u8)-(x),(b)?1:0)
#include "hw.h"
static u16 now(void) { u16 a; do a=tick; while (a!=tick); return a; }
