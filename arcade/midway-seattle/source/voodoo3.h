/* what is different in a Voodoo 3: one memory for everything, its own picture part, textures are written straight into the memory */
#define VOODOO3
#define CARD 0x82000000u
#define MEMORY 0x84000000u
static inline void out32(u32 a,u32 v) { __asm__ volatile("stwbrx %0,0,%1; eieio"::"r"(v),"r"(a):"memory"); } static inline u32 in32(u32 a) { u32 v; __asm__ volatile("lwbrx %0,0,%1; eieio":"=r"(v):"r"(a):"memory"); return v; }
#define out8(a,v) (*(volatile u8*)(a)=(v))
#define STATE in32(CARD)
#define BASE(id) (0x200000u+(id)*176128u)
#include "voodoo.h"
enum { COLORAT=0x1EC/4,COLORROW=0x1F0/4,DEPTHAT=0x1F4/4,DEPTHROW=0x1F8/4,SHOWN=0x250/4 };
#define PAGE(n) ((n)*0x98000u)
static int back=1;
static void vga(u32 r,u32 i,u32 v) { out8(CARD+r-0x300,i); out8(CARD+r-0x300+1,v); }
static void card_open(void) { static const u8 line[25]={95,79,80,130,84,128,11,62,0,64,0,0,0,0,0,0,0xEA,0x8C,0xDF,0,0,0xE7,4,0xE3,0xFF}; u32 i;
	R=(volatile u32*)(CARD+0x300000); F=(float*)R;	/* this place turns the bytes of each number round by itself */
	out32(CARD+0x28,0x1140); out8(CARD+0xC2,0xE3); vga(0x3D4,17,0); for (i=0;i<25;++i) vga(0x3D4,i,line[i]); vga(0x3C4,1,1); vga(0x3C4,0,3); vga(0x3CE,6,5);
	out32(CARD+0x0C,0x1FFF); out32(CARD+0x9C,0); out32(CARD+0xA0,639|479<<12); out32(CARD+0xA4,0); out32(CARD+0xAC,0); out32(CARD+0xE4,0); out32(CARD+0xE8,1280<<16|1280); out32(CARD+0x98,640|480<<12); out32(CARD+0x5C,1|1<<7|1<<8|1<<10|1<<11|1<<18|1<<21); idle();
	R[COLORAT]=PAGE(1); R[COLORROW]=1280; R[DEPTHAT]=PAGE(2); R[DEPTHROW]=1280; R[SHOWN]=PAGE(0); R[CLIPX]=640; R[CLIPY]=480; R[TDETAIL]=0; R[TLOD]=32<<6; idle(); }
void stage_texture(int id,int kind,const u16* p) { u32 i,a=MEMORY+BASE(id); idle(); for (i=0;i<87380;i+=2) out32(a+i*2,p[i]|(u32)p[i+1]<<16); out32(a+i*2,p[i]); idle(); }
static void swap(void) { int m=1000000; R[SHOWN]=PAGE(back); R[SWAP]=1; while (m--&&(STATE>>28&7)); back^=1; R[COLORAT]=PAGE(back); }
