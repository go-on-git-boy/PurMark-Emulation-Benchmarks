/* hw.h : the console's own part. A coarse picture of 56 by 46 points is put together two rows at a time and turned into the numbers of the squares that show it.
   Memory: BB00 what BATTLE and the lines need, BC00 the rest, BE00 the two rows and the list of things, stack at the top; the chip leaves all of it free as long as it takes the squares out of the cartridge */
__sfr __at 0xF8 S0; __sfr __at 0xF9 S1; __sfr __at 0xFA S2; __sfr __at 0xFB SC_; __sfr __at 0xFC IRQS; __sfr __at 0xFF VIDEO;
#define DI __asm__("di")
#define EI __asm__("ei")
volatile u16 tick,shown_; u8 every,song,bang,first_; static u8 sc,nl;
#define HHSS
static __at(0xBB00) union { struct { u8 r[LH],x[LH/4],b[LH/4],s[(H-8)/8]; } l; struct { s16 x[MAX],y[MAX],d[MAX]; u8 z[MAX],h[NC],k[NC],b[NC]; } t; } both;
typedef char fits_[sizeof(both)<=256?1:-1];
#define rx_ both.l.r
#define bx both.t.x
#define by both.t.y
#define dl both.t.d
#define dz_ both.t.z
#define hh both.t.h
#define ss both.t.k
#define zb both.t.b
/* the two rows of points, with room on both sides, and the list of things */
#define TOP 0x08
#define LOW 0x88
#define P8(a) (*(u8*)(a))
__at(0xBE48) u8 ly[28]; __at(0xBE64) u8 lx[28]; __at(0xBEC8) u8 lh[28]; __at(0xBEE4) u8 al[28]; __at(0xBF64) u8 ah[28]; u8 nt;
__at(0xBF00) u8 occ[24]; __at(0xBF18) u8 was[24]; /* for each row of squares: does a thing stand there, and what was drawn there last */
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
static void fill_(u8 a,u8 b,s16 x) { u8 v=(u8)(x>>2)&63; for (a>>=3,b>>=3;a<b;a++) both.l.s[a]=v; }
static void line_(s16 x,u8 b) { both.l.x[nl]=(u8)(x>>2)&(sc==2?63:255); both.l.b[nl]=b?1:0; nl++; }
void obj_begin(void) { u8 i; for (i=0;i<24;i++) occ[i]=0; nt=0; nl=0; }
static void obj(u8 id,s16 x,s16 y,u8 f) { const u8* p=(f?objm:objo)[id]; u8 w,h; if (nt>=28) return; w=*p++; h=*p++; x=(x+2)>>2; x+=(s8)*p++; y=(y+2)>>2; y+=(s8)*p++; if (x<=-(s16)w||x>=W/4||y<=-(s16)h||y>=(H-8)/4) return;
	lx[nt]=(u8)x+8; ly[nt]=(u8)y; lh[nt]=h; al[nt]=(u8)(u16)p; ah[nt]=(u8)((u16)p>>8); nt++; w=(u8)((s8)y>>1); h=(u8)((s8)((u8)y+h-1)>>1); do { if (w<24) occ[w]=1; } while (w++!=h); }
/* b points of colour c to hl */
static void many_(void) __naked { __asm
	ld a,b
	sub a,#8
	jr c,2$
1$:
	ld (hl),c
	inc l
	ld (hl),c
	inc l
	ld (hl),c
	inc l
	ld (hl),c
	inc l
	ld (hl),c
	inc l
	ld (hl),c
	inc l
	ld (hl),c
	inc l
	ld (hl),c
	inc l
	sub a,#8
	jr nc,1$
2$:	add a,#8
	ret z
	ld b,a
3$:	ld (hl),c
	inc l
	djnz 3$
	ret
	__endasm; }
