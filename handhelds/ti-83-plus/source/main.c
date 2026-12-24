/* The calculators' side of the game: display and clock. g.c comes from ti.py. TI85: 128 points, the display reads the memory; else TI-83 Plus: 96 points, the display has its own memory behind two ports */
typedef unsigned char u8; typedef unsigned int u16;
__sfr __at 0x00 P0; __sfr __at 0x03 P3; __sfr __at 0x10 LCDC; __sfr __at 0x11 LCDD;
#ifdef TI85
#define ROWB 16
extern u8 *screen;
u8 *screen;
#else
#define ROWB 12
static u8 screen[768];
#endif
static u8 *to; static const u8 *from; extern volatile u8 tick;
#define at(y,x) (to=screen+(u16)(y)*ROWB+(u8)(x))
#define put(v) (*to++=(v))
#define get() (*from++)
#define skip(n) (to+=(n))
#define src(t,h,l) (from=(t)+((u16)(h)<<8|(u8)(l)))
#define mulh(a,b) ((u8)((u16)(u8)(a)*(u8)(b)>>8))
#define neg(v) ((u8)(v)&128)
#define add2(h,l,dh,dl) do{sum16=((u16)(h)<<8|(l))+((u16)(dh)<<8|(dl)); (h)=(u8)(sum16>>8); (l)=(u8)sum16;}while(0)
static u16 sum16; static u8 o_;
u8 spr_(u8 x,u8 y,u8 p);
#define tone_(v) ((void)(v)) /* no loudspeaker in there */
#define quiet_() ((void)0)
#define clear_() ((void)0)
#define ready_() ((void)0)
#define start_() (tick=0,sc_=0)
#define ticks_() (tick)
#define tick0_() (tick=0)
#define halt_() __asm__("halt")
static void flip_(void); static void marks_(void); static void ray_(void); static void maze__(void);
#include "g.c"

