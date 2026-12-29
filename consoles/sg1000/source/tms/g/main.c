/* PurMark Emulation Benchmarks, SG-1000. hot.s loads, this file runs the show */
typedef unsigned char u8; typedef signed char s8; typedef unsigned int u16; typedef int s16;
#define ZP
#define __attribute__(x)
extern u16 ck,ch; void logic(void); void logic_start(u8 k); void sparks(void);
#ifndef STEP
#define STEP 6
#endif
#define PICS (600/STEP)
#include "tables.h"
#ifndef EXPECT
#define EXPECT 0
#endif
__sfr __at (0xBE) VD; __sfr __at (0xBF) VC; __sfr __at (0x7F) PSG;
extern volatile u16 tick; extern u8* strm; extern u8 bank, nload; extern u16 va;
void vset(void); void loads(void); void names(void);
static void at(u16 a) { va=a|0x4000; vset(); }
static void reg(u8 r,u8 v) { u8 c; for (;;) { c=(u8)tick; VC=v; VC=0x80|r; if (c==(u8)tick) return; (void)VC; } }
static u16 frames(void) { u16 a,b; do { a=tick; b=tick; } while (a!=b); return a; }
static void peek(u8 b) { *(volatile u8*)0xFFFF=b+1; }
/* ---- sound, by the picture counter ---- */
static u16 heard=0xFFFF; static u16 nnext=0; static u16 ni=0;
static void tone(u8 ch,u16 p) { PSG=0x80|ch|(p&15); PSG=(u8)(p>>4); }
static void sound(void) {
	u16 f=frames(),w; u8 v;
	if (f==heard) return; heard=f;
	if (f>=3000) { PSG=0x9F; PSG=0xBF; PSG=0xDF; PSG=0xFF; return; }
	w=MW[f>>1];
	{ u16 i; u16 p; while (f>=nnext+5) { nnext+=5; ni+=3; } i=ni; p=NW[i]; if (p) tone(0,p); PSG=0x90|(p?(u8)(w>>12):15); p=NW[i+1]; if (p) tone(0x20,p); PSG=0xB0|(p?(u8)(w>>8)&15:15); p=NW[i+2];
	  if (f>=1500&&f<2130) { u16 x=FW[f-1500]; if (x&1023) tone(0x40,x&1023); PSG=0xD0|(u8)(x>>12); } else { if (p) tone(0x40,p); PSG=0xD0|(p?(u8)(w>>4)&15:15); } }
	PSG=0xE5; PSG=0xF0|((u8)w&15);
}
static void wait(u16 t) { while (frames()<t) sound(); sound(); }
/* ---- the stream of signs and names ---- */
static u8 byte_(void) { if ((u16)strm>=0xBF80) { ++bank; strm=(u8*)0x8000; } peek(bank); return *strm++; }
static u16 word_(void) { u8 a=byte_(); return (u16)a|(u16)byte_()<<8; }
static void many(u16 n) { while (n) { u8 k=n>32?32:(u8)n; nload=k; loads(); n-=k; sound(); } }
static void blank(void) { reg(1,0xA0); }
static void light(void) { reg(1,0xE0); }
static void nosprites(void) { at(0x1B00); VD=0xD0; }
/* a still page: the whole picture as signs 0 to 255 in each third */
static void page(u8 b) { u16 i; u8 k; const u8* p;
	blank(); nosprites(); peek(b);
	for (k=0;k<2;++k) { at(k?0x2000:0x0000); p=(const u8*)(k?0x8000+6144:0x8000); for (i=0;i<6144;++i) VD=p[i]; sound(); }
	at(0x1800); for (i=0;i<768;++i) VD=(u8)i;
}
static void glyph(u8 y,u8 col,u8 ch,u8 c) { u8 i; const u8* g=FNT[ch];
	for (i=0;i<8;++i,++y) { u16 a=((u16)(y>>3)<<8)+((u16)col<<3)+(y&7); at(a); VD=g[i]; __asm__("nop"); __asm__("nop"); at(0x2000+a); VD=c; } }
