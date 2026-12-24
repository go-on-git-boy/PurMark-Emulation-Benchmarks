/* main.c : "GP32 Benchmark": brings the scenes of ../common to the screen of the GP32, drawn by its processor alone. No library but the compiler's own. */
#include <string.h>
typedef unsigned long long u64;
#define VERSION "VERSION 1"
#define NAME "GP32 BENCHMARK"
#ifndef N_SHIP
#define N_SHIP 14
#define N_CAR 14
#define N_MAN 12
#define N_BALL 18
#define N_SPARK 40
#define N_FIRE 5
#define N_BEAM 3
#endif
#ifndef FAR0
#define FAR0 (20*ONE)
#endif
#ifndef FAR1
#define FAR1 (18*ONE)
#endif
#ifndef FAR2
#define FAR2 (18*ONE)
#endif
#ifndef HOUSESTEP
#define HOUSESTEP 3
#endif
#ifndef TREES
#define TREES 450
#endif
#define BALLN 5
#define SEEW F(.80)
#define SEEH F(.60)
#ifndef ROUGH
#define ROUGH (9*ONE)
#endif
#include "../common/sim.h"
#include "../common/draw.h"
#include "../common/music.h"
#include "../common/font.h"
#define ROTATED
#define OWNSPAN
#define W 240 /* the screen is built in upright: 320 lines of 240 points */
#define H 320
#define FOCAL 215
#define MAXPOLY 3000
#define RGB16(r,g,b) ((u16)((r)>>3<<11|(g)>>3<<6|(b)>>3<<1))
#include "../common/soft.h"
#define REG(a) (*(volatile u32*)(a))

/* ---- memory: the last megabyte (screens, sound) is written through at once, the rest is held back in the cache ---- */
void usetable(u32* t); static u32 table[4096] __attribute__((aligned(16384)));
void cache(void) { for (u32 i=0;i<4096;i++) table[i]=i<<20|0xc12; /* everything as it is, no cache */
	for (u32 i=0x0c0;i<0x0c8;i++) table[i]=i<<20|(i==0x0c7?0xc1a:0xc1e); usetable(table); }

/* ---- screen: three pictures, so that none is changed while it is shown ---- */
#define SCREENS ((u16*)0x0C700000)
static int turn,before; static void screen_show(int k) { u32 a=(u32)(SCREENS+k*W*H); REG(0x14A00014)=(a>>22)<<21|(a>>1&0x1fffff); REG(0x14A00018)=(a>>1&0x1fffff)+W*H; REG(0x14A0001C)=W; }
static void screen_ready(void) { memset(SCREENS,0,W*H*6); REG(0x14A00000)&=~1u; if (!(REG(0x14A00004)>>14&1023)) { /* the console's own start program leaves its values here; emulators may have none */ REG(0x14A00004)=1u<<24|319u<<14|35u<<6|1; REG(0x14A00008)=6u<<19|239u<<8|2; REG(0x14A0000C)=4; }
	u32 b=REG(0x14A00004),c=REG(0x14A00008),d=REG(0x14A0000C),n=((b>>24)+(b>>14&1023)+(b>>6&255)+(b&63)+4)*((c>>19&127)+(c>>8&2047)+(c&255)+(d&255)+4); u32 k=(66000000/2+n*30)/(n*60); if (k<1) k=1; REG(0x14A00010)=0x701; screen_show(0); REG(0x14A00000)=(k-1)<<8|0x79; }
static void flip(void) { screen_show(turn); int k=3-turn-before; before=turn; turn=k; picture=SCREENS+turn*W*H; }

/* ---- sound: the DMA walks round a ring of 32768 points; its place in the ring is also the clock ---- */
#define RING 32768
#define FS 21484 /* 33 MHz / 6 / 256 */
#define ring ((s16*)0x0C7C0000)
static u32 total,filled; static int lastat; static struct { const s8* w; u32 at,add,len; int loop,l,r,wave; } vo[VOICES]; static u32 half12[12]; static u32 cent[16];
static u32 pitch(int t) { int o=0; while (t<0) { t+=192; o--; } while (t>=192) { t-=192; o++; } u32 f=(u32)((u64)half12[t>>4]*cent[t&15]>>16); return o<0?f>>-o:f<<o; } /* 65536 = as it is */
static void s_play(int v,int w,int tone,int loud,int side) { if (!loud) { vo[v].w=0; vo[v].wave=-1; return; } u32 p=pitch(tone); vo[v].add=w<3?(u32)((u64)p*(440*LOOPLEN)/FS):(u32)((u64)p*16384/FS); vo[v].l=loud*(127-side)/40; vo[v].r=loud*side/40; if (!(w<3&&vo[v].wave==w&&vo[v].w)) { vo[v].at=0; vo[v].len=(u32)wlen[w]<<16; vo[v].loop=w<3; vo[v].wave=w; vo[v].w=wave[w]; } }
HOT static void blend(int n) { static s32 m[1024]; while (n>0) { int k=n>512?512:n; n-=k; memset(m,0,(u32)k*8); for (int v=0;v<VOICES;v++) if (vo[v].w) { const s8* w=vo[v].w; u32 at=vo[v].at,add=vo[v].add; s32 l=vo[v].l,r=vo[v].r; if (vo[v].loop) { for (int i=0;i<k;i++) { s32 s=w[at>>16&(LOOPLEN-1)]; m[i*2]+=s*l; m[i*2+1]+=s*r; at+=add; } } else for (int i=0;i<k;i++) { if (at>=vo[v].len) { vo[v].w=0; break; } s32 s=w[at>>16]; m[i*2]+=s*l; m[i*2+1]+=s*r; at+=add; } vo[v].at=at; }
		for (int i=0;i<k;i++) { u32 a=(filled++&(RING-1))*2; for (int e=0;e<2;e++) { s32 s=m[i*2+e]>>1; ring[a+(u32)e]=(s16)(s>32767?32767:s<-32768?-32768:s); } } } }
