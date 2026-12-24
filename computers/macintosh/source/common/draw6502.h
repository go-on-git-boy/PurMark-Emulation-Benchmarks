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
#ifdef MEN
void __fastcall__ man(u8 f,s16 x,s16 y); void men_init(void); extern u8 men[];
#define SPRC(i,x,y,c) man((i)-S_MAN,x,y)
#else
#define SPRC(i,x,y,c) spr(i,x,y)
#endif
extern u8 ma,mb; extern u16 mw;
#pragma zpsym("ma")
#pragma zpsym("mb")
#pragma zpsym("mw")
u16 mulz(void); s16 mulsz(void); u16 scalez(void);
#define MULU(a,b) (ma=(a),mb=(b),mulz())
#define MUL(a,b) (ma=(a),mb=(b),mulsz())
#define SCALE(a,b) (mw=(a),mb=(b),scalez())
#define IDLE
void hudtext(const char*); void song(u8); void hush(void); void music(void); void voice(u8 n,u8 note,u8 loud); void drum(u8);
enum { C_BLACK,C_WHITE,P25,P50,P75,PH1,PH2,P12 };
