/* sys.h : Neo Geo CD, 59.6 pictures a second in the emulator */
#define HZ 60
#define SECS "42.3"
#define T_FLIGHT 1
#define T_RACE 1
#define T_CROWD 1
#define T_BATTLE 2
#define VERSION 1
#define EXPECT 0x2759AA87ul
#define PH_FLIGHT 2
#define N_FLIGHT 24
#define N_FLAKES 40
#define N_CARS 14
#define N_TREES 40
#define N_CROWD 44
#define N_CRYS 12
#define N_ROBOTS 14
#define N_SPARKS 30
#define MAX 72
#define NEAR 1
#define FAR_ 240
#define NC 64
#define LS 2
#define shown() (shown_)
#define FILL(a,b,x) fill_(a,x)
#define LINE(x,b) line_((s16)(x),b)
#define HORIZ 104
#define ZB(x) ((x)>>2)
#include "hw.h"
static u16 now(void) { return tick; }
