/* plat.c : screen, clock and sound of the DAI. The picture lies in the memory from BFFF downwards. Every line begins with a byte for its kind and height and one that can change one of four colours */
#include "plat.h"
#define SOUND0 (*(volatile u8*)0xFC00)
#define SOUNDS (*(volatile u8*)0xFC06)
#define LOUD (*(volatile u8*)0xFD04)
void copy_out(void); u16 now_(void);
static u8 play,beat,scene,i,n; static u16 then; static u8* p; static const u8* q;
static const u16 NOTE[8]={3822,3214,2551,2145,2863,2408,1911,1607};
static void voice(void) { static u16 f; if (play&&now_()-then>=16) { then+=16; f=NOTE[(beat>>2^beat<<1)&7]; ++beat; SOUND0=(u8)f; SOUND0=f>>8; LOUD=9; } }
u16 now(void) { voice(); return now_(); }
static void line_(u8 kind,u8 colour,u8 n) { *p--=kind; *p--=colour; while (n--) { *p--=0; *p--=0; } }
/* how many lines of blocks, and their colour: 3 red, 5 green, 10 orange, 11 pink, 12 light blue, 13 light green, 14 yellow, 15 white */
static const u8 LOOK[4][9]={ {24,15,32,5,0,0,0,0,0},{18,12,38,13,0,0,0,0,0},{24,12,11,5,21,14,0,0,0},{22,11,12,15,22,10,0,0,0} };
void look(u8 k) { scene=k; p=(u8*)0xBFFF; line_(0,0xC0,11); line_(0,0xDF,11);
	if (k<4) { q=LOOK[k]; while (*q) { for (n=*q++;n;--n) line_(4,0xE0|*q,11); ++q; } line_(0x6F,0x40,44); }
	else for (i=0;i<18;++i) line_(0x6F,i<3?0xDE:0xDF,44);
	line_(0x0F,0x40,11); }
void show(void) { copy_out(); voice(); }
void type(u8 x,u8 y,const char* t) { p=(u8*)(0xBFFF-48-2); if (scene<4) p-=56*24+12; else p-=(u16)(y+1)*90+12; p-=x+x; while (*t) { *p=*t++; p-=2; } }
void gauge(u8 a) { if (a<16) { p=(u8*)(0xBFFF-48-2-56*24-12-34-1); p-=a+a; *p=0xFF; } }
void song(u8 on) { beat=0; play=on; then=now_()-16; }
void hush(void) { play=0; LOUD=0; }
void setup(void) { SOUNDS=0x36; hush(); }
