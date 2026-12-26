/* main.c : PurMark on the TurboGrafx-16: order of the scenes, measuring, result page. The scenes themselves are programs for engine.S */
typedef unsigned char u8; typedef unsigned short u16; typedef unsigned long u32;
#define P8(a) (*(volatile u8*)(a))
#define FIG(n) P8(0x200+(n)) /* the chip with the figures */
#ifdef SGX
#define VDC(n) P8(0x210+(n))
#else
#define VDC(n) P8(0x200+(n))
#endif
#define DI __asm__ volatile("sei":::"memory")
#define EI __asm__ volatile("cli":::"memory")
#define ZP __attribute__((section(".zp.bss")))
extern ZP u16 px,py; extern ZP u8 nx,ny; extern u8 bxa[]; 
#define BUF ((u8)((u16)bxa>>8))
extern ZP volatile u16 tick; extern ZP volatile u8 ready,linemode; extern ZP u8 *pp; extern ZP u8 pb,h0,h1,nslot,nmask; extern ZP volatile u8 mu_part,mu_bank; extern ZP u8* volatile mu_p; extern ZP volatile u16 mu_left; extern u8 dn[48];
void run_(void);
typedef struct { u8 b; u16 at; } Far; typedef struct { Far start,pal; u8 ninit; u16 steps; u8 slots,nb; } Scene;
#ifndef CD
#include "music.h"
#endif
#include "load.h"
#ifndef PART
#define PART -1 /* 0 to 3 repeats one scene without an end, for measuring */
#endif
#define STEPS 600
#define SLOT 630
static void reg(u8 r,u16 v) { DI; VDC(0)=r; VDC(2)=(u8)v; VDC(3)=v>>8; VDC(0)=2; EI; }
static void at(u16 a) { DI; VDC(0)=0; VDC(2)=(u8)a; VDC(3)=a>>8; VDC(0)=2; EI; }
static void word(u16 v) { VDC(2)=(u8)v; VDC(3)=v>>8; }
#include "data.h"
#ifdef CD
#include "cd.h"
#endif
static void banks(u8 b) { __asm__ volatile("tam #4\n\tinc a\n\ttam #8":"+a"(b)); }
#ifndef CD
static void music(u8 n) { u16 b=mu_at[n],p; u8 k=MUSIC_BANK; while (b>=372) { b-=372; k++; } p=0x8000+b*22; DI; mu_part=k>>6; mu_bank=64+(k&63); mu_p=(u8*)p; mu_left=mu_n[n]; EI; }
#endif
static void vsync(void) { u8 t=(u8)tick; while ((u8)tick==t); }
/* a scene begins: dark, colours, first tiles and map */
#ifdef SGX
static void figs(u8 r,u16 v);
#endif
static void begin(const Scene* s,u8 lines) { u16 i; const u8* p; u8 n; reg(5,0x08);
#ifdef SGX
	figs(5,0);
#endif
	 vsync(); linemode=0; px=0; py=128; nx=ny=BUF; vsync(); for (i=0;i<48;i++) dn[i]=0; nslot=s->slots; nmask=s->nb;
	{ DI; FIG(0)=0; FIG(2)=0; FIG(3)=0x7F; FIG(0)=2; EI; for (i=0;i<256;i++) { FIG(2)=0; FIG(3)=0; } } banks(s->pal.b); p=(const u8*)s->pal.at; P8(0x402)=0; P8(0x403)=0; for (i=0;i<512;i++) { P8(0x404)=*p++; P8(0x405)=*p++; }
	pb=s->start.b; pp=(u8*)s->start.at; for (n=s->ninit;n;n--) run_(); linemode=lines; ready=1; while (ready); }
