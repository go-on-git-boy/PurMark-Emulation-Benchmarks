/* hw.h : the console's own part, in C. start.s has the beginning and the interrupts */
#define P8(a) (*(volatile u8*)(a))
#ifdef SGX /* two picture chips: the game is on the second one, the first shows more things and a picture in front of it */
#define VDC(n) P8(0x210+(n))
#define FRONT(n) P8(0x200+(n))
#define MAXS 128
static u8 fr; /* loading: for both chips */
#else
#define VDC(n) P8(0x200+(n))
#define MAXS 64
#endif
#define DI __asm__ volatile("sei":::"memory")
#define EI __asm__ volatile("cli":::"memory")
#define ZP __attribute__((section(".zp.bss")))
extern volatile u16 tick,shown_; extern volatile u8 ready,back,st_at[4]; extern u8 nxt[256],xl[2][256],bb[2][256];
u8 every,song,bang,first_; u8 *lp,*lq; static u8 sc,nt; static u8 ns; u16 sat[MAXS*4]; extern u8 l_from[2],l_to[2],by_[2];
static void reg(u8 r,u16 v) { DI; VDC(0)=r; VDC(2)=(u8)v; VDC(3)=v>>8; EI; }
void window(u8 bank); void copy(const u8* from,u16 n); /* start.s: a page of the cartridge at 0x4000, a block to the picture memory */
static void load_(u8 bank,u16 at,u16 n,u16 to) { const u8* p=(const u8*)(0x4000+at); window(bank+4); while (n) { u16 k=n>32?32:n; DI; VDC(0)=0; VDC(2)=(u8)to; VDC(3)=to>>8; VDC(0)=2; copy(p,k); EI; p+=k; to+=k>>1; n-=k; } }
static void pal_(u8 bank,u16 at,u16 n,u16 to) { const u8* p=(const u8*)(0x4000+at); window(bank+4); P8(0x402)=(u8)to; P8(0x403)=to>>8; for (;n;n-=2) { P8(0x404)=*p++; P8(0x405)=*p++; } }
#ifdef SGX
static void frontreg(u8 r,u16 v) { FRONT(0)=r; FRONT(2)=(u8)v; FRONT(3)=v>>8; }
static void front_(u8 bank,u16 at,u16 n,u16 to) { const u8* p=(const u8*)(0x4000+at); window(bank+4); DI; frontreg(0,to); FRONT(0)=2; for (;n;n-=2) { FRONT(2)=*p++; FRONT(3)=*p++; } EI; }
#define front(...) front_(__VA_ARGS__)
#endif
#define load(...) load_(__VA_ARGS__)
#define pal(...) pal_(__VA_ARGS__)
static void put_at(u16 a,u16 e) { DI; VDC(0)=0; VDC(2)=(u8)a; VDC(3)=a>>8; VDC(0)=2; VDC(2)=(u8)e; VDC(3)=e>>8; EI; }
void put_ent(u8 x,u8 y,u16 e) { u16 a=((u16)y<<5)+x; put_at(a,e); put_at(a+1024,e); }
void put(u8 x,u8 y,u8 t) { put_ent(x,y,t+256); }
static void clear(void) { u8 i,k; put_at(0x1000,0); for (i=0;i<16;i++) { DI; VDC(0)=0; VDC(2)=i; VDC(3)=0x10; VDC(0)=2; VDC(2)=0; VDC(3)=0; EI; } for (k=0;k<64;k++) { DI; VDC(0)=0; VDC(2)=(u8)(k<<5); VDC(3)=k>>3; VDC(0)=2; for (i=0;i<32;i++) { VDC(2)=0; VDC(3)=1; } EI; } }
void obj_begin(void) { ns=0; lp=xl[back]; lq=bb[back]; }
static void fill_(u8 a,u8 b,u8 x) { lp=xl[back]+a; lq=bb[back]+a; do { *lp++=x; *lq++=0; } while (++a!=b); }
static void cell(s16 x,s16 y,u8 t,u8 a,u8 f) { u16* o; (void)a; if (ns>=MAXS) return; o=sat+((u16)ns<<2); *o++=y+64; *o++=x+32; *o++=0x4000/32+((u16)t<<1); *o++=f?0x0880:0x0080; ns++; }
/* a whole one on the screen, the usual case */
#define CELL_FAST { u16 *o=sat+((u16)ns<<2),x0=x+32,y0=y+64,at=flip?0x0880:0x0080; if ((u8)(ns+n)>MAXS) return; ns+=n; do { *o++=y0+p[1]; *o++=x0+(flip?w-p[0]:p[0]); *o++=0x4000/32+((u16)p[2]<<1); *o++=at; p+=3; } while (--n); }
#ifdef SGX
#define FRONTOFF DI; frontreg(5,0); EI;
#define FRONTON P8(0x208)=P8(0x209)=sc<4?0x33:0x22; if (sc<4) { DI; frontreg(5,0xC0); EI; }
#else
#define FRONTOFF
#define FRONTON
#endif
/* the LaserDisc player: 32 registers. The picture chip's things and squares are shown whole, the disc's film everywhere else */
#define LD(n) P8(0x1920+(n))
static void film(u8 c) { static const u16 at[6]={0x0001,0x0151,0x0481,0x0811,0x1141,0x1471}; u16 a=at[c]; LD(12)=4; LD(8)=0; LD(9)=a>>8; LD(10)=(u8)a; } /* dark, look for a picture (decimal number) and play on from there */
static void film_on(void) { LD(12)=0; }
static void show(void) { ready=1; while (ready); }
static void off(void) { nt=0; obj_begin(); fill_(0,H,0); while (ns<MAXS) { sat[(u16)ns<<2]=0; ns++; } l_from[back]=250; l_to[back]=0; by_[back]=0; every=1; show(); reg(5,0x08); FRONTOFF }
void scene_load(u8 n) { u8 i=0; film(n+1); off(); sc=n; clear(); do nxt[i]=n!=2||i>=BAND3?i+1:i<BAND1?BAND1:i<BAND2?BAND2:BAND3; while (++i); /* the next line that changes */
#define SCENE(n) load(BG##n,0x1000); load(FG##n,0x4000); pal(PALB##n,0); pal(PALF##n,256); SCENEX(n)
#ifdef SGX
#define SCENEX(n) front(MAPX##n,0); front(BGX##n,0x1000); front(FG##n,0x4000); pal(PALX##n,240);
#else
#define SCENEX(n)
#endif
	if (n==0) { SCENE(0) load(MAPA0,0); load(MAPB0,1024+LAND*4); } else if (n==1) { SCENE(1) load(MAPA1,0); load(MAPB1,1024+LAND*4); } else if (n==2) { SCENE(2) load(MAPA2,0); } else { SCENE(3) } }
