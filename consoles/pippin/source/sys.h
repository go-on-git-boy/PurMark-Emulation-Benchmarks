/* sys.h : Apple / Bandai Pippin */
#define T_FLIGHT 1
#define T_RACE 1
#define T_CROWD 1
#define T_BATTLE 1
#define VERSION 1
#ifndef EXPECT
#define EXPECT 0xF8948E3Eul
#endif
#define PH_FLIGHT 2
#define N_FLIGHT 96
#define N_FLAKES 140
#define N_CARS 40
#define N_TREES 120
#define N_CROWD 180
#define N_CRYS 60
#define N_ROBOTS 48
#define N_SPARKS 120
#define NEAR 1
#define FAR_ 240
#define NC 160
#define LS 1
#define HORIZ 116
#define ZB(x) ((x)*5>>3)
#define shown() (shown_)
#define FILL(a,b,x) fill_(a,b,-(x))
#define LINE(x,b) line_(-(x),(b)?1:0)
#include "hw.h"
static u16 now(void) { return tick; }
