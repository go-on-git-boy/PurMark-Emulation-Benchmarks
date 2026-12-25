/* run.h : the course of a run and its pages, for every system but the DS. The system's file gives:
   ticks() (sixtieths of a second since the start), rest(until), shown(scene) (draws one picture of the game and waits for the display),
   text(x,y,size,words,colour) with letters of LW x LH points times size, pagebegin(), pageend(), hook_scene(scene). SW, SH: size of the page. */
static const char* const names[4]={"FLIGHT","RACE","CROWD","BATTLE"};
static int drawn[4],lowest[4]; static int textlen(const char* s) { int n=0; while (s[n]) n++; return n; }
static void hex(char* d,u32 v) { for (int i=0;i<8;i++) { int k=(int)(v>>(28-i*4))&15; d[i]=(char)(k<10?'0'+k:'A'+k-10); } d[8]=0; }
static void num(char* d,int v,int n) { d[n]=0; for (int i=n-1;i>=0;i--) { d[i]=(char)(v||i==n-1?'0'+v%10:' '); v/=10; } }
static void tenth(char* d,int v,int n) { num(d,v/10,n-2); d[n-2]='.'; d[n-1]=(char)('0'+v%10); d[n]=0; }
#ifndef EXPECT
#define EXPECT 0u
#endif
#ifndef PART
#define PART -1
#endif
#ifndef SMALL
#define SMALL 1
#endif
#ifndef PAUSE
#define PAUSE 28
#endif
#define WHITE 0xffffffffu
#define YELLOW 0xff30d8f8u
#define GRAY 0xffa09890u
#define GREEN 0xff80e080u
#ifdef MONO
#define PAPER 0xff000000u
#else
#define PAPER 0xff241812u
#endif
#ifdef W16
static void pagebegin(void) { u16 k=ink(PAPER); for (int i=0;i<W*H;i++) picture[i]=k; }
#endif
static void centre(int y,int size,const char* s,u32 c) { text((SW-textlen(s)*LW*size)/2,y,size,s,c); }
#ifndef RATE
#define RATE 6000
#endif
#ifndef LINE
#define LINE (LH*SMALL*3/2)
#endif
#ifdef NARROW
#include "narrow.h"
#else
static void title(void) { pagebegin(); int y=(SH-LH*BIG-LINE*7)/2; centre(y,BIG,NAME,WHITE); y+=LH*BIG+LINE/2; centre(y,SMALL,VERSION,GRAY); y+=LINE*2; centre(y,SMALL,"FOUR SCENES, 46 SECONDS. IT PLAYS",WHITE); y+=LINE; centre(y,SMALL,"BY ITSELF, ENDS ON THE RESULT PAGE.",WHITE); y+=LINE*3/2; 
#ifdef REALCLOCK /* the emulator gives the game the time of the real world */
	centre(y,SMALL,"REAL FPS: PICTURES IN ONE",YELLOW); y+=LINE; centre(y,SMALL,"SECOND OF REAL TIME.",YELLOW);
#else
	centre(y,SMALL,"TIME IT WITH A WATCH FROM",YELLOW); y+=LINE; centre(y,SMALL,"FLIGHT TO THE RESULT PAGE.",YELLOW);
#endif
	 pageend(); }
#define COLS 36
#ifdef REALCLOCK
#define FPSNAME "REAL FPS"
#else
#define FPSNAME "GAME FPS"
#endif
static void results(u32 tk) { char q[16]; pagebegin(); int c=LW*SMALL,x=(SW-COLS*c)/2,y=(SH-LH*BIG-LINE*12-LINE/2)/2; if (x<0) x=0; centre(y,BIG,NAME,WHITE); y+=LH*BIG+LINE/4; centre(y,SMALL,VERSION,GRAY); y+=LINE+LINE/4; text(x,y,SMALL,"SCENE",GRAY); text(x+12*c,y,SMALL,FPSNAME,GRAY); text(x+24*c,y,SMALL,"LOWEST",GRAY); y+=LINE;
	for (int i=0;i<4;i++) { text(x,y,SMALL,names[i],WHITE); tenth(q,drawn[i],5); text(x+13*c,y,SMALL,q,YELLOW); num(q,lowest[i],3); text(x+26*c,y,SMALL,q,WHITE); y+=LINE; }
	text(x,y,SMALL,"FULL SPEED SHOWS",GRAY); text(x+18*c,y,SMALL,FULL,GRAY); y+=LINE+LINE/4; int sec=(int)((tk*1000+RATE/2)/RATE); 
#ifdef REALCLOCK
	text(x,y,SMALL,"THE RUN TOOK",WHITE); tenth(q,sec,5); text(x+13*c,y,SMALL,q,YELLOW); text(x+19*c,y,SMALL,"SECONDS.",WHITE); y+=LINE; text(x,y,SMALL,"FULL SPEED TAKES 42 SECONDS.",WHITE); y+=LINE+LINE/4;
#else
	text(x,y,SMALL,"THE RUN TAKES",WHITE); tenth(q,sec,4); text(x+14*c,y,SMALL,q,YELLOW); text(x+19*c,y,SMALL,"SECONDS. MORE BY",WHITE); y+=LINE; text(x,y,SMALL,"YOUR WATCH: THE EMULATOR IS SLOWER.",WHITE); y+=LINE+LINE/4;
#endif
	text(x,y,SMALL,"SAME RUN CHECK",WHITE); hex(q,check); text(x+15*c,y,SMALL,q,YELLOW); if (EXPECT) text(x+25*c,y,SMALL,check==EXPECT?"IS RIGHT":"IS WRONG",check==EXPECT?GREEN:YELLOW); y+=LINE; if (EXPECT&&check!=EXPECT) { hex(q,EXPECT); text(x+15*c,y,SMALL,q,WHITE); } else text(x,y,SMALL,"FINISHED. THIS PAGE STAYS.",GRAY);
#ifdef TIME
	hook_time(x,y+LINE);
#endif
	pageend(); }
#endif
#ifndef STEPDONE
#define STEPDONE
#endif
#ifndef STEPS
#define STEPS 600
#endif
#ifndef CATCHUP
#define CATCHUP 4
#endif
static void run(int sc) { u32 t0=ticks(); begin(sc); hook_scene(sc); rest(t0+PAUSE); u32 t1=ticks(),last=t1; int n=0,sec=0,low=999,from=0,done=0; u32 secfrom=t1;
	while (done<STEPS) { u32 now=ticks(); int k=(int)(now-last); last=now; if (k<1) k=1; if (k>CATCHUP) k=CATCHUP; 
#ifdef PERPIC
		if (k<PERPIC) k=PERPIC; /* this console makes a picture for so many steps at best */
#endif
		while (k--&&done<STEPS) { tick(); tune(done); STEPDONE; done++; }
		shown(sc); n++; sec++; if (done-from>=60) { u32 t=ticks(); int f=(int)(sec*60/(t-secfrom?t-secfrom:1)); if (f<low) low=f; sec=0; from=done; secfrom=t; }
#if PART>=0
		if (done==STEPS) { u32 c=check; begin(sc); check=c; done=0; from=0; }
#endif
	}
	u32 t2=ticks(); drawn[sc]=(int)((u32)n*600/(t2-t1?t2-t1:1)); if (drawn[sc]>600) drawn[sc]=600; if (low>60) low=60; lowest[sc]=low; quiet(); rest(t1+602); }
static void whole(void) {
#if PART>=0
	for (;;) run(PART);
#endif
	u32 a=ticks(); for (int i=0;i<4;i++) run(i); results(ticks()-a); }
