/* show.c : the program of the LaserActive (NEC pack). The disc plays the show as a film; the program keeps the player in step with the screen, two fields a picture, runs the rules of the scenes (logic.h) by the film's own picture numbers, draws the bar, counts the pictures and writes the result page */
typedef unsigned char u8; typedef signed char s8; typedef unsigned short u16; typedef short s16;
#define P8(a) (*(volatile u8*)(a))
#define ZP __attribute__((section(".zp.bss")))
#define NB 10
#include "logic.h"
#include "chars.h"
#define VDC(n) P8(0x200+(n))
#define LD(n) P8(0x1920+(n)) /* to the player */
#define LDR(n) P8(0x1940+(n)) /* from it */
#define DI __asm__ volatile("sei":::"memory")
#define EI __asm__ volatile("cli":::"memory")
#ifndef EXPECT
#define EXPECT 0x7AB9E38Cul
#endif
#define TITLE 120
#define DARK 15
#define SCENE 300
#define PAGE (TITLE+4*(DARK+SCENE)+DARK)
#ifndef HDS
#define HDS 2
#endif
#ifndef SPIN
#define SPIN 160
#endif
#ifndef LINE
#define LINE 235 /* the line of the picture at which the interrupt comes */
#endif
void copy(const u8* from,u16 n);
volatile u8 report[23]; /* for tests: PMRK, 1, where it is, check number, pictures a second x 10, the fewest, field that is shown */
/* ---- the player. A picture of the disc has two fields and is on the screen for two sixtieths of a second; it may only change between those pairs. The player's memory for a picture is open for every second one of the console's pictures. The console is a little slower than the disc: about every 8 seconds one field is left out */
static volatile u16 tick,shown; static volatile u8 on; static ZP u16 have; static ZP u8 since,open_,early,bad;
static u16 number(void) { u8 h=LDR(0x17),l=LDR(0x18); return (u16)((h>>4)*10+(h&15))*100+(l>>4)*10+(l&15)-1; }
__attribute__((used,interrupt_norecurse)) void line_c(void) { u16 p; u8 i; if (on) { LD(12)=0x20; p=number(); bad=0; i=p==have&&since<2; /* closed: nothing changes any more */
		if (open_) { if (p!=have) { if (since>1&&p!=have+1) bad=1; have=p; shown=p<<1; since=0; } else { if (since>1) bad=1; else shown|=1; } }
		else { shown|=1; if (p==have+1) early++; else early=0; i=1; }
		since++; if (!open_||bad||early>=72) { if (open_||since<2) early=0; open_=1; } else open_=i;
		{ u8 n=SPIN; __asm__ volatile("1: dec %0\n bne 1b":"+a"(n)); } if (i) LD(12)=4; /* the second field: the player goes on to it only while its memory isn't held. Dark for the one line that nobody sees, so that no new picture comes in just now */
		{ u8 n=70; __asm__ volatile("1: dec %0\n bne 1b":"+a"(n)); } LD(12)=open_?0:0x20;
#ifdef TRACE
	if (tick<2048) P8(0x3400+tick)=(u8)(p&31)|open_<<7|bad<<6|(early>=72)<<5;
#endif
	} tick++; }
static u16 now(void) { u16 a; do a=shown; while (a!=shown); return a; }
static u16 ticks(void) { u16 a; do a=tick; while (a!=tick); return a; }
static void sync(void) { u8 a=(u8)tick; while ((u8)tick==a) ; }
/* ---- the picture chip: letters and the bar, in front of the film */
static void reg(u8 r,u16 v) { DI; VDC(0)=r; VDC(2)=(u8)v; VDC(3)=v>>8; EI; }
static void at(u16 a) { VDC(0)=0; VDC(2)=(u8)a; VDC(3)=a>>8; VDC(0)=2; }
static void cell_(u16 cell,u16 e) { DI; at(cell); VDC(2)=(u8)e; VDC(3)=e>>8; EI; }
#define T0 256 /* the first letter's tile */
/* y counts half rows: a line of letters can stand half in one row of squares and half in the next */
static void text(u8 x,u8 y,const char* s,u8 pal) { u16 a=(u16)(y>>1)*64+x,e; while (*s) { e=(u16)pal<<12|(T0+(u8)(*s++-32)); if (y&1) { cell_(a+64,e+256); e+=128; } cell_(a++,e); } }
static void color(u16 n,u8 r,u8 g,u8 b) { u16 v=(u16)(g>>5)<<6|(r>>5)<<3|b>>5; P8(0x402)=(u8)n; P8(0x403)=n>>8; P8(0x404)=(u8)v; P8(0x405)=v>>8; }
static void clear(void) { u16 a=0; do cell_(a,T0); while (++a<2048); }
#define BAR0 (T0+96) /* 0 to 8 columns full */
static void setup(void) { static const u16 R[][2]={{5,0},{6,0x40+LINE},{7,0},{8,0},{9,0x10},{10,(HDS<<8)|3},{11,0x042B},{12,0x1202},{13,0xEF},{14,3},{15,0},{19,0x7F00}}; u8 i,k; u16 c;
	for (i=0;i<12;i++) reg(R[i][0],R[i][1]); P8(0x400)=5;
	for (k=0;k<3;k++) for (c=0;c<96;c++) { at((T0+k*128+c)*16); for (i=0;i<8;i++) { VDC(2)=!k?chars[c][i]:k==1?(i<4?0:chars[c][i-4]):(i<4?chars[c][i+4]:0); VDC(3)=0; } for (i=0;i<8;i++) { VDC(2)=0; VDC(3)=0; } } /* whole, upper half, lower half */
	at(BAR0*16);
	for (k=0;k<9;k++) { u8 m=(u8)~(0xFF>>k); for (i=0;i<8;i++) { u8 in=i>3&&i<7; VDC(2)=in?m:0; VDC(3)=i>2?0xFF:0; } for (i=0;i<8;i++) { VDC(2)=0; VDC(3)=0; } }
	clear(); for (c=0;c<512;c++) color(c,0,0,0); color(1,0xF0,0xE4,0xC8); color(17,0xFF,0xD0,0x40); color(33,0xB8,0xA8,0xB0); color(49,0,0,0); color(50,0x20,0,0); color(51,0xFF,0xD0,0x40);
	LD(1)=0xC0; LD(13)=0xC0; LD(12)=4; LD(26)=0xFC; LD(27)=0xFC; LD(28)=0; LD(29)=0; LD(6)=6; LD(8)=0; LD(9)=0; LD(10)=1; LD(2)=0x25; /* the film behind everything, its sound, look for picture 1 and play */
	for (i=0;i<6;i++) { P8(0x800)=i; P8(0x804)=0; } P8(0x801)=0; }
