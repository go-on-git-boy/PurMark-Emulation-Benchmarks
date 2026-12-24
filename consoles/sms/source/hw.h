/* hw.h : the console's own part, in C. start.s has the beginning and the interrupts */
__sfr __at 0xBF VC; __sfr __at 0xBE VD; __sfr __at 0x7F PSG;
#define DI __asm__("di")
#define EI __asm__("ei")
#define BANKREG (*(volatile u8*)0xFFFF)
volatile u16 tick,shown_; volatile u8 ready; u8 every,song,bang,first_; u8* lp; 
static u8 lines[2][200]; static u8 back; u8* line_now; u8 line_first; u8 counter; static u8 nt; __at(0xDE00) u8 sy[64]; __at(0xDE80) u8 sxn[128]; u8 ns; s16 ox,oy; static u8 r1; static u8 sc;
static void reg(u8 r,u8 v) { VC=v; VC=0x80|r; }
static void addr(u16 a) { VC=(u8)a; VC=(u8)(a>>8)|0x40; }
void otir16_(u8 n,const u8* from) __sdcccall(1) __naked { (void)from; (void)n; __asm
	ex de,hl
	ld b,a
	ld c,#0xBE
1$:	outi
	jr nz,1$
	ret
	__endasm; }
#define otir16(p,n) otir16_(n,p)
static void load_(u8 bank,u16 at,u16 n,u16 to) { const u8* p=(const u8*)(0x8000+at); BANKREG=bank+2; while (n) { u8 k=n>32?32:(u8)n; DI; addr(to); otir16(p,k); EI; p+=k; to+=k; n-=k; } }
#ifdef GG
#define PALN 32
#else
#define PALN 16
#endif
static void palette(u8 where,u8 bank,u16 at,u16 n) { u8 i; const u8* p=(const u8*)(0x8000+at); (void)n; BANKREG=bank+2; DI; VC=where; VC=0xC0; for (i=0;i<PALN;i++) VD=*p++; EI; }
void put_ent(u8 x,u8 y,u16 e) { u16 a=0x3000+(((u16)(y+CY)<<5)+x+CX)*2; DI; addr(a); VD=(u8)e; VD=e>>8; addr(a+0x800); VD=(u8)e; VD=e>>8; EI; }
void put(u8 x,u8 y,u8 t) { put_ent(x,y,t); }
static void clear(void) { u8 i,k; for (k=0;k<64;k++) { DI; addr(0x3000+((u16)k<<6)); for (i=0;i<64;i++) VD=0; EI; } }
void obj_begin(void) { ns=0; lp=lines[back]; }
static void off(void) { u8 i; r1=0xA2; line_first=0; counter=0xFF; DI; reg(1,0xA2); EI; ns=0; obj_begin(); lines[back][0]=0; lines[back][1]=0xFD; for (i=0;i<200;i+=2) { lines[0][i]=lines[1][i]=0; lines[0][i+1]=lines[1][i+1]=0xFD; } ready=1; every=1; while (ready); }
/* a picture in front: its small ones, 8 by 16, go to the list if they are on the screen */
#ifdef GG
#define ADDX 48
#define ADDY 23
#define MAXX 160
#define MAXY 144
#else
#define ADDX 0
#define ADDY 255
#define MAXX 255
#define MAXY 192
#endif
#define STR_(x) #x
static void obj_(u8 id,u8 flip) __sdcccall(1) __naked { (void)id; (void)flip; __asm
	ld c,a
	ld a,l
	or a
	ld hl,#_objo
	jr z,1$
	ld hl,#_objm
1$:	ld b,#0
	add hl,bc
	add hl,bc
	ld e,(hl)
	inc hl
	ld d,(hl)
	ld hl,#_objl
	add hl,de
	ld b,(hl)
	inc hl
	inc hl
	inc hl
2$:	ld a,(_ox)
	add a,(hl)
	ld e,a
	ld a,(_ox+1)
	adc a,#0
	jr nz,8$
	ld a,e
	cp #MAXX
	jr nc,8$
	inc hl
	ld a,(_oy)
	add a,(hl)
	ld d,a
	ld a,(_oy+1)
	adc a,#0
	jr nz,7$
	ld a,d
	cp #MAXY
	jr nc,7$
	add a,#ADDY
	ld d,a
	inc hl
	push hl
	ld a,(_ns)
	cp #64
	jr nc,9$
	ld c,(hl)
	ld h,#0xDE
	ld l,a
	ld (hl),d
	add a,a
	set 7,a
	ld l,a
	ld a,e
	add a,#ADDX
	ld (hl),a
	inc l
	ld a,c
	add a,a
	ld (hl),a
	ld hl,#_ns
	inc (hl)
	pop hl
	inc hl
	djnz 2$
	ret
8$:	inc hl
7$:	inc hl
	inc hl
	djnz 2$
	ret
9$:	pop hl
	ret
	__endasm; }
