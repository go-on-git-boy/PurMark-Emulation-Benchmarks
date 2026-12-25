/* main.c : "WIPI Benchmark" for Korean phones of LG Telecom with WIPI: a picture of 240 x 320 points, drawn by the processor alone. Of the system only what is written
   down here is used (functions by their numbers), and no library but the compiler's own. */
#include <string.h>
typedef unsigned long long u64;
#define VERSION "VERSION 1"
#define NAME "WIPI BENCHMARK"
#define NAME1 "WIPI"
#define N_SHIP 40
#define N_CAR 30
#define N_MAN 30
#define N_BALL 80
#define N_SPARK 200
#define N_FIRE 10
#define N_BEAM 5
#define FAR0 (24*ONE)
#define FAR1 (22*ONE)
#define FAR2 (20*ONE)
#define HOUSESTEP 2
#define TREES 900
#define BALLN 6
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
#define W 240
#define H 320
#define FOCAL 205
#define MAXPOLY 6000
#define RGB16(r,g,b) ((u16)((r)>>3<<11|(g)>>2<<5|(b)>>3))
#include "../common/soft.h"

/* ---- the system: it gives each function by its table and number; table 0x1fb holds those of WIPI C ---- */
static u32 (*of)(u32 table,u32 number); static void *f_time,*f_timer,*f_flush,*f_play,*f_stop;
#define FN(n) ((void*)of(0x1fb,n))
static u32 clock_(void) { return (u32)((u64 (*)(void))f_time)(); }
static u32 began; static u32 ticks(void) { return (u32)((u64)(clock_()-began)*60/1000); }
static u32 screen; static u8* points; static int wide,high,pitch_; static u32 clip[4];

/* ---- sound: a finished tune for each scene, as this kind of phone plays it ---- */
#include "songs.h"
static int silent,part_; static void s_play(int v,int w,int tone,int loud,int side) { (void)v; (void)w; (void)tone; (void)side; if (!loud&&!silent&&clip[part_]) { ((u32 (*)(u32))f_stop)(clip[part_]); silent=1; } }

#define LW 7
#define LH 12
#define BIG 2
#define LINE 16
#include "../common/dots.h"
static u16 shades[W*H] __attribute__((aligned(4)));
static void pageend(void) { int w=wide,h=high,left=(w-W)/2,top=(h-H)/2; if (left<0) left=0; if (top<0) top=0; for (int y=0;y<H&&y+top<h;y++) memcpy(points+(y+top)*pitch_+left*2,shades+y*W,(u32)(W<w?W:w)*2); ((void (*)(u32,u32,u32,u32,u32,u32))f_flush)(0,screen,0,0,(u32)w,(u32)h); }
#include "../common/run.h"
#include "../common/flow.h"
static void hook_scene(int sc) { part_=sc; if (clip[sc]) { ((u32 (*)(u32,u32))f_play)(clip[sc],0); silent=0; } }
static u32 took[4],mostp[4]; static void hook_time(int x,int y) { char q[16]; for (int i=0;i<4;i++) { num(q,(int)took[i],3); text(x+i*42,y,1,q,YELLOW); } }
static void shown(int sc) { u32 a=clock_(); draw3d(); shadowed(8,290,2,names[sc],WHITE); { char q[8]={(char)('1'+sc),' ','O','F',' ','4',0}; shadowed(192,300,1,q,YELLOW); } pageend(); a=clock_()-a; if (a>took[sc]) took[sc]=a; if ((u32)mostpoly>mostp[sc]) mostp[sc]=(u32)mostpoly; mostpoly=0; }
static u32 timer[8];
static void again(u32* t,u32 word) { (void)word; flow(); ((int (*)(u32*,u32,u32,u32))f_timer)(t,phase==10?1000:1,0,0); }

/* ---- what the system asks of a program: it starts it, then tells it what happens ---- */
static void begin_clet(void) { screen=((u32 (*)(u32))FN(0xca))(0); points=(u8*)((u32 (*)(u32))FN(0x32))(screen); wide=((int (*)(u32))FN(0x33))(screen); high=((int (*)(u32))FN(0x34))(screen); pitch_=((int (*)(u32))FN(0x35))(screen);
	for (int y=0;y<high;y++) memset(points+y*pitch_,0,(u32)wide*2); for (int i=0;i<4;i++) { clip[i]=((u32 (*)(const char*,u32,u32))FN(0x4b0))("audio/mmf",(u32)songlen[i],0); if (clip[i]) ((int (*)(u32,const void*,u32))FN(0x4b3))(clip[i],songs[i],(u32)songlen[i]); }
	picture=shades; began=clock_(); ((void (*)(u32*,void*))FN(0x7a))(timer,(void*)again); again(timer,0); }
static void nothing(void) { } static void happens(int what,int a,int b) { (void)what; (void)a; (void)b; }
static void end_clet(void) { s_play(0,0,0,0,0); }
static void* const clet[6]={(void*)begin_clet,(void*)nothing,(void*)nothing,(void*)end_clet,(void*)nothing,(void*)happens};
static void init(void) { f_time=FN(0x7d); f_timer=FN(0x7b); f_flush=FN(0xde); f_play=FN(0x4ba); f_stop=FN(0x4bd); ((void (*)(void* const*,u32))FN(3))(clet,0); }
static const struct { u32 none; void (*init)(void); const char* name; } first={0,init,"init"};
__attribute__((target("thumb"),section(".text.entry"),used)) void start(u32* out,u32* resolver) { of=(u32 (*)(u32,u32))resolver[1]; out[0x214/4]=(u32)&first; }
