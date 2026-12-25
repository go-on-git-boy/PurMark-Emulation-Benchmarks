/* hw.h : the Tandy VIS's own part. The picture is 320 by 200 points of 256 colours in three pages of the picture memory, one is seen, one waits, one is painted.
   Behind: every line is copied from the scene's lines in memory, from any place on. In front: things are small programs that write their own points. */
#define V 192
#define SCENE_AT 0x2000 /* where in memory the scene lies, in steps of 16 */
#define LINES (SCENE_AT+48)
extern void outb(u16 p,u8 v);
#pragma aux outb = "out dx,al" parm [dx] [al] modify exact []
extern void outw_(u16 p,u16 v);
#pragma aux outw_ = "out dx,ax" parm [dx] [ax] modify exact []
extern u8 inb(u16 p);
#pragma aux inb = "in al,dx" parm [dx] value [al] modify exact [al]
extern u16 mul8(u8 a,u8 b);
#pragma aux mul8 = "mul dl" parm [al] [dl] value [ax] modify exact [ax]
#define mul8 mul8
extern s16 muls(s8 a,s8 b);
#pragma aux muls = "imul dl" parm [al] [dl] value [ax] modify exact [ax]
#define muls muls
extern u16 mulh(u16 a,u8 b);
#pragma aux mulh = "xor dh,dh" "mul dx" "mov al,ah" "mov ah,dl" parm [ax] [dl] value [ax] modify exact [ax dx]
#define mulh mulh
/* start.asm */
extern volatile u16 tick; extern void __cdecl rows_(u16 seg,u16 from,u16 to,u16 n),__cdecl draw_(u16 seg,u16 to),__cdecl keyed_(u16 seg,u16 from,u16 to,u16 w,u16 h,u16 skip),__cdecl walls_(u16 n),__cdecl bar_(u16 to,u16 n,u16 c),__cdecl insb_(u16 seg,u16 at);
u16 wseg[80],wtex[80],wtexseg=SCENE_AT+TEXTURES;
u16 shown_; u8 every,song,bang,first_; static u8 sc,page_,ln;
#define shown() (shown_)
/* ---- the disc */
static void order(u8 c) { outb(0x310,c); }
static u8 answer(void) { while (inb(0x311)&4); return inb(0x310); }
static u8 bcd(u8 v) { return (u8)(v/10<<4|v%10); }
static void disc(u16 at,u16 n,u16 seg) { at+=150; order(0xC1); order(bcd((u8)(at/4500))); order(bcd((u8)(at/75%60))); order(bcd((u8)(at%75))); order(0); order((u8)(n>>8)); order((u8)n); answer(); while (n--) { while (inb(0x311)&2); insb_(seg,0); seg+=128; } }
/* ---- colours, pages */
static void colours(u16 seg) { u16 i; const u8 __far* p=(const u8 __far*)((u32)seg<<16); outb(0x3C8,0); for (i=0;i<768;i++) outb(0x3C9,seg?p[i]:0); }
static void seq(u8 r,u8 v) { outw_(0x3C4,(u16)v<<8|r); }
static void crt(u8 r,u8 v) { outw_(0x3D4,(u16)v<<8|r); }
static void paint(u8 p) { page_=p; seq(0x18,p<<2); seq(0x19,0); }
static void see(void) { crt(0x0C,page_<<6); shown_=tick; paint(page_==2?0:page_+1); }
/* ---- behind */
static u16 wide_(u16 x) { return (u16)((x&255)*5)>>2; }
static void fill_(u8 a,u8 b,u16 x) { ln=b; rows_(LINES+(u16)a*40,wide_(x),(u16)a*320,b-a); }
static void line_(u16 x,u8 b) { u16 s=ln; if (b) s+=LH; rows_(LINES+s*40,wide_(x),(u16)ln*320,1); ln++; }
/* ---- in front: the first thing is the foremost, so they are kept and painted from the last to the first */
#define QN 160
static const s16* qt[QN]; static s16 qx[QN],qy[QN]; static u8 qn;
static void obj_begin(void) { qn=0; }
#define obj obj
static void obj(u8 id,s16 x,s16 y,u8 f) { const s16* t=thing_+((u16)id<<3); if (qn==QN) return; x=((s16)(x*5)>>2)+t[6]; y+=t[7]; if (x<=-t[4]||x>=320||y<=-t[5]||y>=V) return; if (f) t+=2; qt[qn]=t; qx[qn]=x; qy[qn]=y; qn++; }
static void things(void) { u8 i=qn; while (i) { const s16* t; s16 x,y,w,h,d; i--; t=qt[i]; x=qx[i]; y=qy[i]; d=((u16)t-(u16)thing_)&15?2:0; w=t[4-d]; h=t[5-d]; if (x>=0&&y>=0&&x+w<=320&&y+h<=V) draw_(SCENE_AT+t[0],(u16)y*320+x);
		else { u16 a=0; s16 q=w; if (y<0) { a=(u16)-y*w; h+=y; y=0; } if (y+h>V) h=V-y; if (x<0) { a-=x; q+=x; x=0; } if (x+q>320) q=320-x; keyed_(SCENE_AT+t[1],a,(u16)y*320+x,q,h,w-q); } } }
