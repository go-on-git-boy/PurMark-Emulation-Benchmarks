/* plat.c : picture, time and sound of the Multi 8. The picture memory (blue, red, green, letters) lies behind 8000 to BFFF; the program itself stays above C000 */
#include "plat.h"
__sfr __at 0x18 SOUNDREG; __sfr __at 0x19 SOUND; __sfr __at 0x1C CRTREG; __sfr __at 0x1D CRT; __sfr __at 0x29 MODE; __sfr __at 0x2A BANK; __sfr __at 0x2B PORTS;
__sfr __at 0x30 P0; __sfr __at 0x31 P1; __sfr __at 0x32 P2; __sfr __at 0x33 P3; __sfr __at 0x34 P4; __sfr __at 0x35 P5; __sfr __at 0x36 P6; __sfr __at 0x37 P7;
#define BMP ((u8*)0x8000)
#define PLANES(c) (0x18|((c)^7))	/* which of the three colours a write goes to: 1 blue, 2 red, 4 green */
#define LETTERS 0x17
u16 tick; u8 old[SB*H],bank[H]; void copy_out(void); void wait(void);
static const u8 WORK[5]={T_FLIGHT-2,T_RACE-2,T_CROWD-2,T_BATTLE-2,0};
static u8 play,beat,scene;
static const u16 NOTE[8]={426,358,284,239,319,268,213,179};
u16 now(void) { wait(); return ++tick; }
static void reg(u8 r,u8 v) { SOUNDREG=r; SOUND=v; }
/* bands of blocks and their colours */
static const u8 LOOK[5][9]={ {24,7,32,4,0,0,0,0,0},{18,5,38,4,0,0,0,0,0},{24,5,11,4,21,6,0,0,0},{22,3,12,7,22,6,0,0,0},{0} };
void look(u8 k) { const u8* q=LOOK[k]; u8 y=0,n,c; u8* p; scene=k; memset(old,0,sizeof old); while ((n=*q++)) { c=PLANES(*q++); while (n--) bank[y++]=c; }
	BANK=PLANES(7); memset(BMP,0,16000); BANK=LETTERS; memset(BMP,32,2000); memset(BMP+2048,7,2000); if (k==4) { p=BMP+2048; for (n=0;n<160;++n) p[n+80]=6; } BANK=0; }
void show(void) { copy_out(); if (play) { u16 a=NOTE[(beat>>2^beat<<1)&7]; ++beat; reg(0,(u8)a); reg(1,a>>8); reg(8,12); } tick+=WORK[scene]; }	/* a new note after every picture */
void song(u8 on) { play=on; beat=0; }
void hush(void) { play=0; reg(8,0); }
void type(u8 x,u8 y,const char* t) { u8* p=BMP+(u16)(y+(scene==4))*80+(x+(scene==4?3:4))*2; BANK=LETTERS; while (*t) { *p=*t++; p+=2; } BANK=0; }
void gauge(u8 a) { u8 y; u8* p=BMP+(23*8+1)*80+40+a*2; if (a>15) return; BANK=PLANES(7); for (y=0;y<6;++y) { p[0]=255; p[1]=255; p+=80; } BANK=0; }
static const u8 SET[12]={113,80,88,0x38,32,6,25,28,0,7,0x20,0};
void setup(void) { u8 i; PORTS=0x90; MODE=0; BANK=0; for (i=0;i<12;++i) { CRTREG=i; CRT=SET[i]; } CRTREG=12; CRT=0; CRTREG=13; CRT=0; P0=0; P1=1; P2=2; P3=3; P4=4; P5=5; P6=6; P7=7; reg(7,0x3E); reg(9,0); reg(10,0); hush(); }
