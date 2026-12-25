/* PurMark, Atari 7800. Pictures and figures come from the Dreamcast version (build78.py), engine.s shows them, logic.h is what the check number is made of */
typedef unsigned char u8; typedef signed char s8; typedef unsigned int u16; typedef int s16;
#define ZP __attribute__((section(".zp.bss")))
#define NB 10
#define MOVE
#define P(a) (*(volatile u8*)(a))
#include "../logic.h"
#include "tables.h"
#ifndef EXPECT
#define EXPECT 0x22DCF01Ful
#endif
extern ZP volatile u8 ticks[2],ready,musicon; extern ZP u8 zone,bank,vb,hdrb,hdrh,nslots,stb; extern ZP u8 *stp; extern ZP const u8 *mus,*msl; extern u8 slo[80],shi[80],sxx[80],syy[80],col[196]; extern u8 vlast[2];
void start_scene(void); void next_step(void); void draw(void); void wait(void); void clean(void);
static u16 now(void) { u8 a,b; do { b=ticks[1]; a=ticks[0]; } while (b!=ticks[1]); return (u16)b<<8|a; }
static u16 fps[4]; static u8 low[4]; static u16 all;
static void show(void) { ready=vb; while (ready) ; vb^=8; }
static void begin(u8 k) { clean(); vb=0x50; vlast[0]=vlast[1]=0; hdrb=HB[k]; hdrh=HH[k]; nslots=61; start_scene(); stb=SB[k]; stp=(u8*)(u16)((u16)SH[k]<<8|SL[k]); }
static void bar(void) { static u8 at,n; static const u8 m[4]={0xC0,0x30,0x0C,0x03}; u8* p; if (step==1) { at=0; n=0; } if (++n<25) return; n=0; p=(u8*)(0x6000|248|(at>>2)); p[0x700]=p[0x700]&~m[at&3]|(m[at&3]&0xAA); p[0x800]=p[0x700]; ++at; }
static void sparks(void) { u8 i,v; v=part==2&&!((step>198&&step<300)||step>552); for (i=0;i<NB;++i) { if (life[i]&&!v) { slo[51+i]=life[i]>40?0xFE:0xFF; shi[51+i]=0xE0; sxx[51+i]=xh[i]; syy[51+i]=yh[i]+24-12; } else shi[51+i]=0; } }
static void scene(u8 k) { u16 start=now(),from,last,t,f; u8 i=0,worst=255; begin(k); logic_start(k); slo[50]=0xC0; shi[50]=0x1F; sxx[50]=132; syy[50]=24+6;
	while ((u16)(now()-start)<29) ; from=last=now();
	while (step<600) { logic(); next_step(); sparks(); draw(); bar(); show(); if (++i==60) { t=now(); f=t-last; last=t; i=0; f=(3600+(f>>1))/f; if (f<worst) worst=f; } }
	t=now()-from; { unsigned long q=360000ul; fps[k]=(u16)(q/t); } low[k]=worst; all+=t+30; }
/* ---- letters: 1 point a bit, 8 points wide, 16 lines, in the cartridge's memory */
static void text(u8 z,u8 x,const char* s) { u8 c,i,b; u8* p=(u8*)(0x4000+((u16)z*24+x)); while ((c=*s++)) { const u8* g=font+(u16)(u8)(c-32)*8; for (i=0;i<8;++i) { b=g[7-i]; ((u8*)p)[(u16)(i+4)<<8]=b; } ++p; } }
static void num(char* o,u16 v,u8 pt) { u8 n=0; char* q=o+5; q[1]=0; do { if (pt&&n==1) *q--='.'; *q--='0'+v%10; v/=10; ++n; } while (v||(pt&&n<2)); while (q>=o) *q--=' '; }
static void hex(char* o,u16 v) { u8 i; for (i=0;i<4;++i) { u8 d=v>>12; v<<=4; *o++=d<10?'0'+d:'A'-10+d; } *o=0; }
int main(void) { u8 k; u16 t; char s[12]; static const char* const NM[4]={"FLIGHT","RACE","CROWD","BATTLE"};
	P(0x451)=P(0x453)=P(0x455)=P(0x457)=0; P(0x45F)=3; P(0x458)=0x51; P(0x15)=8; P(0x17)=6; P(0x16)=1; P(0x19)=P(0x1A)=0; ck=ch=0; all=0;
	begin(4); next_step(); mus=(u8*)0x8C00; msl=(u8*)0x8000; musicon=1; draw(); show(); t=now(); while ((u16)(now()-t)<240) ;
	for (k=0;k<4;++k) scene(k);
	begin(5); for (t=0x4000;t<0x5000;++t) *(u8*)t=0; next_step();
	text(0,1,"YOU HAVE BEEN MEASURED"); text(1,0,"SCENE   GAME FPS  LOWEST"); for (k=0;k<4;++k) { text(2+k,0,NM[k]); num(s,fps[k]/60*0+fps[k],1); text(2+k,8,s); num(s,low[k],0); text(2+k,17,s); }
	text(6,2,"SPEED = 4193/SECONDS"); text(7,2,"THAT IS ALL OF YOU."); text(8,0,"SAME RUN CHECK"); hex(s,ch); text(8,15,s); hex(s,ck); text(8,19,s); text(9,4,ch==(u16)((unsigned long)EXPECT>>16)&&ck==(u16)EXPECT?"AS IT SHOULD BE":"NOT AS IT SHOULD BE"); draw(); show(); for (;;) ; return 0; }
