/* hw.h : the console's own part. The program paints 320 by 240 points in its memory and sends them to the picture memory twice as large. The processor's own countdown gives the time, sound goes out by itself from a list of orders */
typedef signed int s32;
#define R32(a) (*(volatile u32*)(a))
/* the parts behind the PCI bus want the lowest byte first */
static void put(u32 a,u32 v) { __asm__ volatile("stwbrx %0,0,%1\n eieio"::"r"(v),"r"(a)); }
static u32 get(u32 a) { u32 v; __asm__ volatile("lwbrx %0,0,%1\n eieio":"=r"(v):"r"(a)); return v; }
#define datafile ((const u8*)0xFFC00000)
#define COLOR(r,g,b) (u16)((r)<<10|(g)<<5|(b))
#define RATE 22050
#define PUT_SOUND(o,s) { o[0]=s; o[1]=s; o+=2; }
#define VRAM 0xF0000000
#define TAOS 0xF0800000
#define GC 0xF3000000
static u32 pic_[320*240/2]; static s16 ring[4096] __attribute__((aligned(4096)));
#define ORDERS 2048
static u32 orders[ORDERS*4] __attribute__((aligned(16)));
#define FB_ ((u16*)pic_)
static void flip_(void) { const u32* p=pic_; volatile u32* o=(volatile u32*)VRAM; u16 y=240; do { u16 n=160; do { u32 v=*p++,a=v>>16,b=v&0xFFFF; a|=a<<16; b|=b<<16; o[0]=a; o[320/2*2]=a; o[1]=b; o[321]=b; o+=2; } while (--n); o+=320; } while (--y); }
volatile u16 tick;
#include "fb.h"
static u32 period_; static u8 half_;
static void sound_start(void) { put(GC+0x8800,0x80000000); put(GC+0x880C,(u32)orders); put(GC+0x8800,0x80008000); }
/* sixty times a second, from start.S */
void on_time(void) { s32 d; u32 at; __asm__ volatile("mfdec %0":"=r"(d)); d+=period_; __asm__ volatile("mtdec %0"::"r"(d)); tick++;
	at=(get(GC+0x880C)-(u32)orders)>>4; if (at>=ORDERS-1) { sound_start(); at=0; }
	if ((at&1)!=half_) { sound_(ring+(half_?2048:0),1024); half_=at&1; } }
static u32 clock_(void) { u32 v; __asm__ volatile("mftb %0":"=r"(v)); return v; }
static void blank(void) { while (!(R32(TAOS+0x1A*4)&1<<25)); while (R32(TAOS+0x1A*4)&1<<25); }
void game(void);
void start(void) { u32 i,t;
	for (i=0;i<32;i++) { R32(0xF2800000)=i<<11; if (get(0xF2C00000)==0x0002106B) { R32(0xF2800000)=i<<11|0x10; put(0xF2C00000,GC); R32(0xF2800000)=i<<11|4; put(0xF2C00000,6); break; } }
	flip_(); R32(TAOS)=0; R32(TAOS+4)=80ul<<24; R32(TAOS+8)=1ul<<31;
	for (i=0;i<ORDERS;i++) { u32 o=(u32)(orders+i*4); put(o,i==ORDERS-1?0x70000000:4096); put(o+4,(u32)(ring+(i&1?2048:0))); put(o+8,0); put(o+12,0); }
	put(GC+0x14000,2<<8); put(GC+0x14010,2<<12); sound_start();
	blank(); t=clock_(); for (i=0;i<8;i++) blank(); period_=(clock_()-t)>>3;
	__asm__ volatile("mtdec %0\n mfmsr %1\n ori %1,%1,0x8000\n mtmsr %1\n isync"::"r"(period_),"r"(0));
	game(); }