/* a row of the picture behind: runs of one colour, 64 points round and round, from point a on */
static u8 r_to,r_at; static u16 r_from;
static void image(void) __naked { __asm
	ld a,(_r_to)
	ld e,a
	ld d,#0xBE		; de: to
	ld hl,(_r_from)
	ld a,(_r_at)
	ld c,a
1$:	ld a,(hl)		; leave out what is left of the picture
	rrca
	rrca
	rrca
	and a,#31
	inc a
	sub a,c
	jr z,2$
	jr nc,3$
	neg
	ld c,a
	inc hl
	jr 1$
2$:	inc hl
	ld c,#0
	jr 1$
3$:	ld c,#56		; so many are to be drawn
	ld b,a
4$:	ld a,c			; b: how long the run is
	sub a,b
	jr nc,5$
	ld b,c
	xor a,a
5$:	ld c,a
	ld a,(hl)
	and a,#7
	push bc
	ld c,a
	ex de,hl
	call _many_
	ex de,hl
	pop bc
	ld a,c
	or a,a
	ret z
	inc hl
	ld a,(hl)
	or a,a
	jr nz,7$
	ld hl,(_r_from)
	ld a,(hl)
7$:	rrca
	rrca
	rrca
	and a,#31
	inc a
	ld b,a
	jr 4$
	__endasm; }
/* what stands in front, the last of the list first: its part in the rows t_r-1 and t_r */
static u8 t_r;
static void things(void) __naked { __asm
	ld a,(_nt)
	or a,a
	ret z
	ld b,a
	add a,#0x47
	ld l,a
	ld h,#0xBE
	ld a,(_t_r)
	ld c,a
1$:	ld a,c
	sub a,(hl)
	set 7,l
	cp a,(hl)
	jr c,3$
	jr z,3$
2$:	res 7,l
	dec l
	djnz 1$
	ret
3$:	push bc
	push hl
	ld b,(hl)
	ld c,a			; which of its rows is in the lower one of the two
	cp a,b
	ld b,#0x80
	call c,8$
	pop hl
	push hl
	ld a,c
	dec a
	ld b,#0
	call p,8$
	pop hl
	pop bc
	jr 2$
8$:	push bc
	ld c,a
	ld a,l
	add a,#0x1C
	ld l,a
	ld e,(hl)
	inc h
	res 7,l
	ld d,(hl)		; de: its points
	dec h
	ld a,b
	add a,(hl)		; where to
	push af
	ld h,d
	ld l,e
	dec hl
	dec hl
	dec hl
	dec hl
	ld b,(hl)		; how wide
	ld a,c
	or a,a
	jr z,5$
	ex de,hl
	ld e,b
	ld d,#0
4$:	add hl,de
	dec a
	jr nz,4$
	ex de,hl
5$:	pop af
	ld l,a
	ld h,#0xBE
6$:	ld a,(de)
	inc de
	or a,a
	jr z,7$
	ld (hl),a
7$:	inc l
	djnz 6$
	pop bc
	ret
	__endasm; }
/* two rows of points into 28 squares: the number lies in the cartridge at the address that the four points make */
static u16 e_to; volatile u16 e_sp;
static void emit(void) __naked { __asm
	di
	ld (_e_sp),sp
	exx
	ld hl,(_e_to)
	exx
	ld de,#0xBE88
	ld sp,#0xBE08
1$:
	pop bc
	ld a,c
	add a,a
	add a,a
	add a,a
	or a,b
	ld h,a
	ld a,(de)
	rrca
	rrca
	rrca
	ld l,a
	inc e
	ld a,(de)
	or a,l
	ld l,a
	inc e
	ld a,(hl)
	exx
	ld (hl),a
	inc l
	exx
	pop bc
	ld a,c
	add a,a
	add a,a
	add a,a
	or a,b
	ld h,a
	ld a,(de)
	rrca
	rrca
	rrca
	ld l,a
	inc e
	ld a,(de)
	or a,l
	ld l,a
	inc e
	ld a,(hl)
	exx
	ld (hl),a
	inc l
	exx
	pop bc
	ld a,c
	add a,a
	add a,a
	add a,a
	or a,b
	ld h,a
	ld a,(de)
	rrca
	rrca
	rrca
	ld l,a
	inc e
	ld a,(de)
	or a,l
	ld l,a
	inc e
	ld a,(hl)
	exx
	ld (hl),a
	inc l
	exx
	pop bc
	ld a,c
	add a,a
	add a,a
	add a,a
	or a,b
	ld h,a
	ld a,(de)
	rrca
	rrca
	rrca
	ld l,a
	inc e
	ld a,(de)
	or a,l
	ld l,a
	inc e
	ld a,(hl)
	exx
	ld (hl),a
	inc l
	exx
	ld a,e
	cp a,#0xC0
	jp nz,1$
	ld sp,(_e_sp)
	ei
	ret
	__endasm; }
