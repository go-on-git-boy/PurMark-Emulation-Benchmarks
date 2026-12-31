/* main.c : PurMark Emulation Benchmarks, VTech Socrates: the show and the result page */
typedef unsigned char u8; typedef unsigned int u16; typedef unsigned long u32;
#define TICK (*(volatile u16*)0xba02)
#define SHOWN (*(volatile u8*)0xba04)
#define BK (*(u8*)0xba08)
#define PTR (*(u16*)0xba0a)
#define PAGE (*(u8*)0xba0c)
#define CK ((u16*)0xba10)
#define ROW (*(u8*)0xba14)
void play(void); void wipe(void); void wipeall(void); void sums(void); void setpal(const u8*);
#include "tables.h"
static __sfr __at 8 RAM;
static u16 fps[4]; static u8 low[4];
static u16 now(void) { u16 a; do a=TICK; while (a!=TICK); return a; }
static void until(u16 t) { while ((int)(now()-t)<0); }
static void at(u8 k) { BK=START[k][0]; PTR=START[k][1]|(u16)START[k][2]<<8; }
static void turn(void) { SHOWN=PAGE>>3; PAGE^=8; } /* seen from the next picture of the screen on */
static u8 T[4]; static u8 *D_; static const u8 *F_;
static void row(void) { u8 b=*F_++; u8 *d=D_; d[0]=T[b>>6]; d[1]=T[b>>4&3]; d[2]=T[b>>2&3]; d[3]=T[b&3]; D_=d+128; }
static void letter(u8 x,u8 y,u8 g,u8 c) { u16 a=(u16)(y+TOP)*128+LEFT+x*4; u8 i; RAM=(PAGE|1)|(a&0x4000?4:0); T[1]=c<<4; T[2]=c; T[3]=c*17; D_=(u8*)(0xc000|a); F_=FONT+(u16)g*8; for (i=8;i;i--) row(); }
static void say(u8 x,u8 y,const char *s,u8 c) { while (*s) letter(x++,y,*s++-32,c); }
static void number(u8 x,u8 y,u16 v,u8 dot) { u8 n=0; do { letter(x--,y,v%10+16,GOLD); v/=10; if (dot&&!n) letter(x--,y,'.'-32,GOLD); n++; } while (v||(dot&&n<2)); }
static void scene(u8 k) {
	u8 st=STEP[k],p,worst=255,n=1,w=0,i; u16 S=T0+(u16)k*630,due,t=0;
	wipe(); until(S-1); turn(); until(S);		/* dark for half a second */
	setpal(PALS+(u16)k*1600+1600); wipe(); at(k+1); ROW=99; play(); sums();
	S+=30; until(S-1); turn(); until(S); due=S+st*2;
	for (p=1;p<PICS[k];p++) {
		play(); sums(); until(due-1); t=now()+1; turn(); until(t); due+=st;
		i=(t-S)/60; if (i==w) n++; else { if (n<worst) worst=n; if (i>w+1) worst=0; w=i; n=1; }
	}
	fps[k]=(u16)((u32)PICS[k]*600/(t-S+st)); if (n<worst) worst=n; low[k]=worst;
}
void main(void) {
	u8 k; static const char H[]="0123456789ABCDEF"; u8 *c;
	wipeall(); PAGE=8; wipeall(); setpal(PALS); at(0); play(); TICK=0; turn(); __asm__("ei"); until(T0-8);
	for (k=0;k<4;k++) scene(k);
	wipe(); until(T0+2519); turn(); until(T0+2520); setpal(PALS+5*1600); wipe(); at(5); play();
	for (k=0;k<4;k++) { number(18,ROWS[k],fps[k],1); number(26,ROWS[k],low[k],0); }
	c=(u8*)0xba13; for (k=0;k<8;k+=2,c--) { letter(NX+k,ROWS[4],H[*c>>4]-32,GOLD); letter(NX+1+k,ROWS[4],H[*c&15]-32,GOLD); }
	if (*(u32*)0xba10==EXPECT) say((30-15)/2,ROWS[5],"AS IT SHOULD BE",GOLD); else say((30-19)/2,ROWS[5],"NOT AS IT SHOULD BE",5);
	until(T0+2549); turn(); for (;;);
}
