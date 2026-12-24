/* plat.h : VTech Socrates. 16 colours a point, two pictures in turn. Each scene is a program of its own in its own 16 KB of the cartridge */
#ifndef PLAT
#define PLAT
typedef unsigned char u8; typedef signed char s8; typedef unsigned int u16; typedef int s16; typedef unsigned long u32; typedef long s32; typedef u8 pos;
#define CONST const
#include "sprites.h"
#define MACHINE "SOCRATES"
#define PW 160
#define PH 100
#define HUDH 12
#define TOP 50		/* lines above the picture */
#define HZ 60
#define NS 20
#define HILLSTEP(i) (u8)((u8)(i)*(u8)13)
#define RL 60
#define COLS 5
#define ROWS 4
#define NMEN 24
#define NEAR 78
#define X(v) ((s16)((v)*5)>>3)
#define Y(v) ((s16)((v)*5)>>3)
#define T_FLIGHT 18
#define T_RACE 24
#define T_CROWD 24
#define T_BATTLE 23
#define FLIP
extern volatile u16 tick; extern u16 ch,ck,fps[4]; extern u8 low[4],stage,base; extern volatile u8 shown;	/* these stay when the next program comes */
extern u8 gc,gx0,gx1,gy,gy1,gstrip;
u16 now(void); void show(void); void look(u8 k); void blank(void); void next(void); void outp(u8 port,u8 v);
void span(void); void row(void); void strip_(void); void line_(void); void spr(u8 id,s16 x,s16 y); void letter(u8 x,u8 y,u8 c,char t); void clear_to(u8 lines); u16 pixels(void); void hudtext(const char*);
void song(u8); void hush(void); void drum(u8); void voice(u8 n,u8 note,u8 loud);
#define VOICES 3
#define NONE 254	/* the colour that is there already */
#define line(c) (gc=(c),line_())
#define strip(c) { if ((c)!=NONE) { gc=(c); strip_(); } }
#define SPR(i,x,y) spr(i,x,y)
#define SPRC(i,x,y,c) spr(i,x,y)
#define SKY(k) clear_to((k)==1?PH-RL:(k)==2?Y(144):PH)
#define PAGE_()
/* the colours: 0 to 7 are fixed in the console, 8 to 15 ours, 15 changes from line to line */
#define Q(a,b) ((a)*16+(b))
enum { K_,P_,T_,B_,g_,R_,O_,Y_,k_,W_,G_,a_,l_,n_,s_,X_ };
enum { C_BLACK=0,C_GRID=Q(W_,W_),C_SHIP=Q(R_,R_),C_RIDGE=Q(W_,W_),C_BAR=Q(Y_,Y_),C_HILL=Q(g_,g_),C_HILL2=Q(B_,P_),C_GRASS1=Q(g_,g_),C_GRASS2=Q(g_,G_),C_EDGE1=Q(R_,R_),C_EDGE2=Q(W_,W_),C_ROAD=Q(a_,a_),C_MARK=Q(W_,W_),C_TOP=Q(G_,G_),C_BLOCK=Q(n_,n_),C_CEIL=NONE,C_FLOOR=NONE,C_WALL1=Q(R_,R_),C_WALL2=Q(B_,B_),C_WALL3=Q(g_,g_),C_WALL4=Q(R_,K_),C_WALL5=Q(B_,K_),C_WALL6=Q(g_,K_),C_T0=Q(W_,W_),C_T1=Q(Y_,Y_),C_T2=Q(s_,s_),C_T3=Q(G_,G_),C_T4=Q(O_,O_) };
u16 mulu(u8 a,u8 b); s16 mul8(s8 a,s8 b); u16 scale(u16 w,u16 b); void squares(void);
#define MULU(a,b) mulu(a,b)
#define MUL(a,b) mul8(a,b)
#define SCALE(a,b) scale(a,b)
#endif
#ifndef EXPECT
#define EXPECT 0xCDD47F6DUL
#endif
