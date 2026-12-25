/* sys.h : Tandy VIS, a 286 at 12 MHz with 640 KB */
#ifndef T_FLIGHT
#define T_FLIGHT 2
#endif
#ifndef T_RACE
#define T_RACE 2
#endif
#ifndef T_CROWD
#define T_CROWD 3
#endif
#ifndef T_BATTLE
#define T_BATTLE 4
#endif
#define VERSION 1
#ifndef EXPECT
#define EXPECT 0x640D2E0Aul
#endif
#define PH_FLIGHT 2
#define N_FLIGHT 36
#define N_FLAKES 60
#define N_CARS 16
#define N_TREES 60
#define N_CROWD 90
#define N_CRYS 24
#define N_ROBOTS 30
#define N_SPARKS 50
#define NEAR 1
#define FAR_ 240
#define NC 80
#define LS 1
#define HORIZ 96
#define ZB(x) ((x)*5>>4)
#define FILL(a,b,x) fill_(a,b,-(x))
#define LINE(x,b) line_(-(x),b)
#include "hw.h"
#define now() (tick)
