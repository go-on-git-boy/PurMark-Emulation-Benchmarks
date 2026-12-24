/* plat.c : screen, clock and sound of a PC under DOS */
#include "plat.h"
volatile u16 tick; void main_(void); void music(void);
static inline void outb(u16 p,u8 v) { __asm__ volatile("outb %0,%1"::"a"(v),"d"(p)); }
static inline u8 inb(u16 p) { u8 v; __asm__ volatile("inb %1,%0":"=a"(v):"d"(p)); return v; }
void* memset(void* d,int c,unsigned long n) { u8* p=d; while (n--) *p++=c; return d; }
void* memcpy(void* d,const void* s,unsigned long n) { u8* p=d; const u8* q=s; while (n--) *p++=*q++; return d; }
static const u8 RGB[16][3]={{0,0,0},{255,255,255},{210,40,40},{250,220,60},{60,90,220},{240,150,40},{20,120,40},{80,190,70},{110,110,120},{180,180,190},{130,80,40},{150,200,250},{100,150,235},{60,90,190},{170,70,190},{60,200,220}};
static void palette(u8 on) { u16 i; u8 k; outb(0x3C8,0); for (i=0;i<256;++i) for (k=0;k<3;++k) outb(0x3C9,on?(RGB[i>>4][k]+RGB[i&15][k])>>3:0); }
void show(void) { __asm__ volatile("pushw %%ds; pushw %%es; pushw %%fs; popw %%ds; movw $0xA000,%%ax; movw %%ax,%%es; xorw %%si,%%si; xorw %%di,%%di; movw $16000,%%cx; cld; rep movsl; popw %%es; popw %%ds":::"ax","cx","si","di","memory"); }
void blank(void) { FILLB(0,0,32000); FILLB((VP)32000,0,32000); show(); }
void look(u8 k) { (void)k; palette(1); }
static void opl(u8 r,u8 v) { u8 i; outb(0x388,r); for (i=0;i<6;++i) inb(0x388); outb(0x389,v); for (i=0;i<35;++i) inb(0x388); }
static const u16 F[12]={345,365,387,410,435,460,488,517,547,580,614,651}; static const u8 OP[4]={0,1,2,8};
void voice(u8 n,u8 note,u8 loud) { static u8 was[3]; if (note==255) { opl(0xB0+n,0); was[n]=255; return; } opl(0x43+OP[n],(15-loud)*2+(n?8:4)); if (was[n]==note) return; was[n]=note; opl(0xB0+n,0); opl(0xA0+n,F[note%12]); opl(0xB0+n,0x20|(note/12+(n==2?1:2))<<2|F[note%12]>>8); }
void drum(u8 a) { opl(0xBD,a?0x28:0x20); }
static void sound(void) { u16 i; for (i=1;i<0xF6;++i) opl(i,0); opl(1,0x20); for (i=0;i<3;++i) { u8 o=OP[i]; opl(0x20+o,i==2?0x21:0x22); opl(0x40+o,0x1A); opl(0x60+o,0xF3); opl(0x80+o,0x76); opl(0x23+o,0x21); opl(0x43+o,63); opl(0x63+o,0xF2); opl(0x83+o,0x57); opl(0xC0+i,6); } opl(0x34,1); opl(0x54,8); opl(0x74,0xF8); opl(0x94,0x88); opl(0xA7,0x40); opl(0xB7,6); opl(0xBD,0x20); }
void timer_(void) { ++tick; if (tick&1) music(); }
void pc_main(void) { sound(); outb(0x43,0x36); outb(0x40,11932&255); outb(0x40,11932>>8); blank(); draw_init(); main_(); }
