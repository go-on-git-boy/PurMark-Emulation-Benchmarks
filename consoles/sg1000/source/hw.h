/* hw.h : the console's own part, in C. start.s has the beginning and the interrupt */
__sfr __at 0xBF VC; __sfr __at 0xBE VD; __sfr __at 0x7F PSG;
#define DI __asm__("di")
#define EI __asm__("ei")
volatile u16 tick,shown_; volatile u8 ready; u8 every,song,bang,first_; u8* lp; static u8 sc,nt,r1,bs,bs_now; u8 ns,ocol; s16 ox,oy; __at(0xC300) u8 sat[128]; __at(0xC2C0) u8 hh[32]; __at(0xC2E0) u8 ss[32]; u8 w_t,w_add,w_bg,w_full;
#define HHSS
/* the lines of FLIGHT and RACE and the places of BATTLE's things share their memory: 1 KB is all there is */
#define B_MAX (N_ROBOTS+N_SPARKS)
static union { struct { u8 b[LH],r[LH]; } l; struct { s16 x[B_MAX],y[B_MAX],d[B_MAX]; u8 z[B_MAX]; } t; } both;
#define band both.l.b
#define rx_ both.l.r
#define bx both.t.x
#define by both.t.y
#define dl both.t.d
#define dz_ both.t.z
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
static void load_(u16 from,u16 n,u16 to) { const u8* p=(const u8*)from; while (n) { u8 k=n>32?32:(u8)n; DI; addr(to); otir16(p,k); EI; p+=k; to+=k; n-=k; } }
#define load(...) load_(__VA_ARGS__)
void put(u8 x,u8 y,u8 t) { u16 a=0x1800+((u16)y<<5)+x; DI; addr(a); VD=t; EI; DI; addr(a+0x400); VD=t; EI; }
#define put_ent(x,y,e) put(x,y,(u8)(e))
static void clear(void) { u8 i,k; for (k=0;k<64;k++) { DI; addr(0x1800+((u16)k<<5)); for (i=0;i<32;i++) VD=k==24?0xD0:0; EI; } }
void obj_begin(void) { ns=0; lp=band; }
static void off(void) { r1=0xA2; nt=0; bs=1; bs_now=255; obj_begin(); sat[0]=0xD0; DI; reg(1,0xA2); reg(2,6); EI; ready=1; every=1; while (ready); }
/* a picture in front: its small ones, 16 by 16 in one colour, go to the list if they are on the screen */
#define MAXX 255
#define MAXY 192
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
	ld a,(hl)
	ld (_ocol),a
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
	dec d
	inc hl
	push hl
	ld a,(_ns)
	cp #32
	jr nc,9$
	ld c,(hl)
	add a,a
	add a,a
	ld l,a
	ld h,#0xC3
	ld (hl),d
	inc l
	ld (hl),e
	inc l
	ld a,c
	add a,a
	add a,a
	ld (hl),a
	inc l
	ld a,(_ocol)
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
/* the land: the colours of its squares, a new stripe is a new colour. Everything is written while the picture is shown */
static const u8 COLA[2][4]={{0xC2,0xC3,0,0},{0xE2,0xE3,0xFE,0xEE}}; /* first and second stripe: ground, line */
static void land_colours(void) { const u8 *r,*b=band; u8 k,j,v,n; u8 a8[8],b8[8]; const u8* c=COLA[sc]; u16 at; r=sc?runs1+(u8)(bs*(LH/8*3)):runs0;
	for (k=0;k<LH/8;k++,r+=3) { for (j=0;j<8;j++) { v=*b++?1:0; if (k*8+j<FARL) { a8[j]=sc?0xEA:0xCA; b8[j]=0xEE; } else { a8[j]=c[v]; b8[j]=c[2+v]; } } at=(k<4?0x2800:0x3000)+((u16)r[0]<<3); for (n=r[1];n;n--,at+=8) { DI; addr(at); otir16(a8,8); EI; } for (n=r[2];n;n--,at+=8) { DI; addr(at); otir16(b8,8); EI; } } }
void scene_load(u8 n) { off(); sc=n; clear();
	if (n==0) { load(P0_0,0); load(P0_1,0x800); load(P0_2,0x1000); load(C0_0,0x2000); load(C0_1,0x2800); load(C0_2,0x3000); load(NAMES0,0x1800); load(LANDN0,0x1800+LAND*4); load(FG0,0x3800); }
	else if (n==1) { load(P1_0,0); load(P1_1,0x800); load(P1_2,0x1000); load(C1_0,0x2000); load(C1_1,0x2800); load(C1_2,0x3000); load(NAMES1,0x1800); load(FG1,0x3800); }
	else if (n==2) { load(P2_0,0); load(P2_1,0x800); load(P2_2,0x1000); load(C2_0,0x2000); load(C2_1,0x2800); load(C2_2,0x3000); load(NAMES2,0x1800); load(FG2,0x3800); }
	else { u8 k; for (k=0;k<3;k++) { load(P3_0,(u16)k<<11); load(C3_0,0x2000+((u16)k<<11)); } load(FG3,0x3800); } }