static u16 fps[4]; static u8 low[4];
static void put16(u8 i,u16 v) { report[i]=v>>8; report[i+1]=(u8)v; }
static void state(u8 s) { report[5]=s; put16(6,ch); put16(8,ck); }
static void mix(u16 v) { ch=(u16)(ch<<3|ch>>13)^v; ck+=ch; }
#ifndef BARX
#define BARX 34
#endif
#define BARN 8
static u8 cells[BARN],col; static u16 bar_;
static void bar_new(void) { u8 i; col=0; bar_=0; for (i=0;i<BARN;i++) cell_(64+BARX+i,3u<<12|BAR0); }
static void bar_step(void) { bar_+=BARN*8; if (bar_>=600) { bar_-=600; col++; cell_(64+BARX+((col-1)>>3),3u<<12|(BAR0+((col-1)&7)+1)); } }
static void scene(u8 k) { u16 first=(u16)(TITLE+DARK+k*(DARK+SCENE))<<1,s,last=0xFFFF,t0,n=0,seen=0,sum=0; u8 a,part_=0,c=0,worst=255;
	logic_start(k); while (now()+4<first) ; bar_new(); while (now()<first) ; state(k+1); reg(5,0x84); t0=ticks();
	while (step<600) { a=(u8)tick; s=now()-first; if (s!=last) { seen++; part_++; last=s; } if (++c==60) { if (part_<worst) worst=part_; part_=0; c=0; }
		while (step<=s&&step<600) { logic(); bar_step(); if (step==150||step==300||step==450||step==600) sum+=(now()>>1)-(first>>1); } /* where the disc is after each quarter */
		n++; if (step<600) while ((u8)tick==a) ; }
	sync(); reg(5,4); t0=n; fps[k]=(u16)((unsigned long)seen*600/t0); low[k]=worst; mix(sum); }
static char* num(u16 v,u8 pt) { static char s[8]; u8 n=0,i=6; s[7]=0; do { if (pt&&n==1) s[i--]='.'; s[i--]='0'+(u8)(v%10); v/=10; n++; } while (v||(pt&&n<2)); while (n++<3) s[i--]=' '; return s+i+1; }
static char* hex(u16 a,u16 b) { static char s[9]; u8 i,d; for (i=0;i<8;i++) { u16 v=i<4?a:b; d=(u8)(v>>((3-(i&3))*4))&15; s[i]=d<10?'0'+d:'A'-10+d; } s[8]=0; return s; }
#define X 10
#define Y 6
static void results(void) { static const char* const nm[4]={"FLIGHT","RACE","CROWD","BATTLE"}; u8 k; clear(); text(X,Y+2,"YOU HAVE BEEN MEASURED",0); text(X,Y+6,"SCENE  PICTURES LOWEST",2);
	for (k=0;k<4;k++) { text(X,Y+10+3*k,nm[k],0); text(X+10,Y+10+3*k,num(fps[k],1),1); text(X+18,Y+10+3*k,num(low[k],0),1); put16(10+k*2,fps[k]); report[18+k]=low[k]; }
	text(X,Y+24,"FULL SPEED: 42 SECONDS",1); text(X,Y+28,"TAKE THE TIME: FROM",0); text(X,Y+31,"FLIGHT TO THIS PAGE.",0); text(X,Y+35,"RUN CHECK",0); text(X+10,Y+35,hex(ch,ck),1); text(X,Y+38,(u16)(EXPECT>>16)==ch&&(u16)EXPECT==ck?"AS IT SHOULD BE":"NOT AS IT SHOULD",0); text(X,Y+42,"VERSION 2",2); }
int main(void) { u8 k;
#ifdef LATE /* for tests: another moment to begin */
	{ u16 w=LATE; while (w--) __asm__ volatile("nop":::"memory"); }
#endif
	report[0]='P'; report[1]='M'; report[2]='R'; report[3]='K'; report[4]=1; ck=ch=0; setup(); state(0); reg(5,4); EI;
	do sync(); while (number()>=20); sync(); have=number(); shown=have<<1; since=0; open_=1; LD(12)=0; DI; on=1; EI;
	for (k=0;k<4;k++) scene(k);
	results(); while (now()<(u16)(PAGE<<1)) ; reg(5,0x84); state(9); while (now()<(u16)((PAGE+20)<<1)) ; on=0; LD(12)=0; LD(3)=0x20; for (;;) ; return 0; }
