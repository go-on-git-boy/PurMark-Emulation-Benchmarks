/* PurMark Emulation Benchmarks for the Super Nintendo with the Super FX chip in the cartridge: four scenes that always play the same.
   What happens in the scenes is in scenes.gsl and runs on the Super FX chip, 60 times a second. This part loads, carries the results to the picture unit and measures */
#ifndef PART
#define PART -1
#endif
#define VERSION 4
#ifndef EXPECT
#define EXPECT 0x88CE65BDul
#endif
typedef unsigned char u8; typedef signed char s8; typedef unsigned u16; typedef int s16; typedef unsigned long u32;
#define COLD __attribute__((minsize,noinline))
#define P(a) (*(volatile u8*)(a))
#define W(a) (*(volatile u16*)(a))
#include "assets.h"
#define STEPS 600
#define SLOT 630
#define SETUP 28
#define TITLE 240
/* start.s */
extern volatile u16 tick,njob,jobout,wm,sound,sbuf,maddr,mleft; extern volatile u8 gmode,mbank,mhere,mslot,fx; u16 now(void);

/* ---- copying, at most 4 KB at once: the sound may not wait longer. Video addresses count words */
static void copy(u8 how,u8 to,u8 bank,u16 from,u16 n) { P(0x4300)=how; P(0x4301)=to; W(0x4302)=from; P(0x4304)=bank; W(0x4305)=n; P(0x420B)=1; }
#define vram(to,what) vram_(to,what)
static COLD void vram_(u16 to,u8 bank,u16 from,u16 n) { u16 k; P(0x2115)=0x80; for (;n;n-=k,from+=k,to+=k>>1) { k=n>4096?4096:n; W(0x2116)=to; copy(1,0x18,bank,from,k); } }
static const u16 nil=0;
static COLD void wipe(u16 to,u16 n) { u16 k; P(0x2115)=0x80; for (;n;n-=k,to+=k>>1) { k=n>4096?4096:n; W(0x2116)=to; copy(9,0x18,0,(u16)&nil,k); } }
#define palette(what) palette_(what)
static void palette_(u8 bank,u16 from,u16 n) { P(0x2121)=0; copy(0,0x22,bank,from,n); }
static void work(u16 a) { wm=a; W(0x2181)=a; P(0x2183)=0; } /* the interrupt puts the address back */
static void frame(void) { u16 q=now(); while (now()==q); }
#define twice(r,v) (P(r)=(u8)(v),P(r)=(v)>>8)
static COLD void scroll(u8 r,u16 x,u16 y) { r=r*2+0x0D; P(0x2100+r)=x; P(0x2100+r)=x>>8; --y; P(0x2101+r)=y; P(0x2101+r)=y>>8; }
static COLD void line(u8 ch,u8 how,u8 to,u16 table,u8 bank) { ch=ch<<4; P(0x4300+ch)=how; P(0x4301+ch)=to; W(0x4302+ch)=table; P(0x4304+ch)=bank; }

/* ---- the Super FX chip. Its work RAM is seen at 0x6000 while it rests */
#define G(a) W(0x6000+(a))
static void gsu_wait(void) { while (P(0x3030)&0x20); (void)P(0x3031); gmode=0; P(0x303A)=0; }
static void gsu_start(u16 at,u8 sheet) { P(0x3034)=1; P(0x3036)=1; P(0x3038)=sheet; P(0x3039)=1; P(0x3037)=0x80; gmode=0x3D; P(0x303A)=0x3D; P(0x301E)=at; P(0x301F)=at>>8; }
static const u8 none=0; static COLD void blank(void) { gsu_wait(); while (njob); frame(); P(0x2100)=0x80; P(0x420C)=0x40; P(0x2106)=P(0x2130)=P(0x2131)=P(0x2123)=P(0x2124)=P(0x2125)=P(0x212B)=P(0x212D)=P(0x212E)=P(0x212F)=P(0x2133)=P(0x211A)=0; P(0x2132)=0xE0; P(0x2101)=0x63; scroll(0,0,0); scroll(1,0,0); scroll(2,0,0); line(1,0,0,(u16)&none,0); line(2,0,0x32,(u16)&none,0); line(3,0,0,0,0x7E); line(4,0,0,0,0x7E); line(5,0,0,0,0x7E); }