#define obj(id,x,y,f) (ox=(x),oy=(y),obj_(id,f))
void fill_(u8 n,u8 x) { if (lp==lines[back]) { lp[0]=x; lp+=n; return; } /* above the first interrupt of the lines one value holds */ n>>=1; do { *lp++=x; *lp++=0xFD; } while (--n); }
static void map_(u8 bank,u16 at,u16 n,u16 base,u8 row) { const u8* p=(const u8*)(0x8000+at); BANKREG=bank+2; row+=CY; while (n) { DI; addr(base+((u16)row<<6)+CX*2); otir16(p,64-CX*2); if (CX) { addr(base+((u16)row<<6)); otir16(p+64-CX*2,CX*2); } EI; p+=64; row++; n-=64; } }
#define load(...) load_(__VA_ARGS__)
#define map(...) map_(__VA_ARGS__)
#define pal_(...) palette(__VA_ARGS__)
#define LOAD(n) load(BG##n,0); load(FG##n,0x2000); pal_(PALN,PALF##n); pal_(0,PALB##n);
void scene_load(u8 n) { sc=n; off(); clear(); nt=0;
	if (n==0) { LOAD(0) map(MAPA0,0x3000,0); map(MAPB0,0x3800,LAND/8); } else if (n==1) { LOAD(1) map(MAPA1,0x3000,0); map(MAPB1,0x3800,LAND/8); } else if (n==2) { LOAD(2) map(MAPA2,0x3000,0); } else { LOAD(3) } }
void scene_on(void) { DI; reg(1,0xE2); EI; }
void page(void) { off(); clear(); load(PAGE,0); pal_(0,PALP); pal_(PALN,PALP); }
void page_show(void) { scene_on(); }
/* the maze: a row of squares at a time, straight to the screen that isn't shown */
#define HHSS
__at(0xDD00) u8 hh[32]; __at(0xDD80) u8 ss[32]; u8 w_t,w_add,w_bg,w_full; /* points nearer to the middle than this row, first squares of the edges, of nothing, of whole ones */
static void wall_line(void) __naked { __asm
	ld hl,#0xDD00
	ld b,#NC_
	ld a,(_w_add)
	ld c,a
	ld a,(_w_full)
	ld d,a
	ld a,(_w_t)
	ld e,a
1$:	ld a,(hl)		; how high the wall is here, in points from the middle
	sub e
	jr c,5$
	jr z,5$
	set 7,l
	cp #8
	jr nc,2$
	add a,c
	jr 3$
2$:	ld a,d
3$:	add a,(hl)
	res 7,l
	out (0xBE),a
	inc l
	xor a
	nop
	out (0xBE),a
	djnz 1$
	ret
5$:	ld a,(_w_bg)
	out (0xBE),a
	inc l
	xor a
	nop
	out (0xBE),a
	djnz 1$
	ret
	__endasm; }
static void draw_walls_(void) { u8 r,k; for (r=0;r<H/8-1;r++) { u16 a=(nt?0x3000:0x3800)+((u16)(r+CY)<<6)+CX*2; if (r<(H/8-1)/2) { k=(H/8-1)/2-1-r; w_bg=WALLBASE; w_add=WALLBASE+WALL_T+1; } else { k=r-(H/8-1)/2; w_bg=WALLBASE+FLOOR_T+((k+1)>>2); w_add=WALLBASE+WALL_T+8; } w_t=k<<3; w_full=WALLBASE+WALL_T+(r&1); DI; addr(a); wall_line(); EI; } }
#define draw_walls draw_walls_
/* a*b = the quarter of the square of a+b less that of a-b; the table lies at a fixed place, low bytes and then high bytes (gen.py) */
static const __at(0x7800) u8 squares_[1024]=SQUARES;
static u16 mul8(u8 a,u8 b) __sdcccall(1) __naked { (void)a; (void)b; __asm
	ld c,a
	sub l
	jr nc,1$
	neg
1$:	ld b,a
	ld a,c
	add a,l
	ld l,a
	ld h,#0x78
	jr nc,2$
	inc h
2$:	ld e,(hl)
	inc h
	inc h
	ld d,(hl)
	ld l,b
	ld h,#0x78
	ld a,e
	sub (hl)
	ld e,a
	inc h
	inc h
	ld a,d
	sbc a,(hl)
	ld d,a
	ret
	__endasm; }
#define mul8 mul8
static void tone(u8 ch,u8 n,u8 v); static void noise(u8 v);
#include "cells.h"
void present(void) { if (ns<64) sy[ns]=0xD0; if (sc==3) { nt^=1; lines[back][1]=nt?0xFF:0xFD; line_first=0; counter=0xFF; } else { line_first=(sc==2?BAND1:LAND); counter=((line_first+CY*8)>>1)-1; } ready=1; while (ready); }
static void tone(u8 ch,u8 n,u8 v) { u16 p=period[n]; ch<<=5; if (n&&v) { PSG=0x80|ch|((u8)p&15); PSG=(u8)(p>>4)&63; PSG=0x90|ch|(15-v); } else PSG=0x9F|ch; }
static void noise(u8 v) { PSG=0xE5; PSG=0xF0|(v>15?0:15-v); }
/* 60 times a second, at the end of the picture */
void vblank(void) { u8* l; tick++; if (ready&&(u16)(tick-shown_)>=every) { shown_=tick; addr(0x3F00); otir16(sy,64); addr(0x3F80); otir16(sxn,128); if (ba) { u16 e=STAT[sc][bt],a=0x3000+(((u16)(H/8-1+CY)<<5)+ba+CX)*2; addr(a); VD=(u8)e; VD=e>>8; addr(a+0x800); VD=(u8)e; VD=e>>8; ba=0; } line_now=lines[back]; back^=1; ready=0; }
	l=line_now; reg(8,l[0]); reg(2,l[1]); reg(10,counter); music(); }
void setup(void) { u8 i; static const u8 R[11]={0x36,0xA2,0xFD,0xFF,0xFF,0xFF,0xFF,0x00,0,0,0xFF}; for (i=0;i<11;i++) reg(i,R[i]); line_now=lines[0]; }
