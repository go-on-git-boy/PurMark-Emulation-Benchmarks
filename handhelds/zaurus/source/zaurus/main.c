/* main.c : "Zaurus Benchmark" for the Sharp Zaurus SL-5600 (Intel PXA250, screen of 240 x 320 points): the program runs without any other system, in place of the
   start memory. The picture is drawn by the processor alone. No library but the compiler's own. */
#include <string.h>
typedef unsigned long long u64;
#define VERSION "VERSION 1"
#define NAME "ZAURUS BENCHMARK"
#define NAME1 "ZAURUS"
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
#define VOICES 14
#define CATCHUP 15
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

#define REG(a) (*(volatile u32*)(a))
#define HZ_ 3846400u /* the clock counts so many times a second in MAME (3686400 in the real one) */
#define NOW_SEEN __asm__ volatile("":::"memory") /* the DMA reads what was written before */
#define NOW() REG(0x40a00010)
static u32 began,high,lastnow; static u32 ticks(void) { u32 n=NOW()-began; if (n<lastnow) high++; lastnow=n; return (u32)((((u64)high<<32)|n)*60/HZ_); }

/* ---- sound: a ring of small orders that the DMA walks round for ever, each with four times the same point. MAME carries every order four times too slowly and is silent in between.
   With orders this short, 36035 a second, that only makes the sound a quarter as loud, so it is made stronger here ---- */
#define FS 18017
#include "../common/mix.h"
#define RING 8192
#define CARRY REG(0x4000000c)
static u32 point[RING][4] __attribute__((aligned(16))); u32 task[RING][4] __attribute__((aligned(16))); static u32 put_,lastat,total;
static void place(void) { u32 at=(REG(0x40000230)-(u32)task)/16&(RING-1); total+=(at-lastat)&(RING-1); lastat=at; }
static void feed(void) { place(); if ((s32)(put_-total)<0) put_=(total+64)&~1u; s32 want=4500-(s32)(put_-total); static s16 l[256],r[256]; while (want>0) { mixed(l,r,256,1); for (int i=0;i<256;i++) { s32 a=l[i]*3/2,b=r[i]*3/2; a=a>32767?32767:a<-32768?-32768:a; b=b>32767?32767:b<-32768?-32768:b; u32 v=(u32)(u16)a<<16|(u16)b; for (int k=0;k<2;k++) { u32* p=point[put_++&(RING-1)]; p[0]=p[1]=p[2]=p[3]=v; } } want-=512; } }
static void sound_ready(void) { mix_ready(); for (int i=0;i<RING;i++) { u32* t=task[i]; t[0]=(u32)task[(i+1)&(RING-1)]; t[1]=(u32)point[i]; t[2]=0x40400080; t[3]=0x90000000u|1u<<16|3u<<14|16; } NOW_SEEN; REG(0x40400060)=1; REG(0x40400000)=0x0101; REG(0x4000010c)=0x83; CARRY=0; REG(0x40000230)=(u32)task; CARRY=0x80000000u; }
#define STEPDONE stepsound()

#define LW 7
#define LH 12
#define BIG 2
#define LINE 16
#include "../common/dots.h"
#define PAPER 0xff241812u /* as in run.h */
/* ---- the screen: 256 colours chosen from 252 = 6 x 7 x 6, mixed in a fine pattern ---- */
static u16 shades[W*H] __attribute__((aligned(4))); static u8 shown_[2][W*H] __attribute__((aligned(16))),pick[2][65536]; static u16 shade256[256] __attribute__((aligned(16))); static u32 frame[2][4] __attribute__((aligned(16))),palette[4] __attribute__((aligned(16))); static int turn;
static void lcd_ready(void) { for (int i=0;i<252;i++) shade256[i]=(u16)((i/42)*31/5<<11|(i/6%7)*63/6<<5|(i%6)*31/5); for (int p=0;p<2;p++) for (int c=0;c<65536;c++) { int r=c>>11,g=c>>5&63,b=c&31,o=p?23:8; pick[p][c]=(u8)(((r*5*32+o*31)/(31*32))*42+((g*6*32+o*63)/(63*32))*6+(b*5*32+o*31)/(31*32)); } shade256[252]=ink(PAPER); pick[0][ink(PAPER)]=pick[1][ink(PAPER)]=252;
	REG(0x44000004)=W-1; REG(0x44000008)=H-1; REG(0x4400000c)=3u<<24|4; palette[0]=(u32)frame[0]; palette[1]=(u32)shade256; palette[3]=1u<<26|512; NOW_SEEN; REG(0x44000200)=(u32)palette; REG(0x44000020)=(u32)palette|1; REG(0x44000000)=0x81; }
HOT static void pageend(void) { u8* d=shown_[turn]; const u16* s=shades; for (int y=0;y<H;y++) { const u8 *a=pick[y&1],*b=pick[(y&1)^1]; for (int x=0;x<W;x+=4,s+=4,d+=4) *(u32*)d=a[s[0]]|(u32)b[s[1]]<<8|(u32)a[s[2]]<<16|(u32)b[s[3]]<<24; }
	u32* f=frame[turn]; f[0]=(u32)f; f[1]=(u32)shown_[turn]; f[2]=0; f[3]=W*H; NOW_SEEN; REG(0x44000020)=(u32)f|1; turn^=1; }
#include "../common/run.h"
#include "../common/flow.h"
static void hook_scene(int sc) { (void)sc; }
static u32 took[4],mostp[4]; static void hook_time(int x,int y) { char q[16]; for (int i=0;i<4;i++) { num(q,(int)took[i],3); text(x+i*42,y,1,q,YELLOW); } }
static void shown(int sc) { u32 a=NOW(); draw3d(); shadowed(8,290,2,names[sc],WHITE); { char q[8]={(char)('1'+sc),' ','O','F',' ','4',0}; shadowed(192,300,1,q,YELLOW); } pageend(); a=(NOW()-a)/3846; feed(); if (a>took[sc]) took[sc]=a; if ((u32)mostpoly>mostp[sc]) mostp[sc]=(u32)mostpoly; mostpoly=0; }
int main(void) { picture=shades; began=NOW(); lcd_ready(); sound_ready(); for (;;) { flow(); feed(); } }
