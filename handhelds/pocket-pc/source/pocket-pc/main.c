/* main.c : "Pocket PC Benchmark" for the first Pocket PCs (Samsung S3C2410 at 203 MHz, screen of 240 x 320 points, 65536 colours) as Microsoft's Device Emulator
   and CERF have them: the program lies in the place of the system and runs without any other. The picture is drawn by the processor alone.
   No library but the compiler's own. */
#include <string.h>
typedef unsigned long long u64;
#define VERSION "VERSION 1"
#define NAME "POCKET PC BENCHMARK"
#define NAME1 "POCKET PC"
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
#define NOW_SEEN __asm__ volatile("":::"memory") /* the DMA and the screen read what was written before */
/* ---- time: timer 4 counts down 50700000 / 250 / 16 = 12675 times a second, 16 bits ---- */
#define HZ_ 12675u
static u32 counted,lastcount; static u32 NOW(void) { u32 n=REG(0x51000040)&0xffff; counted+=(lastcount-n)&0xffff; lastcount=n; return counted; }
static void clock_ready(void) { REG(0x51000000)=249u<<8; REG(0x51000004)=3u<<16; REG(0x5100003c)=0xffff; REG(0x51000008)=2u<<20; REG(0x51000008)=5u<<20; lastcount=0xffff; }
static u32 ticks(void) { return (u32)((u64)NOW()*60/HZ_); }

/* ---- sound: the DMA plays one buffer after the other, 50700000 / 256 / 9 = 22005 points a second; its request is only looked at, no interrupt is let through ---- */
#define FS 22005
#include "../common/mix.h"
#define ROUND 2048
#define DONE 0x00080000u
static s16 buffer[2][ROUND*2] __attribute__((aligned(16))); static int which;
static void fill(int b) { static s16 l[256],r[256]; s16* d=buffer[b]; for (int i=0;i<ROUND;i+=256) { mixed(l,r,256,1); for (int k=0;k<256;k++) { *d++=l[k]; *d++=r[k]; } } }
static void feed(void) { (void)NOW(); if (!(REG(0x4a000000)&DONE)) return; REG(0x4a000000)=DONE; which^=1; fill(which^1); NOW_SEEN; REG(0x4b000080)=(u32)buffer[which^1]; }
static void sound_ready(void) { mix_ready(); REG(0x55000008)=8u<<5|8; REG(0x55000004)=0x89; REG(0x5500000c)=0xa000; REG(0x4b000080)=(u32)buffer[0]; REG(0x4b000084)=0; REG(0x4b000088)=0x55000010; REG(0x4b00008c)=3; REG(0x4b000090)=0xa0900000u|ROUND*2; REG(0x4a000000)=DONE; NOW_SEEN; REG(0x4b0000a0)=2; REG(0x55000000)=0x23; REG(0x4b000080)=(u32)buffer[1]; }
#define STEPDONE stepsound()

#define LW 7
#define LH 12
#define BIG 2
#define LINE 16
#include "../common/dots.h"
/* ---- the screen: two pictures of 16 bits a point, one is shown while the other is drawn ---- */
static u16 pages[2][W*H] __attribute__((aligned(16))); static int turn;
static void show(const u16* p) { u32 a=(u32)p>>1; NOW_SEEN; REG(0x4d000014)=a; REG(0x4d000018)=(a+W*H)&0x1fffff; }
static void lcd_ready(void) { REG(0x4d000004)=1u<<24|(H-1)<<14|1u<<6|1; REG(0x4d000008)=6u<<19|(W-1)<<8|2; REG(0x4d00000c)=3; REG(0x4d000010)=1u<<11|1u<<9|1u<<8|1; REG(0x4d00001c)=W; show(pages[1]); REG(0x4d000000)=7u<<8|3u<<5|12u<<1; REG(0x4d000000)=7u<<8|3u<<5|12u<<1|1; }
static void pageend(void) { show(pages[turn]); turn^=1; picture=pages[turn]; }
#include "../common/run.h"
#include "../common/flow.h"
static void hook_scene(int sc) { (void)sc; }
static u32 took[4],mostp[4]; static void hook_time(int x,int y) { char q[16]; for (int i=0;i<4;i++) { num(q,(int)took[i],3); text(x+i*42,y,1,q,YELLOW); } }
static void shown(int sc) { u32 a=NOW(); draw3d(); shadowed(8,290,2,names[sc],WHITE); { char q[8]={(char)('1'+sc),' ','O','F',' ','4',0}; shadowed(192,300,1,q,YELLOW); } pageend(); a=(NOW()-a)*1000/HZ_; feed(); if (a>took[sc]) took[sc]=a; if ((u32)mostpoly>mostp[sc]) mostp[sc]=(u32)mostpoly; mostpoly=0; }
int main(void) { clock_ready(); picture=pages[0]; lcd_ready(); sound_ready(); for (;;) { flow(); feed(); } }
