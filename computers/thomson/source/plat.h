/* plat.h : Thomson MO5. The picture is put together in memory and copied to the screen, 32 of its 40 letters wide */
#ifndef PLAT
#define PLAT
typedef unsigned char u8; typedef signed char s8; typedef unsigned int u16; typedef int s16; typedef unsigned int u32; typedef int s32; typedef u8 pos;
#define CONST const
#define PW 256
#define PH 160
#define HUDH 12
#define STRIDE 32
#include "sprites.h"
#define MACHINE "THOMSON MO5"
#define HZ 50
#define NS 32
#define RL 96
#define COLS 11
#define ROWS 8
#define NMEN 48
#define NEAR 78
#define X(v) (v)
#define Y(v) (v)
#ifndef T_FLIGHT
#define T_FLIGHT 19
#define T_RACE 19
#define T_CROWD 17
#define T_BATTLE 24
#endif
extern u8 gc,gx0,gx1,gy,gy1,gstrip; extern u8 buf[];
void span(void); void row(void); void strip_(void); void line_(void); void spr(u8 id,s16 x,s16 y); void letter(u8 x,u8 y,u8 c,char t); void clear_to(u8 lines); u16 pixels(void); void hudtext(const char* t);
#define line(c) line_()
#define strip(c) (gc=(c),strip_())
#define SPR(i,x,y) spr(i,x,y)
#define SPRC(i,x,y,c) spr(i,x,y)
u16 mulu(u8 a,u8 b); s16 mul8(s8 a,s8 b); u16 scale(u16 w,u8 b);
#define MULU(a,b) mulu(a,b)
#define MUL(a,b) mul8(a,b)
#define SCALE(a,b) scale(a,b)
u16 now(void); void show(void); void look(u8 k); void blank(void); void draw_init(void);
#define SKY(k) clear_to((k)==1?PH-RL:(k)==2?96:(k)==3?0:PH)
#define PAGE() clear_to(PH+HUDH)
#define BRICKS 30
#define IDLE
enum { C_BLACK,C_WHITE,P25,P50,P75,PH1,PH2,P12 };
enum { C_GRID=1,C_SHIP=1,C_RIDGE=1,C_BAR=1,C_HILL=2,C_HILL2=2,C_GRASS1=3,C_GRASS2=4,C_EDGE1=1,C_EDGE2=0,C_ROAD=0,C_MARK=1,C_TOP=1,C_BLOCK=3,C_CEIL=0,C_FLOOR=7,C_WALL1=3,C_WALL2=4,C_WALL3=5,C_WALL4=2,C_WALL5=3,C_WALL6=6,C_AIR=0,C_T0=1,C_T1=1,C_T2=1,C_T3=1,C_T4=1 };
void main_(void); void song(u8); void hush(void); void music(void);
#define VOICES 1
void drum(u8); void voice(u8 n,u8 note,u8 loud);
#ifndef EXPECT_H
#define EXPECT_H 0x28C2   /* the right check number of version 2, in two halves */
#define EXPECT_L 0xA2BF
#endif
#endif
