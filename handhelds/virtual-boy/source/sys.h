/* sys.h : Virtual Boy, 50.27 pictures a second */
#define HZ 50
#define SECS "41.8"
#define BEAT 6
#define T_FLIGHT 1
#define T_RACE 1
#define T_CROWD 1
#define T_BATTLE 1
#define VERSION 1
#define EXPECT 0xA6CB2F7Eul
#define PH_FLIGHT 2
#define N_FLIGHT 24
#define N_FLAKES 40
#define N_CARS 14
#define N_TREES 40
#define N_CROWD 60
#define N_CRYS 12
#define N_ROBOTS 14
#define N_SPARKS 30
#define MAX 72
#define NEAR 1
#define FAR_ 240
#define NC 32
#define LS 1
#define CELL_W 8
#define CELL_H 8
#define SKY_T 0
#define FLOOR_T 1
#define WALL_T 5
#define shown() (shown_)
#define FILL(a,b,x) fill_(a,b,(u8)-(x))
#define LINE(x,b) (*lp++=(u8)-(x)|((b)?512:0))
#include "hw.h"
static u16 now(void) { return tick; }
