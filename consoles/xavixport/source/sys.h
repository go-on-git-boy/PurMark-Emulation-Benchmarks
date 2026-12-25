/* sys.h : XaviXPORT, a 6502 with orders of its own, 16 KB, 256 things in front */
#ifndef T_FLIGHT
#define T_FLIGHT 1
#endif
#ifndef T_RACE
#define T_RACE 1
#endif
#ifndef T_CROWD
#define T_CROWD 1
#endif
#ifndef T_BATTLE
#define T_BATTLE 2
#endif
#define VERSION 1
#ifndef EXPECT
#define EXPECT 0xB53F850Eul
#endif
#define PH_FLIGHT 2
#define N_FLIGHT 80
#define N_FLAKES 80
#define N_CARS 40
#define N_TREES 85
#define N_CROWD 200
#define N_CRYS 48
#define N_ROBOTS 60
#define N_SPARKS 100
#define NEAR 1
#define FAR_ 240
#define NC 64
#define LS 1
#define CELL_W 16
#define CELL_H 16
#define HORIZ 108
#define ZB(x) ((x)>>2)
#define shown() (shown_)
#define FILL(a,b,x) fill_(a,b,(u8)(x))
#define LINE(x,b) (*lp++=(u8)(x),*lq++=(b)?0x11:0x01)
#include "hw.h"
static u16 now(void) { u16 a; do a=tick; while (a!=tick); return a; }