/* ---- one scene */
static u8 lines[8],tint[340]; static u16 step,length; /* of the tables for every line */
/* a colour that is added, from c0 at the top to c1 below: every second line two of red, green and blue; the steps between are mixed line by line */
static u8 *tp; static COLD void ramp(const u8* c0,const u8* c1) { static const u8 mix[4]={0,2,3,1}; static const u8 bit[3]={0x20,0x40,0x80}; u8 i,k,c=0; *tp++=1; *tp++=0x22; *tp++=0x82; for (i=0;i<111;++i) { *tp++=2; for (k=0;k<2;++k) { *tp++=bit[c]|(u8)(((u16)c0[c]*(112-i)+(u16)c1[c]*i)/112+mix[i&3]/2+3>>3); if (++c==3) c=0; } } *tp=0; }
static COLD void mode_at(u8 n,u8 first,u8 then) { u8* o=lines; if (n>112) { *o++=112; *o++=first; n-=112; } *o++=n; *o++=first; *o++=1; *o++=then; *o=0; line(1,0,0x05,(u16)lines,0); }
static COLD void flight_in(void) { vram(0x3000,FLIGHT_T); vram(0x5800,FLIGHT_M); vram(0x5000,FIELD_M); vram(0x5400,FIELD_M2); vram(0x2C00,SMOKE_T); vram(0x4C00,SMOKE_M); wipe(0,0x5800); vram(OBJFIX,FLIGHT_S); palette(FLIGHT_P); P(0x2107)=0x50; P(0x2108)=0x59; P(0x2109)=0x4C; P(0x210B)=0x30; P(0x210C)=2; P(0x2105)=1; P(0x212C)=0x13; P(0x212D)=4; P(0x2130)=2; P(0x2131)=0x23; length=32; }
static COLD void race_in(void) { vram(0x3000,RACE_T); vram(0x5800,RACE_M); wipe(0,0x6000); vram(0x2800,TEETH_M); vram(0x2C00,TEETH_M2); vram(OBJFIX,RACE_S); palette(RACE_P); P(0x2107)=0x28; P(0x2108)=0x59; P(0x210B)=0x30; P(0x2105)=1; P(0x212C)=0x13; line(3,3,0x0F,0,0x7E); length=0x10+520; }
static COLD void crowd_in(void) { wipe(0,0x6000); vram(0x3000,CROWD_T); vram(0x5800,CROWD_M); vram(0x2800,SEATS_M); vram(0x2C00,SEATS_M2); vram(0x4D00,VEIL_T); vram(0x5400,VEIL_M); vram(OBJFIX,CROWD_S); palette(CROWD_P); P(0x2107)=0x28; P(0x2108)=0x59; P(0x2109)=0x54; P(0x210B)=0x30; P(0x210C)=4; P(0x2105)=1; P(0x212C)=0x13; P(0x212D)=4; P(0x2130)=2; P(0x2131)=0x23; line(3,3,0x11,0,0x7E); length=0x10+360; }
static COLD void battle_in(void) { wipe(0,0x6000); vram(0x3000,BATTLE_T); vram(0x5800,BATTLE_M); vram(0x1C00,PIT_M); vram(0x2000,PIT_M2); vram(0x1400,BEAM_T); vram(0x2400,BEAM_M); vram(OBJFIX,BATTLE_S); palette(BATTLE_P); P(0x2107)=0x1C; P(0x2108)=0x59; P(0x2109)=0x24; P(0x210B)=0x30; P(0x210C)=1; P(0x2105)=1; P(0x212C)=0x13; P(0x212D)=4; P(0x2130)=2; P(0x2131)=0x23; line(3,3,0x0F,0,0x7E); line(4,3,0x11,0,0x7E); length=0x10+0x208+520; }
static u16 colour; /* the words lie at 0x5000. Signs that change: 0 to 9, A to F, point, -, / */
static COLD void sign(u8 x,u8 y,u8 n) { P(0x2115)=0x80; W(0x2116)=0x5000+((u16)y<<5)+x; W(0x2118)=(n+1)|colour; }
static COLD void number(u8 x,u8 y,u16 v,u8 point) { /* ends at x */ u8 k=0; do { sign(x--,y,(u8)(v%10)); v/=10; if (++k==point) sign(x--,y,16); } while (v||k<=point); }
static COLD void hex(u8 x,u8 y,u16 v) { u8 i=4; while (i--) { sign(x+i,y,(u8)v&15); v>>=4; } }
#define BONE 0x2000
#define GOLD 0x2400
static const u8 T0[3]={10,4,16},T1[3]={74,24,48}; /* 8 for every step of the console */
static COLD void title_in(void) { u8 i; wipe(0,0x6000); vram(0,CAT_T); vram(0x5800,CAT_M); vram(0x3000,LOGO_T); vram(0x5400,LOGO_M); vram(0x4000,TW_T); vram(0x5000,TW_M); palette(TITLE_P); P(0x2107)=0x54; P(0x2108)=0x58; P(0x2109)=0x50; P(0x210B)=0x03; P(0x210C)=4; P(0x2105)=9; P(0x212C)=7; P(0x2131)=0x20; line(3,3,0x0F,0,0x7E); tp=tint; ramp(T0,T1); line(2,2,0x32,(u16)tint,0); length=0x10+520; }
static u32 check; static u16 whole; static u16 fps[4]; static u8 low[4];
static COLD void result_in(void) { u8 i,y; wipe(0,0x6000); vram(0,JAW_T); vram(0x5800,JAW_M); vram(0x3000,PANEL_T); vram(0x5400,PANEL_M); vram(0x4000,RW_T); vram(0x5000,RW_M); palette(RESULT_P); P(0x2107)=0x54; P(0x2108)=0x58; P(0x2109)=0x50; P(0x210B)=0x03; P(0x210C)=4; P(0x2105)=9; P(0x212C)=7; line(3,2,0x10,0,0x7E); length=0x10+40;
	for (i=0;i<4;++i) { y=8+i*2; colour=GOLD; number(18,y,fps[i],1); colour=BONE; number(23,y,low[i],0); }
	colour=BONE; number(18,18,((u32)whole+3)/6,1); colour=GOLD; number(18,20,((u32)whole*100+30)/60,0); colour=BONE; hex(18,22,check>>16); hex(22,22,check); if (EXPECT&&check!=EXPECT) { colour=0x2C00; for (i=18;i<26;++i) sign(i,23,17); } }
