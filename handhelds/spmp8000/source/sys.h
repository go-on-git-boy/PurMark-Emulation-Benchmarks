/* sys.h : Sunplus SPMP8000 */
#define T_FLIGHT 2
#define T_RACE 2
#define T_CROWD 2
#define T_BATTLE 2
#define VERSION 1
#define EXPECT 0x4CBB8D4Cul
#define PH_FLIGHT 2
#define N_FLIGHT 48
#define N_FLAKES 80
#define N_CARS 24
#define N_TREES 80
#define N_CROWD 110
#define N_CRYS 32
#define N_ROBOTS 24
#define N_SPARKS 50
#define NEAR 1
#define FAR_ 240
#define NC 160
#define TWO_ROWS
#define LS 1
#define HORIZ 116
#define ZB(x) ((x)*5>>3)
#define shown() (shown_)
#define FILL(a,b,x) fill_(a,b,-(x))
#define LINE(x,b) line_(-(x),(b)?1:0)
#include "hw.h"
static u16 now(void) { return tick; }