static u8 f_to,f_n,f_c;
static void fill(void) __naked { __asm
	ld a,(_f_n)
	or a,a
	ret z
	ld b,a
	ld a,(_f_to)
	ld l,a
	ld h,#0xBE
	ld a,(_f_c)
	ld c,a
	jp _many_
	__endasm; }
#define SPAN(a,n,c) (f_to=(a),f_n=(n),f_c=(c),fill())
/* the land of FLIGHT: fields with lines between them; the road of RACE */
static void land(u8 l,u8 to) { u8 b=both.l.b[l],c,sp; s8 x=(s8)both.l.x[l];
	if (sc==0) { c=b?3:6; SPAN(to,56,c); c=b?6:3; sp=LSP[l]; x=28+x; while (x>=(s8)sp) x-=sp; while (x<0) x+=sp; { u8* p=(u8*)(0xBE00|to)+x; for (;x<56;x+=sp,p+=sp) *p=c; } }
	else { s8 w=RWI[l],a,e; SPAN(to,56,3); if (b) { u8* p=(u8*)(0xBE00|to); for (c=(l*5)&7;c<56;c+=8) p[c]=1; } x+=28; a=x-w; e=x+w; if (a<0) a=0; if (e>56) e=56; if (e>a) SPAN(to+a,e-a,1); a=x-w-1; c=b?5:4; if (a>=0&&a<56) P8(0xBE00+to+a)=c; if (e>=0&&e<56) P8(0xBE00+to+e)=c; if (b&&x>=0&&x<56) P8(0xBE00+to+x)=4; } }
/* walls: black above, blue below */
static const u8 WC[6][2]={{5,5},{5,1},{4,4},{4,1},{6,6},{6,1}};
/* for each column: how high, and its two colours, the first one once more: every second row begins with the other one */
__at(0xBD80) u8 col[NC*4]; static u8 w_d,w_to;
static void wall_even(void) __naked { __asm
	ld a,(_w_d)
	ld c,a
	ld a,(_w_to)
	ld e,a
	ld d,#0xBE
	ld hl,#0xBD80
	ld b,#28
11$:	ld a,c
	cp a,(hl)
	inc l
	jr nc,12$
	ld a,(hl)
	inc l
	ld (de),a
	inc e
	ld a,(hl)
	inc l
	ld (de),a
	inc e
	inc l
	djnz 11$
	ret
12$:	inc l
	inc l
	inc l
	inc e
	inc e
	djnz 11$
	ret
	__endasm; }
static void wall_odd(void) __naked { __asm
	ld a,(_w_d)
	ld c,a
	ld a,(_w_to)
	ld e,a
	ld d,#0xBE
	ld hl,#0xBD80
	ld b,#28
21$:	ld a,c
	cp a,(hl)
	inc l
	jr nc,22$
	inc l
	ld a,(hl)
	inc l
	ld (de),a
	inc e
	ld a,(hl)
	inc l
	ld (de),a
	inc e
	djnz 21$
	ret
22$:	inc l
	inc l
	inc l
	inc e
	inc e
	djnz 21$
	ret
	__endasm; }
