/* sys.h : LeapFrog ClickStart: 64 things in a picture are all there is */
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
#define T_BATTLE 1
#endif
#define VERSION 1
#ifndef EXPECT
#define EXPECT 0x34269388ul
#endif
#define PH_FLIGHT 2
#define N_FLIGHT 37
#define N_FLAKES 22
#define N_CARS 14
#define N_TREES 45
#define N_CROWD 40
#define N_CRYS 20
#define N_ROBOTS 40
#define N_SPARKS 80
#define NEAR 1
#define FAR_ 240
#define NC 80
#define LS 1
#define HORIZ 116
#define ZB(x) ((x)*5>>4)
#define shown() (shown_)
#define FILL(a,b,x) fill_(a,b,-(x))
#define LINE(x,b) line_(-(x),b)
#include "hw.h"
#define now() (tick)