static void (*const IN[6])(void)={flight_in,race_in,crowd_in,battle_in,title_in,result_in};
static const u16 ENTRY[6]={MAIN_FLIGHT,MAIN_RACE,MAIN_CROWD,MAIN_BATTLE,MAIN_TITLE,MAIN_RESULT},FIRST[6]={MAIN_FLIGHT0,MAIN_RACE0,MAIN_CROWD0,MAIN_BATTLE0,MAIN_TITLE0,MAIN_TITLE0};
#ifdef TIME /* how many lines of the television the Super FX chip needs for a step, with the time of the interrupt: at 7E:6000 */
static u16 clock_(void) { u16 q,l; do { q=now(); (void)P(0x2137); l=P(0x213D); l|=(P(0x213D)&1)<<8; (void)P(0x213F); } while (q!=now()); if (l<225) l+=262; return q*262+l; }
static u16 t0;
#define LAP0 t0=clock_();
#define LAP1 { u16 t=clock_()-t0; work(0x6000+step*2); P(0x2180)=t; P(0x2180)=t>>8; }
#else
#define LAP0
#define LAP1
#endif
static void scene(u8 n,u16 start,u16 steps) { u16 from,last,second,t,o; u8 worst=60; u16 f; blank(); P(0x3037)=0x80; IN[n](); step=0; G(V_fr)=0; gsu_start(FIRST[n],16); gsu_wait();
	if (n<4) while (now()-start<SETUP); frame(); from=second=now(); G(V_fr)=0; gsu_start(ENTRY[n],G(V_scb));
	LAP0 for (;;) { gsu_wait(); LAP1 if (G(V_snd)) { fx=G(V_snd); G(V_snd)=0; } while (njob); /* what the picture unit reads at every line: to the work RAM, where two of each are */
		o=step&1; work((o?0x4000:0x3000)+0x2F0); copy(0,0x80,0x70,(o?0x1000:0x800)+0x2F0,length); jobout=o?0x1000:0x800;
		njob=1; ++step; if (step==steps) { if (n<5) break; step-=25600; }
		G(V_fr)=step; gsu_start(ENTRY[n],G(V_scb)); LAP0
		if (n<4&&step%60==0) { t=now()-second; f=3600/(t?t:1); if (step>60&&f<worst) worst=f; second=now(); } }
	if (n<4) { t=now()-from; fps[n]=(u32)STEPS*600/t; if (fps[n]>600) fps[n]=600; low[n]=worst; while (now()-start<SLOT); } }

