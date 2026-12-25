/* main.c : "Playdate Benchmark": brings the scenes of ../common to the Playdate's screen of 400 x 240 points in black and white. The processor draws everything
   itself in grays, then every gray becomes a pattern of points. Of the console's system only what is written down here is used, and no library but the compiler's own. */
#include <string.h>
typedef unsigned long long u64;
#define VERSION "VERSION 1"
#define NAME "PLAYDATE BENCHMARK"
#define N_SHIP 14
#define N_CAR 14
#define N_MAN 12
#define N_BALL 18
#define N_SPARK 40
#define N_FIRE 5
#define N_BEAM 3
#define FAR0 (20*ONE)
#define FAR1 (18*ONE)
#define FAR2 (18*ONE)
#define HOUSESTEP 3
#define TREES 450
#define BALLN 5
#define SEEW F(.96)
#define SEEH F(.60)
#define ROUGH (9*ONE)
#define REALCLOCK
#define CATCHUP 15
#define MONO
static void breathe(int us,int line);
#define BREATH(us) breathe(us,__LINE__)
#include "../common/sim.h"
#include "../common/draw.h"
#include "../common/music.h"
#include "../common/font.h"
#define W 400
#define H 240
#define FOCAL 220
#define MAXPOLY 3000
#define RGB16(r,g,b) ((u16)((r)>>3<<11|(g)>>3<<6|(b)>>3<<1))
#include "../common/soft.h"
#define FS 44100
#include "../common/mix.h"

/* ---- the console's system: tables of functions, by their place ---- */
typedef void* const* Table; static Table sys,gfx,dsp,snd;
#define CALL(table,n,type) ((type)(table)[n])
static u32 NOW(void) { unsigned ms=0,s=CALL(sys,6,unsigned (*)(unsigned*))(&ms); return s*1000u+ms; } /* the clock of the day: Cranked's other clock stands still between two pictures */
/* Cranked stops a program that works for 15 ms without calling the system, and its processor (Unicorn) may then carry out a few commands twice, which breaks the program.
   So the long loops look at the clock every 3 ms or so. How much work that is, the game finds out by itself: `often` is the work between two looks, in guessed microseconds. */
static int since,often=100; static u32 lastlook;
#ifdef TIME
static u32 gapw[500],calls_;
#endif
static void breathe(int us,int line) { (void)line; since+=us; if (since<often) return; since=0; u32 t=NOW(),g=t-lastlook; lastlook=t; if (g>=4) often=often>60?often/2:30; else if (g<3&&often<3000) often+=often/8+1;
#ifdef TIME
	if (g<5000&&g>gapw[line%500]) gapw[line%500]=g; calls_++;
#endif
}
static u32 began; static u32 ticks(void) { return (u32)((u64)(NOW()-began)*60/1000); }
static int hear(void* c,s16* l,s16* r,int n) { (void)c; mixed(l,r,n,1); return 1; }

/* ---- the screen: 52 bytes a line, the top bit is the left point, 1 is white ---- */
static u16 shades[W*H] __attribute__((aligned(4))); static u8* frame;
static u8 limit[8][8]; static void limits(void) { for (int y=0;y<8;y++) for (int x=0;x<8;x++) { int a=x^y,v=0; for (int k=0;k<3;k++) v|=((a>>k&1)<<1|(y>>k&1))<<(4-k*2); limit[y][x]=(u8)(v*106/64+5); } }
HOT static void points(void) { const u16* s=shades; for (int y=0;y<H;y++) { if (!(y&7)) BREATH(700); const u8* t=limit[y&7]; u8* d=frame+y*52; for (int x=0;x<W/8;x++) { u32 o=0; for (int k=0;k<8;k++) { u32 c=*s++; u32 g=(5*(c>>11)+9*(c>>6&31)+2*(c>>1&31))>>2; o=o<<1|(g>t[k]); } *d++=(u8)o; } } }

/* ---- letters and pages: straight into the screen ---- */
#define LW 8
#define LH 12
#define SW 400
#define SH 240
#define BIG 2
#define LINE 16
#define FULL "60.0 60.0 60.0 60.0"
#define STEPDONE stepsound()
static void dot(int x,int y,int w) { if (x>=0&&x<SW&&y>=0&&y<SH) { u8 b=(u8)(128>>(x&7)); if (w) frame[y*52+x/8]|=b; else frame[y*52+x/8]&=(u8)~b; } }
static void text(int x,int y,int size,const char* s,u32 c) { BREATH(200*size); int w=(c&255)>64||(c>>8&255)>64; for (;*s;s++,x+=LW*size) for (int j=0;j<LH*size;j++) for (int i=0;i<LW*size;i++) if (font[*s-32][j/size]>>(i/size)&1) dot(x+i,y+j,w); }
static int textlen(const char* s); static void on(int x,int y,int size,const char* s) { for (int j=-3;j<LH*size+2;j++) for (int i=-4;i<textlen(s)*LW*size+3;i++) dot(x+i,y+j,0); text(x,y,size,s,0xffffffffu); }
static void rest(u32 t) { (void)t; }
static void pagebegin(void) { memset(frame,0,52*SH); }
static void pageend(void) { }
static void hook_scene(int sc) { (void)sc; often=50; }
static void shown(int sc); static void hook_time(int x,int y);
#include "../common/run.h"
#include "../common/flow.h"
static u32 took[4],mostp[4];
#ifndef TIME
static void hook_time(int x,int y) { (void)x; (void)y; }
#else
static void hook_time(int x,int y) { (void)x; char q[16]; for (int i=0;i<6;i++) { int m=0; for (int k=0;k<500;k++) if (gapw[k]>gapw[m]) m=k; num(q,m,3); text(8+i*64,y,1,q,YELLOW); num(q,(int)gapw[m],3); text(8+i*64+28,y,1,q,GREEN); gapw[m]=0; } }
#endif
static void shown(int sc) { u32 a=NOW(); draw3d(); points(); on(10,208,2,names[sc]); { char q[8]={(char)('1'+sc),' ','O','F',' ','4',0}; on(342,220,1,q); } a=NOW()-a; if (a>took[sc]) took[sc]=a; if ((u32)mostpoly>mostp[sc]) mostp[sc]=(u32)mostpoly; mostpoly=0; }
static int update(void* c) { (void)c; frame=CALL(gfx,41,u8* (*)(void))(); since=0; lastlook=NOW(); int n=flow(); if (n) CALL(gfx,45,void (*)(int,int))(0,SH-1); return n; }

/* the system calls this once with 0 at the start */
int entry(const Table* pd,int event,u32 arg) { (void)arg; if (event) return 0; sys=pd[0]; gfx=pd[2]; dsp=pd[4]; snd=pd[5]; began=NOW(); picture=shades; limits(); mix_ready(); CALL(dsp,2,void (*)(float))(0.0f); CALL(sys,17,void (*)(int))(1); CALL(snd,14,void* (*)(void*,void*,int))((void*)hear,0,1); CALL(sys,8,void (*)(void*,void*))((void*)update,0); return 0; }