/* numbers into the FNT of font.h: 0 to 9, 10 to 15 A to F, 16 dot, 17 space */
static void number(u8 row,u8 right,u16 v,u8 point,u8 c) { u8 n=0; do { glyph(row,right--,(u8)(v%10),c); v/=10; if (point&&n==0) glyph(row,right--,16,c); ++n; } while (v||(point&&n<2)); }
static void text(u8 row,u8 col,const u8* s,u8 n,u8 c) { u8 i; for (i=0;i<n;++i) glyph(row,col+i,s[i],c); }
/* the last byte of the two still pages tells whether the banks really change */
static u8 banks(void) { volatile u8* p=(volatile u8*)0xBFFF; u8 a; peek(61); a=*p; peek(62); return a==0xA5&&*p==0x5A; }
static void help(void) { u16 i; blank(); nosprites();
	at(0x0000); for (i=0;i<6144;++i) VD=0; at(0x2000); for (i=0;i<6144;++i) VD=0x11; at(0x1800); for (i=0;i<768;++i) VD=(u8)i;
	text(56,3,H1,25,0xB1); text(80,2,H2,27,0xF1); text(96,3,H3,26,0xF1); text(120,3,H4,25,0xE1);
	light(); for (;;); }
static u16 gfps[4]; static u8 glow[4];
static void scene(u8 k) {
	u16 S=240+(u16)k*630, t, start, last; u16 s; u8 pic, worst=255, c, m=0, sec=0; u16 left=0;
	blank(); nosprites();
	bank=START[k][0]; strm=(u8*)((u16)START[k][1]|((u16)START[k][2]<<8));
	many(word_()); names(); many(byte_());
	logic_start(k);
	wait(S+30); light();
	pic=1; left=word_();
	start=last=frames();
	for (s=0;s<600;++s) {
		wait(S+30+s);
		if (s&&!m) { names(); many(byte_()); if (++pic<PICS) left=word_(); else left=0; }
		
#ifndef NOLOAD
		if (left) { { u8 r=STEP-m; if (!m) r+=r-1; c=(u8)((left+r-1)/r); } many(c); left-=c; }
#endif

		
#ifndef NOLOGIC
		logic(); sparks();
#endif
#ifndef NOSOUND
		sound();
#endif

		if (++m==STEP) m=0;
		if (++sec==60) { sec=0; t=frames(); { u8 f=(u8)((3600+((t-last)>>1))/(t-last)); if (f<worst) worst=f; } last=t; }
	}
	wait(S+30+600); t=frames()-start;
	gfps[k]=(u16)((360000UL+(t>>1))/t); glow[k]=worst;
}
void main(void) {
	u8 k;
	PSG=0x9F; PSG=0xBF; PSG=0xDF; PSG=0xFF;
	at(0x3800); VD=0x60; VD=0xF0; VD=0xF0; VD=0x60; VD=0; VD=0; VD=0; VD=0;
	ck=ch=0;
	if (!banks()) help();
	page(61); (void)VC; tick=0; light();
	wait(240);
	#ifdef ONE
	scene(ONE); wait(900);
#else
	for (k=0;k<4;++k) { scene(k); wait(240+(u16)(k+1)*630); }
#endif
	page(62);
	for (k=0;k<4;++k) { u8 r=46+k*12; number(r,19,gfps[k],1,0xF1); number(r,27,glow[k],0,0xF1); }
	{ u16 v=ch; u8 i; for (i=0;i<4;++i) { glyph(128,18+i,(u8)(v>>12),0xB1); v<<=4; } v=ck; for (i=0;i<4;++i) { glyph(128,22+i,(u8)(v>>12),0xB1); v<<=4; } }
	if (ch==(u16)(EXPECT>>16)&&ck==(u16)(EXPECT&0xFFFF)) text(142,8,YES,15,0x91); else text(142,6,NO,19,0x91);
	light();
	for (;;) sound();
}