#ifdef SGX
static void figs(u8 r,u16 v) { FIG(0)=r; FIG(2)=(u8)v; FIG(3)=v>>8; FIG(0)=2; }
static void on(u8 lines) { vsync(); figs(5,0x40); reg(5,lines?0x8C:0x88); }
#else
static void on(u8 lines) { vsync(); reg(5,lines?0xCC:0x88); }
#endif
typedef struct { u16 ticks; u8 low; } Result; static Result res[4]; static u32 check; static u16 total;
static void digit(u8 x,u8 y,u8 c,u8 pal) { u16 a=((u16)y<<6)+x,e=((u16)pal<<12)+DIGITS_AT+c*2; at(a); word(e); at(a+64); word(e+1); }
static void number(u8 x,u8 y,u32 v,u8 w,u8 dot,u8 pal) { u8 i=0; do { if (i==dot&&dot) { digit(x+w-1-i,y,16,pal); i++; } digit(x+w-1-i,y,v%10,pal); v/=10; i++; } while (i<w&&(v||(dot&&i<=dot+1))); }
static void scene(u8 n) { const Scene* s=&scenes[n+1]; u16 t0=tick,a; u16 i; u8 sec=0,low=99; u32 c=0;
#ifdef CD
	{ u8 b; reg(5,8); vsync(); card(segs[n].at); for (b=0;b<segs[n].banks;b++) ram8(0x70+b); }
#endif
	begin(s,1); music(n+1); on(1); while (tick-t0<SLOT-STEPS-2) ; h0=h1=0; ready=1; while (ready); a=tick;
	{ u16 st=tick; for (i=0;i<STEPS;i++) { run_(); c=(c<<5|c>>27)+(((u16)h1<<8|h0)^i); ready=1; while (ready); sec++; if (tick-st>=60) { if (sec<low) low=sec; sec=0; st+=60; } } }
	res[n].ticks=tick-a; res[n].low=low>60?60:low; check=(check^c)*16777619u; if (PART<0) while (tick-t0<SLOT); }
int main(void) { static const u16 R[][2]={{5,0},{6,0},{7,0},{8,0},{9,0x10},{10,0x0202},{11,0x031F},{12,0x0F02},{13,0xEF},{14,4},{15,0x10},{19,0x7F00}}; u8 i,k; u16 j; for (j=0;j<512;j+=256) { P8(0x402)=0; P8(0x403)=j>>8; P8(0x404)=0; P8(0x405)=0; } for (i=0;i<12;i++) { reg(R[i][0],R[i][1]);
#ifdef SGX
	figs(R[i][0],R[i][1]);
#endif
	}
	P8(0x400)=4; P8(0x801)=0xFF; P8(0x809)=0; for (i=0;i<6;i++) { P8(0x800)=i; P8(0x804)=0x40; P8(0x804)=0; for (k=0;k<32;k++) P8(0x806)=16; P8(0x807)=0; P8(0x805)=0xFF; P8(0x802)=0; P8(0x803)=1; P8(0x804)=0; }
	reg(5,8); P8(0xC00)=15; P8(0xC01)=1; EI; check=2166136261u;
#ifdef CD
	disc_in();
#endif
	if (PART<0) { u16 t0=tick;
#ifndef CD
	begin(&scenes[0],0);
#endif
	music(0); on(0); for (j=0;j<scenes[0].steps;j++) { run_(); ready=1; while (ready); } while (tick-t0<240); }
	{ u16 t1=tick; for (i=0;i<4;i++) if (PART<0) scene(i); else { scene(PART); i=0; } total=tick-t1; }
	{ const Scene* s=&scenes[5]; begin(s,0); /* the numbers, on top of the page: first their colours, then their tiles */
		P8(0x402)=0xE1; P8(0x403)=0; P8(0x404)=GOLD&255; P8(0x405)=GOLD>>8; P8(0x402)=0xF1; P8(0x403)=0; P8(0x404)=BONE&255; P8(0x405)=BONE>>8; P8(0x402)=0xE0; }
	digits(); for (i=0;i<4;i++) { number(15,8+i*2,(u32)STEPS*600/res[i].ticks,4,1,14); number(24,8+i*2,res[i].low,2,0,15); }
	number(15,18,((u32)total*1000+2991)/5983,5,1,15); number(14,20,((u32)total*10000+2991)/5983,5,0,14); { u32 c=check; for (i=0;i<8;i++) { digit(24-i,22,(u8)c&15,15); c>>=4; } }
	music(5); on(0); for (j=0;j<scenes[5].steps;j++) { run_(); ready=1; while (ready); } for (;;); }
