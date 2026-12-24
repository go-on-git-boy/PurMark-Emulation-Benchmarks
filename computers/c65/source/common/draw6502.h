/* draw6502.h : a bit a point, for the 6502 (m6502.s) */
typedef unsigned char u8; typedef signed char s8; typedef unsigned int u16; typedef int s16; typedef unsigned long u32; typedef long s32; typedef u8 pos;
#define CONST const
#include "sprites.h"
extern u8 gc,gx0,gx1,gy,gy1,gstrip; extern volatile u16 tick;
#pragma zpsym("gc")
#pragma zpsym("gx0")
#pragma zpsym("gx1")
#pragma zpsym("gy")
#pragma zpsym("gy1")
#pragma zpsym("gstrip")
#pragma zpsym("tick")
u16 now(void); void show(void); void look(u8 k); void blank(void); void draw_init(void); extern u8 buf[],rowl[],rowh[];
void span(void); void row(void); void strip_(void); void line_(void); void __fastcall__ spr(u8 id,s16 x,s16 y); void letter(u8 x,u8 y,u8 c,char t); void __fastcall__ clear_to(u8 lines); u16 pixels(void);
#define line(c) line_()
#define strip(c) (gc=(c),strip_())
#define SPR(i,x,y) spr(i,x,y)
#define SPRC(i,x,y,c) spr(i,x,y)
u16 __fastcall__ mulu(u8 a,u8 b); s16 __fastcall__ mul8(s8 a,s8 b); u16 __fastcall__ scale(u16 w,u8 b);
#define MULU(a,b) mulu(a,b)
#define MUL(a,b) mul8(a,b)
#define SCALE(a,b) scale(a,b)
#define IDLE
void hudtext(const char*); void song(u8); void hush(void); void music(void); void voice(u8 n,u8 note,u8 loud); void drum(u8);
enum { C_BLACK,C_WHITE,P25,P50,P75,PH1,PH2,P12 };
