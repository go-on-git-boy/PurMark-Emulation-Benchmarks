/* plat.h : Camputers Lynx 96K. The picture is put together in the lower memory and copied to the three planes of the screen, two colours for every band of lines.
   The rate of the clock differs between the emulators, and the interrupt can't be used while the screen is written. So the time a step takes was measured once (WORK) and is added to the count after every step; now() itself waits for one 250th of a second */
#ifndef PLAT
#define PLAT
#include <string.h>
#define PW 256
#define PH 160
#define HUDH 12
#include "draw1z.h"
#include "sprites.h"
#define MACHINE "LYNX 96K"
#define HZ 250
#define NS 32
#define RL 96
#define COLS 7
#define ROWS 5
#define NMEN 24
#define NEAR 78
#define X(v) (v)
#define Y(v) (v)
#ifndef T_FLIGHT
#define T_FLIGHT 64
#define T_RACE 77
#define T_CROWD 85
#define T_BATTLE 63
#endif
u16 now(void); void show(void); void look(u8 k); void blank(void);
#define SKY(k) clear_to((k)==1?PH-RL:(k)==2?96:(k)==3?0:PH)
#define PAGE() clear_to(PH+HUDH)
#define IDLE
enum { C_GRID=1,C_SHIP=1,C_RIDGE=1,C_BAR=1,C_HILL=P25,C_HILL2=P25,C_GRASS1=P50,C_GRASS2=P75,C_EDGE1=1,C_EDGE2=0,C_ROAD=0,C_MARK=1,C_TOP=1,C_BLOCK=P50,C_CEIL=0,C_FLOOR=P12,C_WALL1=P50,C_WALL2=P75,C_WALL3=PH1,C_WALL4=P25,C_WALL5=P50,C_WALL6=PH2,C_T0=1,C_T1=1,C_T2=1,C_T3=1,C_T4=1 };
void hudtext(const char*); void song(u8); void hush(void); void music(void);
#define VOICES 1
#define drum(a)
void voice(u8 n,u8 note,u8 loud);
#endif
#ifndef EXPECT
#define EXPECT 0x5CEC84FCUL
#endif