/* ---- walls */
#define TEXU
static u8 tu[NC],lv[NC];
#define FINE lv[i]=wallh[d>4095?1023:d>>2];
#define draw_walls draw_walls
static u8 hh[NC],ss[NC];
#define HHSS
#define WALLS static void draw_walls(void) { u8 i; for (i=0;i<NC;i++) { u8 s=ss[i]>>4,d=zb[i]>>6; if (d>2) d=2; if (s&1) d++; wseg[i]=SCENE_AT+wallseg[lv[i]]; wtex[i]=((u16)((s>>1)*4+d)<<12)+((u16)(tu[i]>>2)<<6); } walls_(NC); }
/* ---- letters */
#define OWNTEXT
static void text(u16 x,u16 y,const char* t) { x=PAGEX+x*12; for (;*t;t++,x+=12) if (*t!=32) keyed_(SCENE_AT+LETTERS_,(u16)(*t-32)*192,y*320+x,12,16,0); }
#define OWNPAGES static void sheet_(u8 n) { colours(0); disc(DATA_AT+piece_[n*2],piece_[n*2+1],SCENE_AT); rows_1(); } \
	static FAR void title(void) { sheet_(4); see(); wait_for(2); colours(SCENE_AT); wait_for(PART<0?HZ*4-10:4); } \
	static FAR void result(void) { u8 i; sheet_(5); for (i=0;i<4;i++) { u16 y=48+i*16; number(15,y,fps[i],1); number(23,y,low[i],0); number(i*5+2,136,HZ/TICKS_[i],0); } hex(7,158,ck1,ck2); text(0,176,ck1==(u16)(EXPECT>>16)&&ck2==(u16)EXPECT?"AS IT SHOULD BE":"NOT AS IN THIS ONE!"); see(); wait_for(2); colours(SCENE_AT); for (;;) wait_for(HZ); }
