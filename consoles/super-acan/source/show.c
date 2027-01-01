/* show.c : the PurMark show for any console: four scenes of 600 steps, 60 a second wanted, each in a slot of 10.5 seconds, then the result page. Made for small 8 bit consoles too: no division in the scenes, no large numbers.
   The console's own part (console_NAME.c) shows tiles, map and colours; the pictures come from film.bin, made by make.py. Everything that moves by the game's rules is in logic.h, and the check number comes from it. */
typedef unsigned char u8; typedef signed char s8; typedef unsigned short u16; typedef short s16; typedef unsigned long u32_;
#if defined(__SDCC)||defined(__WATCOMC__)
#define __attribute__(x)
#endif
#define ZP
#define NB 10
#include "data.h"
#include "logic.h"
#ifndef DARK_TICKS
#define DARK_TICKS 29 /* how long a scene stays dark while its first picture is loaded */
#endif
#ifndef SPEED_N
#define SPEED_N "4193" /* 100 x the seconds of the four scenes, in this console's own time */
#endif
#ifndef SPEED_LINE
#define SPEED_LINE "SPEED % = " SPEED_N "/SEC"
#endif
#ifndef NOLOGIC
#define NOLOGIC 0
#endif
#ifndef PART
#define PART -1 /* -DPART=0 to 3 repeats one scene without an end */
#endif
/* what check.py reads: PMRK, 1, where the game is (0 to 5, 9: the end), check number, pictures a second x 10 of the four scenes, lowest of each. The console's part may give it a place with REPORT */
#ifndef REPORT
#define REPORT
#endif
REPORT volatile u8 report[23];
/* ---- the console's own part ---- */
extern volatile u16 ticks;                  /* counts pictures of the display, by interrupt */
void con_start(void);                       /* everything on, screen dark, interrupt on */
void con_screen(u8 on);                     /* dark or not. Dark: tiles may be sent at full speed */
void con_colors(const u8* p);               /* PAL_BYTES bytes */
void con_wait(void);                        /* until the next pause between two pictures begins */
void con_music(void);                       /* the song from the start */
const u8* con_film(unsigned long at);       /* makes this place of film.bin readable and gives its address */
const u8* con_next_bank(void);              /* the film goes on in the next bank */
void con_tiles(u16 slot,const u8* d,u8 n);  /* n tiles to the picture memory, also while the picture is being shown */
void con_map(u16 cell,const u8* d,u8 n);    /* n map entries from this place on (row*STRIDE+column, never over the end of a row), right after con_wait */
void con_sparks(void);                      /* life[i], xh[i] 0-159, yh[i] 0-215: the ten sparks as sprites, right after con_wait */
#include CONSOLE_C
static const u8* fp; u8 turn_,most_; /* 1: the tiles of the next picture are there, its map may be sent */
#ifdef FAST_TILES /* the console's own part does it: sends about "most" tiles (0: all) from fp on, sets turn_ when the 4 comes */
const u8* con_film_tiles(const u8* p);
static void film_tiles(u8 most) { if (!turn_) { most_=most?most:255; fp=con_film_tiles(fp); while (!most&&!turn_) { most_=255; fp=con_film_tiles(fp); } } }
#else
static void film_tiles(u8 most) { u8 n,op; u16 at; while (!turn_) { op=fp[0]; if (op==1) { n=fp[1]; at=fp[2]|(u16)fp[3]<<8; con_tiles(at,fp+4,n); fp+=4+(u16)n*TILE_BYTES; if (most) { if (most<=n) return; most-=n; } } else if (op==3) fp=con_next_bank(); else { fp+=2; turn_=1; } } }
#endif
#ifdef FAST_MAP /* the console's own part does it: from fp to behind the 0, gives the new fp */
const u8* con_film_map(const u8* p);
static void film_map(void) { fp=con_film_map(fp); turn_=0; }
#else
static void film_map(void) { u8 n,op; u16 at; for (;;) { op=fp[0]; if (op==2) { n=fp[1]; at=fp[2]|(u16)fp[3]<<8; con_map(at,fp+4,n); at=(u16)n*(MAP_BYTES?MAP_BYTES:1); fp+=4+at+(at&1); } else if (op==3) fp=con_next_bank(); else { fp+=2; turn_=0; return; } } }
#endif
static void page(u8 k) { con_wait(); con_screen(0); con_colors(palettes[k]); fp=con_film(film_at[k]); turn_=0; film_tiles(0); film_map(); }
static u16 now(void) { u16 a; do a=ticks; while (a!=ticks); return a; }
static u16 fps[4],all; static u8 low[4];
static void put16(u8 i,u16 v) { report[i]=v>>8; report[i+1]=(u8)v; }
static void state(u8 s) { report[5]=s; put16(6,ch); put16(8,ck); }
static void scene(u8 k) { u16 start=now(),last,from,t; u8 i=0,each=film_every[k],left=each,worst=255; page(k); logic_start(k); while ((u16)(now()-start)<DARK_TICKS) ; con_wait(); con_screen(1); from=last=now(); state(k+1);
	while (step<600||PART>=0) { if (step==600) { page(k); logic_start(k); con_screen(1); } if (!NOLOGIC) logic(); else step++; if (--left==0) { left=each; if (step<600) { film_tiles(0); con_wait(); film_map(); } else con_wait(); } else { if (left!=each-1||each<3) film_tiles(TILES_A_TICK+(each>2?TILES_A_TICK/(each-1):0)); /* the step after a new map has enough to do */ con_wait(); }
		if (SPARKS) con_sparks();
		if (++i==60) { u8 f; t=now(); last=t-last; f=last==60?60:last>255?(u8)(3600/last):(u8)((3600+(last>>1))/last); if (f<worst) worst=f; last=t; i=0; } }
	t=now()-from; fps[k]=(u16)(360000ul/t); low[k]=worst; all+=t; while ((u16)(now()-start)<630) ; }
