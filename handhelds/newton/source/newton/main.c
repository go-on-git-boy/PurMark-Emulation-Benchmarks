/* main.c : "Newton Benchmark" for the Apple Newton MessagePad 2000/2100 (StrongARM at 162 MHz, screen of 320 x 480 points in 16 grays) as the emulator Einstein has it:
   the program is the whole ROM and runs without any other system. The picture is drawn by the processor alone. No library is linked. */
#include <string.h>
typedef unsigned long long u64;
#define VERSION "VERSION 1"
#define NAME "NEWTON BENCHMARK"
#define NAME1 "NEWTON"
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
#define SEEH F(.85)
#define ROUGH (9*ONE)
#define REALCLOCK
#define VOICES 14
#define CATCHUP 15
#define NARROW
#define MONO
#define RGB565
static void feed(void);
#define BREATH(us) feed()
#include "../common/sim.h"
#include "../common/draw.h"
#include "../common/music.h"
#include "../common/font.h"
#define W 320
#define H 480
#define FOCAL 300
#define MAXPOLY 6000
#define RGB16(r,g,b) ((u16)((r)>>3<<11|(g)>>2<<5|(b)>>3))
#include "../common/soft.h"

#define REG(a) (*(volatile u32*)(a))
#define HZ_ 3686400u
#define NOW() REG(0x0f181800)
static u32 began,high,lastnow; static u32 ticks(void) { u32 n=NOW()-began; if (n<lastnow) high++; lastnow=n; return (u32)((((u64)high<<32)|n)*60/HZ_); }
/* what Einstein does itself for the drivers of the Newton: a number to coprocessor 10, the values in r0 to r3 and the fifth on the stack */
static u32 host(u32 what,u32 a,u32 b,u32 c,u32 d) { u32 more[2]={d,d}; register u32 r0 __asm__("r0")=0,r1 __asm__("r1")=a,r2 __asm__("r2")=b,r3 __asm__("r3")=c; __asm__ volatile("mov ip,%[w]\n\tsub sp,sp,#8\n\tldr lr,[%[m]]\n\tstr lr,[sp,#4]\n\tmcr p10,0,ip,c0,c0\n\tadd sp,sp,#8":"+r"(r0):"r"(r1),"r"(r2),"r"(r3),[w]"r"(what),[m]"r"(more):"ip","lr","memory"); return r0; }

/* ---- sound: one buffer plays, the next one waits; the emulator asks for more with an interrupt, which is only looked at here ---- */
#define FS 21600
#include "../common/mix.h"
#define SOUNDINT 0x00000800u
#define ROUND 1872 /* points in a buffer, two bytes each */
static s16 buffer[2][ROUND] __attribute__((aligned(4))); static int which,alive; static u32 given;
/* an emulator without a sound output asks again at once: then the clock says how much is wanted, one second ahead at most */
static void feed(void) { if (!alive||!(REG(0x0f183000)&SOUNDINT)||given*(ROUND/24u)/(21600u/24u)>ticks()/60u+1) return; given++; REG(0x0f183800)=SOUNDINT; for (int i=0;i<ROUND;i+=208) mixed(buffer[which]+i,0,208,1); host(0x207,(u32)which,ROUND*2,0,0); which^=1; }
static void sound_ready(void) { mix_ready(); host(0x21f,0,SOUNDINT,0,0); host(0x205,(u32)buffer[0],ROUND*2,(u32)buffer[1],ROUND*2); host(0x209,1,0,0,0); host(0x217,0,0,0,0); REG(0x0f183800)=SOUNDINT; alive=1; host(0x20d,0,0,0,0); }
#define STEPDONE stepsound()

#define LW 7
#define LH 12
#define SMALL 2
#define BIG 3
#define LINE 32
#include "../common/dots.h"

/* ---- the screen: 16 grays, 0 is white, mixed in a pattern of 4 x 4 points ---- */
static u16 shades[W*H] __attribute__((aligned(4))); static u32 grays[H][W/8]; static u8 gray[2][65536],*tone=gray[0]; static u8 level[4][4][64];
static void lcd_ready(void) { static const u8 order[16]={0,8,2,10,12,4,14,6,3,11,1,9,15,7,13,5}; for (int i=0;i<65536;i++) { gray[1][i]=(u8)((5*(i>>11)*2+9*(i>>5&63)+2*(i&31)*2)*63/(16*63)); gray[0][i]=(u8)(63-gray[1][i]); } /* pages are black on white paper, scenes as they are */ for (int y=0;y<4;y++) for (int x=0;x<4;x++) for (int g=0;g<64;g++) { int v=(g*15*16+order[y*4+x]*63+31)/(63*16); level[y][x][g]=(u8)(15-(v>15?15:v)); } host(0x405,0,0,0,0); }
static u16 whole_[4]={0,0,H,W}; static struct { u32 base; u16 row,pad; u16 r[4]; } map;
HOT static void pageend(void) { const u16* s=shades; const u8* gray=tone; for (int y=0;y<H;y++) { if (!(y&31)) feed(); u32* d=grays[y]; const u8 *a=level[y&3][0],*b=level[y&3][1],*c=level[y&3][2],*e=level[y&3][3]; for (int x=0;x<W/8;x++,s+=8) *d++=(u32)a[gray[s[0]]]<<28|(u32)b[gray[s[1]]]<<24|(u32)c[gray[s[2]]]<<20|(u32)e[gray[s[3]]]<<16|(u32)a[gray[s[4]]]<<12|(u32)b[gray[s[5]]]<<8|(u32)c[gray[s[6]]]<<4|e[gray[s[7]]]; }
	map.base=(u32)grays; map.row=W/2; map.r[2]=H; map.r[3]=W; host(0x407,(u32)&map,(u32)whole_,(u32)whole_,0); }
#include "../common/run.h"
#include "../common/flow.h"
static void hook_scene(int sc) { (void)sc; }
static u32 took[4]; static void hook_time(int x,int y) { char q[16]; for (int i=0;i<4;i++) { num(q,(int)took[i],3); text(x+i*42,y,1,q,YELLOW); } }
static void label(int x,const char* s) { int w=6; for (const char* c=s; *c; c++) w+=14; for (int y=434;y<456;y++) for (int i=x-4;i<x+w-2;i++) shades[y*W+i]=0xffff; text(x,438,2,s,0xff000000u); } /* black on white, or it is lost on the dark ground */
static void shown(int sc) { u32 a=NOW(); draw3d(); label(12,names[sc]); { char q[8]={(char)('1'+sc),' ','O','F',' ','4',0}; label(224,q); } tone=gray[1]; pageend(); tone=gray[0]; a=(NOW()-a)/3686; feed(); if (a>took[sc]) took[sc]=a; mostpoly=0; }
int main(void) { picture=shades; began=NOW(); lcd_ready(); sound_ready(); for (;;) { flow(); feed(); } }
