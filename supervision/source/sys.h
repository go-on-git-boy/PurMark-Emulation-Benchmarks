/* sys.h : Watara Supervision, 61.04 pictures a second; the emulator makes it 60, and so does the counting here */
#define T_FLIGHT 3
#define T_RACE 3
#define T_CROWD 3
#define T_BATTLE 5
#define VERSION 1
#define EXPECT 0xE2CC889Cul
#define PH_FLIGHT 1
#define N_FLIGHT 10
#define N_FLAKES 12
#define N_CARS 6
#define N_TREES 12
#define N_CROWD 14
#define N_CRYS 5
#define N_ROBOTS 14
#define N_SPARKS 10
#define MAX 28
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