/* x and y (the lowest line) come with 32 added: 16 lines, each with the points it covers and those that are black */
static u8 sh,l1,l2,l3; static u8 *q; static const u8 *pp;
static void row(void) __naked { /* one line: three bytes, l1 to l3 say which of them are on the display */
    __asm
    ld hl,(_pp)
    ld d,(hl)
    inc hl
    ld b,(hl)
    inc hl
    ld e,(hl)
    inc hl
    ld c,(hl)
    inc hl
    ld (_pp),hl
    ld a,d
    or e
    ret z
    ld hl,#0            ; h the third byte of the cover, l of the ink
    ld a,(_sh)
    or a
    jr z,2$
1$: srl d
    rr e
    rr h
    srl b
    rr c
    rr l
    dec a
    jr nz,1$
2$: push hl
    ld hl,(_q)
    ld a,(_l1)
    or a
    jr z,3$
    ld a,d
    cpl
    and (hl)
    or b
    ld (hl),a
3$: inc hl
    ld a,(_l2)
    or a
    jr z,4$
    ld a,e
    cpl
    and (hl)
    or c
    ld (hl),a
4$: inc hl
    pop de
    ld a,(_l3)
    or a
    ret z
    ld a,d
    cpl
    and (hl)
    or e
    ld (hl),a
    ret
    __endasm;
}
u8 spr_(u8 x,u8 y,u8 p){
    u8 n=16,b,v;
    if(x<17||x>=W+40||y<32||y>=H+47) return 0;
    x-=16; sh=x&7; b=x>>3;               /* 8 points more to the left than the picture */
    pp=PICS+(u16)p*64;
    l1=b>=1&&b<BW+1; b++; l2=b>=1&&b<BW+1; b++; l3=b>=1&&b<BW+1; b-=2;
    if(y<47){ v=47-y; pp+=v<<2; n-=v; y=0; } else y-=47;
    if(y+n>H) n=H-y;
    q=screen+(u16)y*ROWB+b-1;
    do{ row(); q+=ROWB; }while(--n);
    return 0;
}
/* BATTLE: a copy of the maze that also knows where the robots stand */
#ifdef TI85
#define CELLS 0xE800
#define CELLP 0xE8
#else
#define CELLS 0x8800
#define CELLP 0x88
#endif
static u8 __at(CELLS) cells[256]; static u8 was[NB], cellno;
static void marks_(void){
    u8 k;
    if(!step_) for(k=255;;k--){ cells[k]=MAZE[k]; if(!k) break; }
    else for(k=0;k<NB;k++) cells[was[k]]=MAZE[was[k]];
    for(k=0;k<NB;k++){ was[k]=rob_[k]; cells[was[k]]=2; }
}
static void robot(void){ u8 k; for(k=0;k<NB;k++) if(rob_[k]==cellno&&seen_[k]==255){ seen_[k]=n_; at_c_[k]=c_; } }
static void ray_(void) __naked { /* steps until a wall: b counts them; hl,de and hl',de' place and way */
    __asm
    ld a,(_ih_)
    ld h,a
    ld a,(_il_)
    ld l,a
    ld a,(_eh_)
    ld d,a
    ld a,(_el_)
    ld e,a
    ld b,#CELLP
    exx
    ld a,(_gh_)
    ld h,a
    ld a,(_gl_)
    ld l,a
    ld a,(_dh_)
    ld d,a
    ld a,(_dl_)
    ld e,a
    ld bc,#DEEP
1$: add hl,de
    ld a,h
    exx
    add hl,de
    rrca
    rrca
    rrca
    rrca
    and #15
    ld c,a
    ld a,h
    and #0xF0
    or c
    ld c,a
    ld a,(bc)
    exx
    or a
    jr nz,3$
2$: inc b
    ld a,b
    cp c
    jr nz,1$
    jr 4$
3$: dec a
    jr z,4$
    push bc
    push de
    push hl
    ld a,b
    ld (_n_),a
    exx
    push bc
    push de
    push hl
    ld a,c
    ld (_cellno),a
    call _robot
    pop hl
    pop de
    pop bc
    exx
    pop hl
    pop de
    pop bc
    jr 2$
4$: ld a,b
    ld (_n_),a
    ld a,h
    ld (_gh_),a
    or a
    sbc hl,de
    ld a,h
    and #0xF0
    ld (_o_),a
    ret
    __endasm;
}
/* the walls: every byte of the width has a left and a right half, that makes up to five pieces from top to bottom */
static u8 four[4]; static u8 rows; static u8 *spot;
static void piece(void) __naked { /* so many lines with the four patterns in turn, starting at the first */
    __asm
    ld hl,(_spot)
    ld a,(_rows)
    ld b,a
    ld de,#ROWB
1$: ld a,(_four)
    ld (hl),a
    add hl,de
    dec b
    jr z,2$
    ld a,(_four+1)
    ld (hl),a
    add hl,de
    dec b
    jr z,2$
    ld a,(_four+2)
    ld (hl),a
    add hl,de
    dec b
    jr z,2$
    ld a,(_four+3)
    ld (hl),a
    add hl,de
    djnz 1$
2$: ld (_spot),hl
    ret
    __endasm;
}
static u8 mzy,mzl,mzr;
static void part4(u8 till){ /* down to this line; mzl, mzr: 0 sky, 1 floor, 2 and more a wall */
    u8 k,y,v;
    if(till<=mzy) return;
    rows=till-mzy;
    for(k=0,y=mzy;k<4;k++,y++){
        v=0;
        if(mzl==1) v=FLOORA[y&3]&0xF0; else if(mzl) v=((y&1)?WALLA:WALLB)[mzl-2]&0xF0;
        if(mzr==1) v|=FLOORA[y&3]&15; else if(mzr) v|=((y&1)?WALLA:WALLB)[mzr-2]&15;
        four[k]=v;
    }
    piece(); mzy=till;
}
static void maze__(void){
    u8 c,l,r,wl,wr; const u8 *h=hh_,*w=how_;
    for(c=0;c<BW;c++){
        l=*h++; r=*h++; wl=2+*w++; wr=2+*w++; spot=screen+c; mzy=0; mzl=mzr=0;
        if(l>=r){
            part4(MID-l); mzl=wl; part4(MID-r); mzr=wr; part4(MID+r); mzr=1; part4(MID+l); mzl=1; part4(H);
        }else{
            part4(MID-r); mzr=wr; part4(MID-l); mzl=wl; part4(MID+l); mzl=1; part4(MID+r); mzr=1; part4(H);
        }
    }
}
static u8 way;
#ifdef TI85
static void flip_(void){ /* the finished half is shown, the other one is painted */
    P0=((u16)screen>>8)&0x3F; screen=(u8*)(way?0xFC00:0xF800); way^=1;
}
void main(void){ way=0; tick=0; screen=(u8*)0xFC00; tick=0; main_(); }
#else
static void flip_(void) __naked { /* line by line into the display's memory; it needs its time between two bytes */
    __asm
    ld hl,#_screen
    ld e,#0x80
1$: ld a,e
    call 9$
    ld a,#0x20
    call 9$
    ld bc,#0x0C11
2$: outi
    push af
    pop af
    push af
    pop af
    jp nz,2$
    inc e
    ld a,e
    cp #0xC0
    jr nz,1$
    ret
9$: out (0x10),a
    ex (sp),hl
    ex (sp),hl
    ex (sp),hl
    ex (sp),hl
    ret
    __endasm;
}
static void lcd(u8 v){ u8 k; LCDC=v; for(k=20;k;k--) __asm__("nop"); }
void main(void){ (void)way; lcd(0x40); lcd(0x01); lcd(0x07); lcd(0xF0); lcd(0x03); tick=0; main_(); }
#endif
