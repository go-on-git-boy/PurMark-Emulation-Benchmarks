/* plat.h : what the game asks of a console */
#ifndef PART
#define PART -1
#endif
typedef unsigned char u8; typedef signed char s8; typedef unsigned short u16; typedef short s16; typedef unsigned long u32;
#include "assets.h"
/* room for as many as the fullest scene has */
#define BIGGER(a,b) ((a)>(b)?(a):(b))
#define MAX BIGGER(BIGGER(N_FLIGHT+N_FLAKES,N_CARS+N_TREES),BIGGER(N_CROWD,N_ROBOTS+N_SPARKS))
#include "sys.h"