static void walls(u8 r,u8 to) { SPAN(to,56,r<23?1:2); w_to=to; w_d=r<23?22-r:r-23; if (r&1) wall_odd(); else wall_even(); }
#define draw_walls draw_walls
#define WALLS static void draw_walls(void) { u8 i; u8* p=col; for (i=0;i<NC;i++) { const u8* c=WC[ss[i]>>4]; *p++=(hh[i]+2)>>2; *p++=*c; *p++=c[1]; *p++=*c; } }
static void row(u8 r,u8 to) { if (sc==3) walls(r,to); else if (sc<2&&r>=LAND/4) land(r-LAND/4,to); else { r_to=to; if (sc==2&&r>=BAND3/4) r_at=both.l.x[r-BAND3/4]; else r_at=both.l.s[r>>1]; r_from=(sc==0?PIC0:sc==1?PIC1:PIC2)+((u16)r<<5); image(); } }
void present(void) { u8 s; u16 v; do v=tick; while ((u16)(v-shown_)<every); shown_=v; e_to=0xB802; for (s=0;s<(H-8)/4;s+=2) { u8 k=s>>1,o=occ[k],w=sc==3||s>=(sc==2?BAND3/4:LAND/4)?0:both.l.s[k]+1; if (!w||o||w!=was[k]) { row(s,TOP); row(s+1,LOW); if (o) { t_r=s+1; things(); } emit(); } was[k]=o?0:w; e_to+=32; } }
static void put(u8 x,u8 y,u8 t) { P8(0xB802+((u16)y<<5)+x)=t; }
static void text(u8 x,u8 y,const char* t) { x+=4; while (*t) put(x++,y*2+4,LET[(u8)(*t++)-32]); }
static void clear(void) { u8* p=(u8*)0xB800; u16 n=1024; do *p++=0; while (--n); }
/* letters out of points, for the title */
static void large(u8 y,const char* t) { u8 n=0,x0,i,k,v,s; const char* q; static const char C[]=BIGC; while (t[n]) n++; x0=(57-n*6)/2+8; for (s=0;s<8;s+=2) { for (i=0;i<2;i++) { SPAN(i?LOW-8:TOP-8,72,1); for (q=t,n=x0;*q;q++,n+=6) { if (s+i>6) continue; for (k=0;C[k]!=*q;k++); v=BIGF[k*7+s+i]; for (k=0;k<5;k++) if (v&(0x80>>k)) P8(0xBE00+(i?0x80:0)+n+k)=6; } } e_to=0xB802+((u16)((y?6:1)+(s>>1))<<5); emit(); } }
void scene_load(u8 n) { sc=n; clear(); for (n=0;n<24;n++) was[n]=0; n=sc; VIDEO=0x10; }
void scene_on(void) {}
void page(void) { sc=9; every=1; clear(); VIDEO=0x10; }
void page_show(void) {}
#define BIG_TITLE
static const char* const NAMES[4]={"FLIGHT","RACE","CROWD","BATTLE"}; static u8 bar_n;
#define SQ(a,b,c,d) P8((((a)<<3|(b))<<8)|(c)<<5|(d)) /* the square with these four points */
static void status(u8 n) { const char* t=NAMES[n]; u8 i; for (i=0;i<7;i++) put(i,23,0); i=1; while (*t) put(i++,23,LET[(u8)(*t++)-32]); for (i=7;i<27;i++) put(i,23,SQ(4,4,1,1)); bar_n=0; }
static void bar(void) { if (bar_n<40) { put(7+(bar_n>>1),23,bar_n&1?SQ(4,4,4,4):SQ(4,4,4,1)); bar_n++; } }
static void tone(u8 ch,u8 n,u8 v); static void noise(u8 v);
#include "cells.h"
/* three square waves, on or off, 63 lengths; there is no noise: the third one jumps about instead */
static u8 bass;
static void tone(u8 ch,u8 n,u8 v) { u8 p=(n&&v>7)?(u8)period[n]:0; if (ch==0) S0=(u8)~p; else if (ch==1) S1=(u8)~p; else { bass=p=(n&&v)?(u8)period[n+12]:0; S2=(u8)~p; } }
static void noise(u8 v) { S2=(u8)~(v?(u8)(1+((tick*(v|1))&7)):bass); }
/* 60 times a second, at the end of the picture */
void vblank(void) { tick++; music(); }
void setup(void) { S0=S1=S2=0xFF; SC_=2; IRQS=1; VIDEO=0x10; clear(); }