/* ---- words of the result page. The map entry of a letter is LETTER0 and its number; bitmaps get the letters' own dots */
static void text(u8 x,u8 y,const char* s) { u16 at=(u16)(TEXT_Y+y)*STRIDE+TEXT_X+x; for (;*s;s++,at++) {
#ifdef LETTER0
		static u8 e[2]; u16 v=LETTER0+(u8)(*s-32); if (MAP_BYTES==1||!MAP_BIG_ENDIAN) { e[0]=(u8)v; e[1]=v>>8; } else { e[0]=v>>8; e[1]=(u8)v; } con_map(at,e,1);
#else
		con_tiles(at,glyphs+(u16)(u8)(*s-32)*TILE_BYTES,1);
#endif
	} }
static char* num(u16 v,u8 pt) { static char s[8]; u8 n=0,i=6; s[7]=0; do { if (pt&&n==1) s[i--]='.'; s[i--]='0'+(u8)(v%10); v/=10; n++; } while (v||(pt&&n<2)); while (n++<(pt?3:3)) s[i--]=' '; return s+i+1; }
static char* hex(u16 a,u16 b) { static char s[9]; u8 i,d; for (i=0;i<8;i++) { u16 v=i<4?a:b; d=(u8)(v>>((3-(i&3))*4))&15; s[i]=d<10?'0'+d:'A'-10+d; } s[8]=0; return s; }
int main(void) { u8 k,w=TEXT_W>=22; static const char* const nm[4]={"FLIGHT","RACE","CROWD","BATTLE"}; report[0]='P'; report[1]='M'; report[2]='R'; report[3]='K'; report[4]=1; ck=ch=0; all=0; con_start(); state(0);
	if (PART>=0) for (;;) scene(PART);
	page(4); con_music(); { u16 t=now(); con_screen(1); while ((u16)(now()-t)<240) ; }
	for (k=0;k<4;k++) scene(k);
#ifdef FILM_CHECK /* what the console read out of the film counts too */
	ch^=(u16)(FILM_CHECK>>16); ck+=(u16)FILM_CHECK;
#endif
	{ u8 i; for (i=0;i<NB;i++) life[i]=0; } if (SPARKS) { con_wait(); con_sparks(); }
#ifdef OWN_RESULTS /* all words are in the picture, the console's part writes only the numbers, at any place */
	page(5); for (k=0;k<4;k++) { con_text(R_FPS_X,con_row(k),GOLD_PAL,num(fps[k],1)); con_text(R_LOW_X,con_row(k),BONE_PAL,num(low[k],0)); put16(10+k*2,fps[k]); report[18+k]=low[k]; }
	con_text(CHECK_X,CHECK_Y,GOLD_PAL,hex(ch,ck)); con_text(VERDICT_X,VERDICT_Y,BONE_PAL,(u16)(EXPECT>>16)==ch&&(u16)EXPECT==ck?"AS IT SHOULD BE":"NOT AS IT SHOULD");
#elif defined(NOTE1) /* a page with a clear line between all lines of text, and what this version tests */
	page(5); text(0,0,"YOU HAVE BEEN MEASURED"); text(0,2,"SCENE  PICTURES LOWEST"); for (k=0;k<4;k++) { text(0,4+2*k,nm[k]); text(10,4+2*k,num(fps[k]/film_every[k],1)); text(17,4+2*k,num(low[k]/film_every[k],0)); /* pictures a second: none is left out, so a scene that runs late shows fewer */ put16(10+k*2,fps[k]); report[18+k]=low[k]; }
	text(0,12,SPEED_LINE); text(0,14,"SAME RUN CHECK"); text(15,14,hex(ch,ck)); text(0,16,(u16)(EXPECT>>16)==ch&&(u16)EXPECT==ck?"AS IT SHOULD BE":"NOT AS IT SHOULD"); text(0,18,NOTE1); text(0,20,NOTE2); text(0,22,NOTE3);
#elif defined(SPACED) /* small screens: a clear line between the lines of text */
	page(5); text(0,0,w?"YOU HAVE BEEN MEASURED":"YOU WERE MEASURED"); text(0,2,w?"SCENE  GAME FPS LOWEST":"SCENE   FPS  LOWEST"); for (k=0;k<4;k++) { text(0,4+2*k,nm[k]); text(w?10:8,4+2*k,num(fps[k],1)); text(w?17:14,4+2*k,num(low[k],0)); put16(10+k*2,fps[k]); report[18+k]=low[k]; }
	text(0,12,"SPEED % = " SPEED_N "/SEC"); text(0,14,w?"SAME RUN CHECK":"CHECK"); text(w?15:8,14,hex(ch,ck)); text(0,16,(u16)(EXPECT>>16)==ch&&(u16)EXPECT==ck?"AS IT SHOULD BE":"NOT AS IT SHOULD");
#ifdef SHIFT_PAGE
	con_shift();
#endif
#else
	page(5); if (w) text(0,0,"YOU HAVE BEEN MEASURED"); else text(0,0,"YOU WERE MEASURED"); text(0,2,w?"SCENE  GAME FPS LOWEST":"SCENE   FPS  LOWEST"); for (k=0;k<4;k++) { text(0,3+k,nm[k]); text(w?10:8,3+k,num(fps[k],1)); text(w?17:14,3+k,num(low[k],0)); put16(10+k*2,fps[k]); report[18+k]=low[k]; }
	text(0,8,"SPEED % = " SPEED_N "/SEC"); text(0,10,w?"SAME RUN CHECK":"CHECK"); text(w?15:8,10,hex(ch,ck)); text(0,11,(u16)(EXPECT>>16)==ch&&(u16)EXPECT==ck?"AS IT SHOULD BE":"NOT AS IT SHOULD");
#endif
	con_screen(1); state(9); for (;;) ; return 0; }
