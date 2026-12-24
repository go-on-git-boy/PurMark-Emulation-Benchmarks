/* main.c : "BREW Benchmark" for phones with Qualcomm's BREW: a picture of 176 x 220 points, drawn by the processor alone. Of the system only what is written
   down here is used (functions by their place in the tables), and no library but the compiler's own. */
#include <string.h>
typedef unsigned long long u64;
#define VERSION "VERSION 1"
#define NAME "BREW BENCHMARK"
#define NAME1 "BREW"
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
#define SEEW F(.62)
#define SEEH F(.80)
#define ROUGH (9*ONE)
#define REALCLOCK
#define NARROW
#define RGB565
#include "../common/sim.h"
#include "../common/draw.h"
#include "../common/music.h"
#include "../common/font.h"
#define W 176
#define H 220
#define FOCAL 150
#define MAXPOLY 3000
#define RGB16(r,g,b) ((u16)((r)>>3<<11|(g)>>2<<5|(b)>>3))
#include "../common/soft.h"

/* ---- the system: an object starts with the place of its table of functions; slot n of it is called with the object first ---- */
typedef struct Thing { void* const* table; } Thing;
#define DO(o,n,type) ((type)(o)->table[n])
static Thing *shell,*display,*bitmap,*player; static void* const* helpers; typedef struct { void* table; void* map; u16* points; void* colours; u32 clear; u16 w,h; s16 pitch; } Dib; static Dib* dib;
static u32 clock_(void) { return ((u32 (*)(void))helpers[44])(); }
static u32 began; static u32 ticks(void) { return (u32)((u64)(clock_()-began)*60/1000); }

/* ---- sound: a finished tune for each scene, as this kind of phone plays it ---- */
#include "songs.h"
static int silent; static void s_play(int v,int w,int tone,int loud,int side) { (void)v; (void)w; (void)tone; (void)side; if (!loud&&!silent&&player) { DO(player,5,void (*)(Thing*))(player); silent=1; } }

#define LW 7
#define LH 12
#define BIG 2
#define LINE 16
#include "../common/dots.h"
static u16 shades[W*H] __attribute__((aligned(4)));
static void pageend(void) { int w=dib->w,h=dib->h,left=(w-W)/2,top=(h-H)/2; if (left<0) left=0; if (top<0) top=0; for (int y=0;y<H&&y+top<h;y++) memcpy((u8*)dib->points+(y+top)*dib->pitch+left*2,shades+y*W,(u32)(W<w?W:w)*2); DO(display,7,void (*)(Thing*,int))(display,0); }
#include "../common/run.h"
#include "../common/flow.h"
static void hook_scene(int sc) { if (player) { DO(player,3,void (*)(Thing*,int,const void*))(player,2,songs[sc]); DO(player,4,void (*)(Thing*))(player); silent=0; } }
static u32 took[4],mostp[4]; static void hook_time(int x,int y) { char q[16]; for (int i=0;i<4;i++) { num(q,(int)took[i],3); text(x+i*42,y,1,q,YELLOW); } }
static void shown(int sc) { u32 a=clock_(); draw3d(); shadowed(6,196,2,names[sc],WHITE); { char q[8]={(char)('1'+sc),' ','O','F',' ','4',0}; shadowed(128,204,1,q,YELLOW); } pageend(); a=clock_()-a; if (a>took[sc]) took[sc]=a; if ((u32)mostpoly>mostp[sc]) mostp[sc]=(u32)mostpoly; mostpoly=0; }
static void again(void* c) { flow(); DO(shell,11,int (*)(Thing*,int,void*,void*))(shell,phase==10?1000:1,(void*)again,c); }

/* ---- what the system asks of a program: a module that makes the one thing it can, and that thing, which gets what happens ---- */
static u32 yes(Thing* t) { (void)t; return 1; } static void none(Thing* t) { (void)t; }
static int happens(Thing* t,u32 what,u32 word,u32 more) { (void)word; if (what==0) { display=*(Thing**)(more+8); void* p=0; if (DO(display,16,int (*)(Thing*,void**))(display,&p)||!p) return 0; bitmap=(Thing*)p; p=0; if (DO(bitmap,2,int (*)(Thing*,u32,void**))(bitmap,0x01001045,&p)||!p) return 0; dib=(Dib*)p; memset(dib->points,0,(u32)dib->pitch*dib->h);
		p=0; DO(shell,2,int (*)(Thing*,u32,void**))(shell,0x01002000,&p); player=(Thing*)p; picture=shades; began=clock_(); again(t); return 1; } if (what==1) { s_play(0,0,0,0,0); return 1; } return 0; }
static void* const table_[3]={(void*)yes,(void*)yes,(void*)happens}; static Thing program={table_};
static int make(Thing* m,Thing* s,u32 id,void** out) { (void)m; (void)id; shell=s; *out=&program; return 0; }
static void* const mtable[4]={(void*)yes,(void*)yes,(void*)make,(void*)none}; static Thing module={mtable};
int load(Thing* s,void* h,void** out,void* const* help) { (void)h; shell=s; helpers=help; *out=&module; return 0; }
