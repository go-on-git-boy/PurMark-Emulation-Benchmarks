/* sys.h : Casio PV-1000 */
#define T_FLIGHT 15
#define T_RACE 15
#define T_CROWD 15
#define T_BATTLE 24
#define HZ 60
#define SECS "42.5"
#define VERSION 1
#ifndef EXPECT
#define EXPECT 0xB5E3BB7Bul
#endif
#define LOCAL static
#define SMALLPAGE
#define OWNTEXT
#define OWN_CELLS
#define PH_FLIGHT 1
#define N_FLIGHT 13
#define N_FLAKES 5
#define N_CARS 8
#define N_TREES 14
#define N_CROWD 12
#define N_CRYS 5
#define N_ROBOTS 10
#define N_SPARKS 7
#define NEAR 1
#define FAR_ 240
#define NC 28
#define LS 4
#define HORIZ 92
#define ZB(x) ((x)>>3)
#define obj obj
#define shown() (shown_)
#define FILL(a,b,x) fill_(a,b,-(s16)(x))
#define LINE(x,b) line_(x,b)
#include "hw.h"
static u16 now(void) { u16 a; do a=tick; while (a!=tick); return a; }