static void rows_1(void) { u8 y; for (y=0;y<200;y++) rows_(LINES+(u16)y*20,0,(u16)y*320,1); }
/* ---- the line at the bottom, on every page */
static u8 bar_n; static const char* const T_[4]={"FLIGHT","RACE","CROWD","BATTLE"};
static void dot(u16 at,u8 c) { *(u8 __far*)(0xA0000000ul|at)=c; }
static void status(u8 n) { u8 p; for (p=0;p<3;p++) { const char* t=T_[n]; u16 x=8; u8 i,j; paint(p); for (i=0;i<200;i++) bar_((u16)i*320,320,0); for (;*t;t++,x+=6) for (j=0;j<7;j++) { u8 b=small_[(u8)(*t-65)*7+j]; for (i=0;i<5;i++) if (b&(16>>i)) dot((u16)(V+j)*320+x+i,1); } bar_((u16)(V+1)*320+152,160,1); bar_((u16)(V+6)*320+152,160,1); } bar_n=0; paint(1); }
static void bar(void) { if (bar_n<80) bar_n+=2; }
static void present(void) { u8 i; things(); for (i=2;i<6;i++) bar_((u16)(V+i)*320+152,(u16)bar_n*2,3); while ((u16)(tick-shown_)<every); see(); }
#define scene_load scene_load
static void scene_load(u8 n) { sc=n; every=1; colours(0); disc(DATA_AT+piece_[n*2],piece_[n*2+1],SCENE_AT); obj_begin(); }
static void scene_on(void) { colours(SCENE_AT); }
/* ---- sound: the FM chip, two leads, a bass and its drums */
static void opl(u8 r,u8 v) { u8 i; outb(0x388,r); for (i=0;i<6;++i) inb(0x388); outb(0x389,v); for (i=0;i<20;++i) inb(0x388); }
static const u16 FN[12]={345,365,387,410,435,460,488,517,547,580,614,651}; static const u8 OP[4]={0,1,2,8}; static u8 was_[3],loud_[3],hit_;
static void tone(u8 c,u8 n,u8 v) { u16 f; u8 o,m; if (!v||!n) { if (was_[c]) { opl(0xB0+c,0); was_[c]=0; } return; } m=(15-v)+(c==2?0:c?10:5); if (loud_[c]!=m) opl(0x43+OP[c],loud_[c]=m); if (was_[c]==n) return; was_[c]=n; n+=8; f=FN[n%12]; o=n/12+1; opl(0xB0+c,0); opl(0xA0+c,(u8)f); opl(0xB0+c,0x20|o<<2|f>>8); }
static void noise(u8 v) { if (v>hit_) { opl(0xBD,0x20); opl(0xBD,v>7?0x38:0x28); opl(0x54,v>7?2:8); } hit_=v; }
/* the sampled voice rests at its lowest value and would push the music off centre: it gets a few values from the middle through DMA channel 7 */
static u16 middle[8];
static void centre(void) { u16 at=0x8000|(u16)middle>>1; outb(0xD4,7); outb(0xD8,0); outb(0xD6,0x4B); outb(0xCC,(u8)at); outb(0xCC,at>>8); outb(0x8A,1); outb(0xCE,7); outb(0xCE,0); outb(0xD4,3); outb(0x22C,255); outb(0x22E,255); outb(0x220,0x98); }
static void sound(void) { u16 i; centre(); for (i=1;i<0xF6;++i) opl((u8)i,0); outb(0x220,0); outb(0xD4,7); opl(1,0x20); opl(5,0); for (i=0;i<3;++i) { u8 o=OP[i]; opl(0x20+o,i==2?0x21:0x22); opl(0x40+o,0x1A); opl(0x60+o,0xF3); opl(0x80+o,0x76); opl(0x23+o,0x21); opl(0x43+o,63); opl(0x63+o,0xF2); opl(0x83+o,0x57); opl(0xC0+(u8)i,0x36); } for (i=6;i<9;i++) opl(0xC0+(u8)i,0x30); opl(0x30,0); opl(0x50,0x0A); opl(0x70,0xF8); opl(0x90,0x66); opl(0x33,0); opl(0x53,0x04); opl(0x73,0xF8); opl(0x93,0x66); opl(0xA6,0x57); opl(0xB6,9); opl(0x34,1); opl(0x54,8); opl(0x74,0xF8); opl(0x94,0x88); opl(0xA7,0x40); opl(0xB7,6); opl(0xBD,0x20); }
#define OWN_CELLS
#include "cells.h"
void tick_c(void) { music(); }
/* ---- the television picture: 262 lines, 60 pictures a second, 200 lines of 320 points */
static void video(void) { static const u8 C[25]={95,79,80,130,84,128,4,0x11,0,0x40,0,0,0,0,0,0,220,0x8C,199,40,0,205,8,0xA3,255}; u8 i;
	outb(0x3C2,0x63); seq(0,1); seq(1,9); seq(2,15); seq(3,0); seq(4,0x0E); seq(0x1F,0x10); seq(0x25,0x40); seq(0,3); outb(0x3D4,0x11); outb(0x3D5,0); for (i=0;i<25;i++) crt(i,C[i]);
	{ static const u8 G[9]={0,0,0,0,0,0x40,5,15,255}; for (i=0;i<9;i++) outw_(0x3CE,(u16)G[i]<<8|i); } inb(0x3DA); for (i=0;i<16;i++) { outb(0x3C0,i); outb(0x3C0,i); } outb(0x3C0,0x10); outb(0x3C0,0x41); outb(0x3C0,0x11); outb(0x3C0,0); outb(0x3C0,0x12); outb(0x3C0,15); outb(0x3C0,0x13); outb(0x3C0,0); outb(0x3C0,0x14); outb(0x3C0,0); outb(0x3C0,0x20); outb(0x3C6,255); }
void game(void);
void main_c(void) { u8 p; video(); colours(0); for (p=0;p<3;p++) { u8 y; paint(p); for (y=0;y<200;y++) bar_((u16)y*320,320,0); } paint(0); sound(); game(); }