static void clock_(void) { int at=(int)((REG(0x14600050)&0x1fffffff)-0x0C7C0000)>>2; total+=(u32)(at-lastat)&(RING-1); lastat=at; }
static void feed(u32 want) { clock_(); if ((s32)(filled-total)<0) filled=total+64; s32 lead=(s32)(filled-total); if (lead<(s32)want) blend((int)want-lead); }
static u32 ticks(void) { feed(2600); return (u32)((u64)total*60/FS); }
static u32 owed; static void stepsound(void) { owed+=FS; clock_(); int n=(int)(owed/60); owed%=60; if ((s32)(filled-total)<6000) blend(n); }
static void sound_ready(void) { half12[0]=65536; for (int i=1;i<12;i++) half12[i]=(u32)((u64)half12[i-1]*69433>>16); cent[0]=65536; for (int i=1;i<16;i++) cent[i]=(u32)((u64)cent[i-1]*65773>>16); for (int i=0;i<VOICES;i++) vo[i].wave=-1; memset(ring,0,RING*4);
	REG(0x14600058)=4; REG(0x15508000)=0; REG(0x15508004)=0x89; REG(0x15508008)=5<<5|5; REG(0x1550800C)=0xA00; REG(0x15508000)=0x22; REG(0x14600040)=0x0C7C0000; REG(0x14600044)=0x15508010|3u<<29; REG(0x14600048)=0x60900000|RING*2; REG(0x14600058)=2; REG(0x15508000)=0x23; }

/* ---- letters and pages ---- */
#define LW 8
#define LH 12
#define SW 320
#define SH 240
#define BIG 2
#define LINE 16
#define PERPIC 4
#define FULL "15.0 14.5 15.0 14.5"
#define STEPDONE stepsound()
static u16 ink(u32 c) { return RGB16(c&255,c>>8&255,c>>16&255); }
static void dot(int x,int y,u16 c) { if (x>=0&&x<SW&&y>=0&&y<SH) picture[x*W+W-1-y]=c; }
static void text(int x,int y,int size,const char* s,u32 c) { u16 k=ink(c); for (;*s;s++,x+=LW*size) for (int j=0;j<LH*size;j++) for (int i=0;i<LW*size;i++) if (font[*s-32][j/size]>>(i/size)&1) dot(x+i,y+j,k); }
static void shadowed(int x,int y,int size,const char* s,u32 c) { text(x+size,y+size,size,s,0xff201010u); text(x,y,size,s,c); }
static void rest(u32 t) { while ((s32)(ticks()-t)<0) { } }
static void pagebegin(void) { u16 k=ink(0xff241812u); for (int i=0;i<W*H;i++) picture[i]=k; }
static void pageend(void) { flip(); }
static void hook_scene(int sc) { (void)sc; }
static void shown(int sc); static void hook_time(int x,int y);

#include "../common/run.h"
static u32 next,took[4],mostp[4]; static void hook_time(int x,int y) { char q[16]; for (int i=0;i<4;i++) { num(q,(int)took[i],4); text(x+i*72,y,1,q,YELLOW); num(q,(int)mostp[i],4); text(x+i*72+36,y,1,q,GREEN); } }
static void shown(int sc) { u32 a=(clock_(),total); draw3d(); shadowed(8,210,2,names[sc],WHITE); { char q[8]={(char)('1'+sc),' ','O','F',' ','4',0}; shadowed(264,220,1,q,YELLOW); }
#ifdef TIME
	{ char q[16]; num(q,(int)took[sc],4); text(8,8,1,q,YELLOW); num(q,(int)mostp[sc],5); text(48,8,1,q,GREEN); }
#endif
	clock_(); u32 ms=(total-a)*1000/FS; if (ms>took[sc]) took[sc]=ms; if ((u32)mostpoly>mostp[sc]) mostp[sc]=(u32)mostpoly; mostpoly=0;
	/* a picture for every fourth step: wait until its time has come */ static u32 due; u32 t=ticks(); if ((s32)(due-t)>4||(s32)(t-due)>1) due=t; else rest(due); due+=4; flip(); }
int main(void) { REG(0x15300000)=0; REG(0x14400008)=0xffffffffu; REG(0x14800014)=3; REG(0x14800004)=0x24001; picture=SCREENS; screen_ready(); turn=1; before=0; picture=SCREENS+W*H; sound_ready(); title(); u32 t0=ticks(); sines(); ticks(); models(); ticks(); world(); ticks(); forest(); ticks(); ready(); ticks(); waves(); rest(t0+240); whole(); for (;;) { rest(ticks()+30); } return 0; }