/* ---- sound: the sound processor has its own program. The song comes in 3 bytes at every line of the television */
static u8 port; static COLD void to_spc(u16 to,u8 bank,u16 from,u16 n,u8 first) { /* its start program takes a byte at a time; from work RAM, 128 bytes at once */ static u8 b[128]; u8 k=0; u16 i; W(0x2142)=to; P(0x2141)=1; port=first?0xCC:(u8)(port+3)|1; P(0x2140)=port; while (P(0x2140)!=port);
	for (i=0;i<n;++i) { if (!(i&127)) { work((u16)b); copy(0,0x80,bank,from+i,128); } P(0x2141)=b[i&127]; P(0x2140)=k; while (P(0x2140)!=k); ++k; } port=k; }
#define send(to,what,first) send_(to,what,first)
static COLD void send_(u16 to,u8 bank,u16 from,u16 n,u8 first) { to_spc(to,bank,from,n,first); }
static COLD void sound_on(void) { u16 i; while (W(0x2140)!=0xBBAA); send(0x0200,DRIVER,1); send(FXAT,EFFECTS,0); W(0x2142)=0x0200; P(0x2141)=0; port=(u8)(port+3)|1; P(0x2140)=port; while (P(0x2140)!=port); for (i=0;i<2;++i) { u16 a=i?0x1E40:0x1D00,k; P(a)=0xC6; for (k=1;k<282;++k) P(a+k)=0; for (k=0;k<70;++k) P(a+1+k*4)=1; }
	line(6,4,0x40,0,0); }
static COLD void music(void) { sbuf=0x1D00; mbank=MUSIC_BANK; mhere=118; maddr=0x8000; mleft=MUSIC_N; mslot=LEAD; sound=1; P(0x420C)=0x40; }
int main(void) { u16 i,t; u8 k; P(0x4200)=0; P(0x2100)=0x80; P(0x303A)=0; work(0); for (i=0;i<0x2000;i+=2) G(i)=0; tick=0; sbuf=0x1D00; sound_on(); P(0x4200)=0x80; blank(); 
	#if PART>=0
	music(); for (;;) { t=now(); scene(PART,t,STEPS); }
	#endif
	frame(); music(); t=now(); scene(4,t,TITLE-SETUP-20); while (now()-t<TITLE-SETUP); i=now(); /* a scene is loaded while it is dark, so that its first step comes when the Dreamcast's does */ for (k=0;k<4;++k) scene(k,t+TITLE-SETUP+k*SLOT,STEPS); whole=now()-i; gsu_wait(); check=(u32)G(V_c1)<<16|G(V_c2); scene(5,0,30000); for (;;); }
