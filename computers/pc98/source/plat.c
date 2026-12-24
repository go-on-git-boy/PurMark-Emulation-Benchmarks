/* plat.c : screen, clock and sound of the PC-98 */
#include "plat.h"
volatile u16 tick; void main_(void); void music(void); static u8 cur; u32 T[512];
static inline void outb(u16 p,u8 v) { __asm__ volatile("outb %0,%1"::"a"(v),"d"(p)); }
static inline u8 inb(u16 p) { u8 v; __asm__ volatile("inb %1,%0":"=a"(v):"d"(p)); return v; }
void* memset(void* d,int c,unsigned long n) { u8* p=d; while (n--) *p++=c; return d; }
void* memcpy(void* d,const void* s,unsigned long n) { u8* p=d; const u8* q=s; while (n--) *p++=*q++; return d; }
static const u16 RGB[16]={0x000,0xFFF,0xD22,0xFD3,0x45D,0xE92,0x172,0x5B4,0x667,0xBBC,0x852,0x9CF,0x69E,0x35B,0xA4B,0x3CD};
static void palette(u8 on) { u8 i; for (i=0;i<16;++i) { u16 c=on?RGB[i]:0; outb(0xA8,i); outb(0xAA,c>>4&15); outb(0xAC,c>>8); outb(0xAE,c&15); } }
/* four points of memory are a byte in each of the four planes */
void show(void) { outb(0xA6,cur); __asm__ volatile(
	"pushl %%ebp; pushw %%es; pushw %%gs; pushw %%ds; movw $0xA800,%%ax; movw %%ax,%%ds; movw $0xB800,%%ax; movw %%ax,%%es; movw $0xE000,%%ax; movw %%ax,%%gs; xorw %%si,%%si; xorw %%di,%%di; xorl %%ebx,%%ebx; movb $80,%%cl\n"
	"1: movb %%fs:(%%si),%%bl; movl %%cs:T(,%%ebx,4),%%eax; shll $2,%%eax; movb %%fs:1(%%si),%%bl; orl %%cs:T(,%%ebx,4),%%eax; shll $2,%%eax; movb %%fs:2(%%si),%%bl; orl %%cs:T(,%%ebx,4),%%eax; shll $2,%%eax; movb %%fs:3(%%si),%%bl; orl %%cs:T(,%%ebx,4),%%eax\n"
	"movb %%al,(%%di); movb %%ah,-0x8000(%%di); shrl $16,%%eax; movb %%al,%%es:(%%di); movb %%ah,%%gs:(%%di)\n"
	"incw %%di; addw $4,%%si; decb %%cl; jnz 1b; movb $80,%%cl; xorb $1,%%bh; cmpw $64000,%%si; jb 1b; popw %%ds; popw %%gs; popw %%es; popl %%ebp":::"eax","ebx","ecx","edx","esi","edi","memory","cc"); outb(0xA4,cur); cur^=1; }
void blank(void) { palette(0); FILLB(0,0,32000); FILLB((VP)32000,0,32000); show(); show(); }
void look(u8 k) { (void)k; palette(1); }
static void opn(u8 r,u8 v) { u8 i; for (i=0;i<20;++i) inb(0x5F); outb(0x188,r); for (i=0;i<4;++i) inb(0x5F); outb(0x18A,v); }
static const u16 PERIOD[52]={
#include "period.h"
};
void voice(u8 n,u8 note,u8 loud) { u16 p; if (note==255) { opn(8+n,0); return; } p=PERIOD[note>51?51:note]; opn(n*2,p); opn(n*2+1,p>>8); opn(8+n,loud); }
void drum(u8 a) { if (a) { opn(6,12); opn(7,0x9C); opn(10,14); } else opn(7,0xB8); }
void timer_(void) { ++tick; music(); outb(0x64,0); }
void pc_main(void) { u16 i; u8 k; for (i=0;i<256;++i) { u32 v=0; for (k=0;k<4;++k) v|=(u32)((i>>(4+k)&1)<<1|(i>>k&1))<<(k*8); T[i]=v; T[256+(u8)(i<<4|i>>4)]=v; } outb(0x6A,1); opn(7,0xB8); cur=1; draw_init(); blank(); outb(0x64,0); main_(); }
