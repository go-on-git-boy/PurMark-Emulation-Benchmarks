/* hw.h : the console's own part. The picture is painted in the processor's own memory and then sent to the picture memory by the console's copying unit; three pictures there.
   The console's system program is only called through its list of routines at the beginning of memory */
typedef signed int s32;
#define BIOS(n,type) ((type)(0x80000000+(n)))
#define DmaPic BIOS(0x190,void (*)(long,void*,long,long,void*))
#define SetVector BIOS(0xA0,void* (*)(int,void*))
#define Scratch BIOS(0x168,void* (*)(int*))
#define SyncRegion BIOS(0x48,void (*)(void*,void*))
#define AudioReset BIOS(0x130,long (*)(void))
#define AudioMode BIOS(0x118,void (*)(long))
#define AudioRate BIOS(0x128,long (*)(long))
#define AudioMute BIOS(0x138,long (*)(int))
#define AudioBuffer BIOS(0x140,void (*)(void*))
#define VidSetup BIOS(0xB8,void (*)(void*,long,int,int,int))
#define VidBase BIOS(0xD0,int (*)(int,long,void*))
#define datafile ((const u8*)0x80200000) /* where the pictures lie */
/* light, red and blue in 6, 5 and 5 bits */
#define Y_(r,g,b) (16+((66*(r)+129*(g)+25*(b))>>5))
#define COLOR(r,g,b) (u16)(Y_(r,g,b)>>2<<10|(128+((r)*112-(g)*94-(b)*18)/32)>>3<<5|(128+((b)*112-(r)*38-(g)*74)/32)>>3)
#define BLACK COLOR(0,0,0)
#define RATE 32000
#define PUT_SOUND(o,s) { o[0]=s; o[1]=s; o+=2; }
static u32 mem_[320*240/2]; static u8 back_=1; static s16 ring[4096] __attribute__((aligned(8192))); static u32* loc_;
#define FB_ ((u16*)mem_)
#define PICT_ (40<<16|3<<14|1<<11|2<<4)	/* 320 points wide, 16 bits each, laid out for pictures */
static u32 at_(u8 n) { return 0x40100000+(u32)n*0x28000; }
static void flip_(void) { const u32* p=mem_; void* to=(void*)at_(back_); u16 y; for (y=0;y<240;y+=2) { u8 k; for (k=0;k<5;k++) { u32* l=loc_; const u32* q=p+(u16)k*32; u8 r=2,i; do { for (i=0;i<32;i+=4) { u32 a=q[0],b=q[1],c=q[2],d=q[3]; l[0]=a; l[1]=b; l[2]=c; l[3]=d; q+=4; l+=4; } q+=160-32; } while (--r);
	DmaPic(PICT_,to,64l<<16|(u16)k*64,2l<<16|y,loc_); } p+=320; }
	VidBase(0,PICT_,to); if (++back_==3) back_=0; }
volatile u16 tick;
#define HAVE_TICK
#include "fb.h"
#define MODE_ (1|4<<5) /* two times 16 bits, 8 KB in a ring */
static u8 half_;
static void on_picture(void) { tick++; }
/* told in turn that the first half and that the second one is used up */
static void on_sound(void) { s16* o=ring+(half_?2048:0); __asm__ volatile("st_io %0,intclr"::"r"(1<<27)); half_^=1; AudioMode(MODE_|(half_?1<<8:1<<9)); sound_(o,1024); SyncRegion(o,o+2048); }
void game(void);
void start(void) { u16 i; int n; loc_=(u32*)Scratch(&n); for (i=0;i<4096;i++) ring[i]=0; SyncRegion(ring,ring+4096);
	flip_(); VidSetup((void*)at_(1),PICT_,320,240,2); SetVector(31,on_picture);
	AudioReset(); AudioRate(1<<8); AudioBuffer(ring); SetVector(27,on_sound); AudioMode(MODE_|1<<9); AudioMute(0);
	game(); }
/* there is no order for dividing: one bit after the other */
unsigned __udivmod(unsigned a,unsigned b,unsigned* rest) { unsigned q=0,k=1; if (!b) return 0; while (b<a&&!(b&0x80000000u)) { b<<=1; k<<=1; } do { if (a>=b) { a-=b; q|=k; } b>>=1; k>>=1; } while (k); *rest=a; return q; }
unsigned __udivsi3(unsigned a,unsigned b) { unsigned r=0; return __udivmod(a,b,&r); }
unsigned __umodsi3(unsigned a,unsigned b) { unsigned r=a; __udivmod(a,b,&r); return r; }
int __divsi3(int a,int b) { unsigned q=__udivsi3(a<0?-a:a,b<0?-b:b); return (a^b)<0?-(int)q:(int)q; }
int __modsi3(int a,int b) { unsigned r=__umodsi3(a<0?-a:a,b<0?-b:b); return a<0?-(int)r:(int)r; }
u32 stack_[4096] __attribute__((aligned(16)));