void scene_on(void) { DI; reg(1,0xE2); EI; }
void page(void) { u8 k; off(); sc=9; clear(); for (k=0;k<3;k++) { load(PAGEP,(u16)k<<11); load(PAGEC,0x2000+((u16)k<<11)); } }
void page_show(void) { scene_on(); }
/* the maze: a row of squares at a time, straight to the screen that isn't shown */
static void wall_line(void) __naked { __asm
	ld hl,#0xC2C0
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
	set 5,l
	cp #8
	jr nc,2$
	add a,c
	jr 3$
2$:	ld a,d
3$:	add a,(hl)
	res 5,l
	out (0xBE),a
	inc l
	nop
	djnz 1$
	ret
5$:	ld a,(_w_bg)
	out (0xBE),a
	inc l
	nop
	djnz 1$
	ret
	__endasm; }
static void draw_walls_(void) { u8 r,k; for (r=0;r<H/8-1;r++) { u16 a=(nt?0x1800:0x1C00)+((u16)r<<5); if (r<(H/8-1)/2) { k=(H/8-1)/2-1-r; w_bg=WALLBASE; w_add=WALLBASE+WALL_T+1; } else { k=r-(H/8-1)/2; w_bg=WALLBASE+FLOOR_T+((k+1)>>2); w_add=WALLBASE+WALL_T+8; } w_t=k<<3; w_full=WALLBASE+WALL_T+(r&1); DI; addr(a); wall_line(); EI; } }
#define draw_walls draw_walls_
static u16 mul8(u8 a,u8 b) __sdcccall(1) __naked { (void)a; (void)b; __asm
	ld c,l
	ld b,#0
	ld l,b
	ld h,a
	add hl,hl
	jr nc,1$
	add hl,bc
1$:	add hl,hl
	jr nc,2$
	add hl,bc
2$:	add hl,hl
	jr nc,3$
	add hl,bc
3$:	add hl,hl
	jr nc,4$
	add hl,bc
4$:	add hl,hl
	jr nc,5$
	add hl,bc
5$:	add hl,hl
	jr nc,6$
	add hl,bc
6$:	add hl,hl
	jr nc,7$
	add hl,bc
7$:	add hl,hl
	jr nc,8$
	add hl,bc
8$:	ex de,hl
	ret
	__endasm; }
#define mul8 mul8
static const u8 stat_[17]={0,1,2,3,4,5,6,7,8,9,10,11,12,13,14,15,16};
#define stat0 stat_
#define stat1 stat_
#define stat2 stat_
#define stat3 stat_
static void tone(u8 ch,u8 n,u8 v); static void noise(u8 v);
#include "cells.h"
void present(void) { if (ns<32) sat[ns<<2]=0xD0; if (sc==3) nt^=1; ready=1; while (ready); if (sc<2) land_colours(); if (sc==1&&bs!=bs_now) { bs_now=bs; { static const u16 L[2]={LANDN1}; load_(L[0]+(u16)bs*(LH*4),LH*4,0x1800+LAND*4); } } }
static void tone(u8 ch,u8 n,u8 v) { u16 p=period[n]; ch<<=5; if (n&&v) { PSG=0x80|ch|((u8)p&15); PSG=(u8)(p>>4)&63; PSG=0x90|ch|(15-v); } else PSG=0x9F|ch; }
static void noise(u8 v) { PSG=0xE5; PSG=0xF0|(v>15?0:15-v); }
/* 60 times a second, at the end of the picture */
void vblank(void) { tick++; if (ready&&(u16)(tick-shown_)>=every) { shown_=tick; addr(0x1B00); otir16(sat,128); if (ba) { u16 a=0x1800+((u16)(H/8-1)<<5)+ba; addr(a); VD=bt; addr(a+0x400); VD=bt; ba=0; } reg(2,nt?7:6); ready=0; } music(); }
void setup(void) { u8 i; static const u8 R[8]={0x02,0xA2,0x06,0xFF,0x03,0x36,0x07,0x01}; for (i=0;i<8;i++) reg(i,R[i]); }