void scene_on(void);
void page(void) { static u8 last; film(last); if (last) LD(3)=0x20; /* the results: one picture stands still */ last=5; off(); sc=9; clear(); load(PAGE,0x1000); pal(PALP,0); }
void page_show(void) { scene_on(); }
static u16 rowe[NC];
static void wall_row(u8 r,const u8* t) { u16 a=((u16)r<<5)+(nt?0:1024); u8 i; for (i=0;i<NC;i++) rowe[i]=t[i]+(256+WALLBASE); DI; VDC(0)=0; VDC(2)=(u8)a; VDC(3)=a>>8; VDC(0)=2; copy((const u8*)rowe,NC*2); EI; }
extern const u8 squares[]; /* a quarter of the square of 0 to 511, low bytes and high bytes */
u16 mul8a(u8 a,u8 b);
#define mul8 mul8a
static void tone(u8 ch,u8 n,u8 v); static void noise(u8 v);
#include "cells.h"
void scene_on(void) { u8 i; if (sc<4) for (i=0;i<32;i++) put_ent(i,H/8,STAT[sc][1]); P8(0x402)=0; P8(0x403)=1; P8(0x404)=0; P8(0x405)=0; P8(0x402)=0; P8(0x403)=0; P8(0x404)=0; P8(0x405)=0; reg(5,0xCC); film_on(); FRONTON }
void present(void) { u16* o=sat+((u16)ns<<2); while (ns<MAXS) { *o=0; o+=4; ns++; } if (sc==3) { nt^=1; by_[back]=nt; xl[back][0]=0; l_from[back]=250; l_to[back]=0; } else { by_[back]=0; l_from[back]=sc==2?BAND1:LAND; l_to[back]=H-7; xl[back][H-8]=0; bb[back][H-8]=0; } show(); }
static void tone(u8 ch,u8 n,u8 v) { u16 p=period[n]; P8(0x800)=ch; if (n&&v) { P8(0x802)=(u8)p; P8(0x803)=p>>8; P8(0x804)=0x80|(16+v); } else P8(0x804)=0x80; }
static void noise(u8 v) { P8(0x800)=4; P8(0x807)=0x80|20; P8(0x804)=v?0x80|(14+v):0x80; }
/* 60 times a second, at the end of the picture; start.s has changed the lines before */
extern u8 took;
__attribute__((used,interrupt_norecurse)) void vblank_c(void) { if (took) { took=0; VDC(0)=0; VDC(2)=0; VDC(3)=0x7F; VDC(0)=2; copy((const u8*)sat,512);
#ifdef SGX
	{ static u8 fx; frontreg(0,0x7F00); FRONT(0)=2; __asm__ volatile("jsr copyfront":::"a","x","y","p","memory"); fx+=sc==0?3:sc==2?2:1; frontreg(7,sc==3?0:fx); }
#endif
 if (ba) { u16 e=STAT[sc][bt],a=((u16)(H/8-1)<<5)+ba; for (u8 k=0;k<2;k++) { VDC(0)=0; VDC(2)=(u8)a; VDC(3)=a>>8; VDC(0)=2; VDC(2)=(u8)e; VDC(3)=e>>8; a+=1024; } ba=0; } shown_=tick; ready=0; } music(); }
void setup(void) { static const u16 R[][2]={{5,0},{6,0},{7,0},{8,0},{9,0x40},{10,0x0102},{11,0x041F},{12,0x1502},{13,0xDF},{14,3},{15,0x10},{19,0x7F00}}; u8 i,k; for (i=0;i<12;i++) reg(R[i][0],R[i][1]);
#ifdef SGX
	P8(0x208)=0x33; P8(0x209)=0x33; P8(0x20A)=0; P8(0x20B)=0; P8(0x20C)=0; P8(0x20D)=0; for (i=1;i<12;i++) frontreg(R[i][0],R[i][1]); frontreg(5,0);
#endif
	LD(1)=0xC0; LD(13)=0xC0; LD(12)=4; LD(26)=0xFC; LD(27)=0xFC; LD(28)=0; LD(29)=0; LD(6)=6; LD(2)=0x25; /* mix, sound of the film and the digital track, how much of each layer, look by picture number, play */
	reg(5,8);	 P8(0x400)=4; P8(0x801)=0xEE; for (i=0;i<6;i++) { P8(0x800)=i; P8(0x804)=0x40; P8(0x804)=0; for (k=0;k<32;k++) P8(0x806)=i==0?(k<16?26:4):i==1?(k<8?28:6):i==2?(k<16?k*2:62-k*2):0; P8(0x805)=0xFF; P8(0x804)=0x80; } }
void game(void);
int main(void) { setup(); EI; game(); return 0; }
