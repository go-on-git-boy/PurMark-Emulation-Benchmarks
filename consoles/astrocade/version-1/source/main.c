/* main.c: benchmark for the Bally Astrocade: four scenes that play by themselves, the same on every run. This part is always in reach, at 2000;
   each scene and the pages have a part of their own at 3000 (scene0.c to scene3.c, pages.c), chosen by reading 3FC0 and the number.
   The picture takes 90 lines of 40 bytes at 4000, the 496 bytes after it are all the memory there is for the program. */
#include "game.h"
#include "tables-f.h"
u8 x[N],y[N],h[N],vx[N],vy[N],ox[N],oy[N],op[N];
u8 hh[NRAY],pt[NRAY];
u8 list[66]; u8 *lp,*lq; 
volatile u8 tick; volatile u8 bang; u16 tk; u8 due,step,scene; u8 mus,mt,mv;
u8 zx,zy,zp; u8 fi[4],fd[4]; u16 sdx,sdy; u8 rd,rt;
u8 *z1; const u8 *z2; u8 zw,zh,zn;
u8 a,b,ra,rb,rc,rx,c0,c1,c2,c3,i,pos,nj,j,bend,want,yaw,turn,g,d,k,ex,ey,c,s,dp,sd,right,q;
const u8 *const *pics;
#include "logic-f.h"
u8 mul(u8 u,u8 v){
    u16 a=0; u8 sg=u^v,m; if(neg(u)) u=-u; if(neg(v)) v=-v;
    for(m=0;m<7;m++){ if(u&1) a+=(u16)v<<8; a>>=1; u>>=1; }
    v=a>>8; return neg(sg)?(u8)-v:v;
}
/* puts picture zp at zx,zy by turning points over: the same call again takes it away. The console s chip moves the points to the side */
void drw(void) __naked { __asm
    ld a,(_zx)
    and a,#3
    or a,#0x20
    out (0x0C),a
    ld a,(_zy)
    ld l,a
    ld h,#0
    add hl,hl
    add hl,hl
    add hl,hl
    ld d,h
    ld e,l
    add hl,hl
    add hl,hl
    add hl,de
    ld a,(_zx)
    rrca
    rrca
    and a,#0x3f
    ld e,a
    ld d,#0
    add hl,de
    ex de,hl
    ld b,#0
    ld hl,(_z2)
    push ix
    ld c,(hl)
    inc hl
    ld a,#40
    sub a,c
    exx
    ld l,a
    exx
    ld a,(hl)
    inc hl
    ex af,af'
    ld a,#6
    sub a,c
    add a,a
    ld c,a
    ld ix,#00001$
    add ix,bc
00003$:
    jp (ix)
00001$:
    ldi
    ldi
    ldi
    ldi
    ldi
    ldi
    xor a,a
    ld (de),a
    ld a,e
    exx
    add a,l
    exx
    ld e,a
    jr nc,00002$
    inc d
00002$:
    ex af,af'
    dec a
    jr z,00004$
    ex af,af'
    jp 00003$
00004$:
    pop ix
    ret
__endasm; }
void at(u8 p,u8 a,u8 b){ z2=pics[p]; zx=a; zy=b; drw(); }
/* thing i is now picture p at a,b */
void put(u8 i,u8 p,u8 a,u8 b){
    static u8 *o; static u8 q,oa,ob; o=op+i; q=*o; *o=p; o-=N; ob=*o; *o=b; o-=N; oa=*o; *o=a;
    if(q==p&&oa==a&&ob==b) return;
    if(q!=255) at(q,oa,ob);
    if(p!=255) at(p,a,b);
}
void text(u8 a,u8 b,const u8 *t,u8 col){
    u8 k; const u8 *f; volatile u8 *d; XPAND=col<<2; MAGIC=0x18;
    for(;*t!=255;t++,a+=2){ f=FONT+((u16)(*t)<<3)-*t; d=(u8*)((u16)b*40+a); for(k=7;k;k--){ d[0]=*f; d[1]=*f; f++; d+=40; } }
}
void mid(u8 b,const u8 *t,u8 col){ u8 n=0; while(t[n]!=255) n++; text(20-n,b,t,col); }
void num(u8 a,u8 b,u8 v,u8 col){ u8 s[2]; s[0]=HEXD[v]; s[1]=255; text(a,b,s,col); }
static void wipe(void) __naked { __asm
    ld hl,(_z1)
    ld bc,(_sdx)
    ld a,(_zn)
    ld (hl),a
    ld d,h
    ld e,l
    inc de
    dec bc
    ldir
    ret
__endasm; }
void bar(u8 a,u8 n,u8 v){ z1=SCR+(u16)a*40; sdx=(u16)n*40; zn=v; wipe(); }

/* the colours change on the way down: each entry is colour 0, colour 1, twice the line of the next one (180: the end) */
void line_irq(void) __naked { __asm
    push af
    push hl
    ld hl,(_lp)
    ld a,(hl)
    out (0x04),a
    inc hl
    ld a,(hl)
    out (0x05),a
    inc hl
    ld a,(hl)
    out (0x0F),a
    inc hl
    ld (_lp),hl
    cp a,#180
    jr nz,00001$
    ld a,#0x12
    out (0x0D),a
00001$:
    pop hl
    pop af
    ei
    reti
__endasm; }
void frame_irq(void) __interrupt {
    const u8 *l=list; tick++;
    C0L=l[0]; C1L=l[1]; INLIN=l[2]; lp=(u8*)l+3; if(l[2]!=180) INFB=0x10;
    if(mus){
        if(!mt){ mt=9; SA=NOTE[TUN[mv&31]]; if(!(mv&3)){ SB=BAS[(mv>>2)&7]; } mv++; }
        mt--; SVAB=0x60|(mt>5?12:mt+3); 
        if(bang){ bang--; SNOI=bang<<5; SVC=0x20; } else { SNOI=0; SVC=0; }
    } else { SVAB=0; SVC=0; SNOI=0; }
}
void wait(u8 n){ while((u8)(tick-due)<n) ; due+=n; }
void cols(u8 b,u8 c){ C2L=b; C3L=c; }
static void sync(void){ u8 t=tick; while(t==tick); }
/* the colours are changed only while nothing is being drawn on the screen */
void show(const u8 *l){ u8 *d=list; sync(); while(l[2]!=180){ *d++=*l++; *d++=*l++; *d++=*l++; } *d++=*l++; *d++=*l++; for(;d<list+66;d+=3) *d=180; }
void one(u8 a,u8 b,u8 l){ lq[0]=a; lq[1]=b; lq[2]=l<<1; lq+=3; }

/* the striped land of FLIGHT and RACE runs towards us */
void land(const u8 *c){
    u8 l,o=0,v; lq=list; one(c[0],c[1],16); one(c[2],c[1],28); one(c[3],c[1],40); one(c[4],c[1],50);
    lq[0]=c[5]; lq[1]=c[7];
    for(l=4;l<40;l++){ v=(FARL[l]+pos)&16; if(v!=o){ lq[2]=(50+l)<<1; lq+=3; if(lq>list+60) break; o=v; if(v){ lq[0]=c[6]; lq[1]=c[8]; } else { lq[0]=c[5]; lq[1]=c[7]; } } }
    for(;lq<list+63;lq+=3) lq[2]=180;
    lq[2]=180;
}
/* for BATTLE: how far it is to the next wall, columns of wall and robot */
void ray(void) __naked { __asm
    ld hl,(_sdx)
    ld a,(_zx)
    ld e,a
    rlca
    sbc a,a
    ld d,a
    ld b,#>_maze
    exx
    ld hl,(_sdy)
    ld a,(_zy)
    ld e,a
    rlca
    sbc a,a
    ld d,a
    ex de,hl
    add hl,hl
    add hl,hl
    add hl,hl
    add hl,hl
    ex de,hl
    ld b,#0
    exx
00001$:
    add hl,de
    ld a,h
    exx
    inc b
    add hl,de
    xor a,h
    and a,#0x0f
    xor a,h
    exx
    ld c,a
    ld a,(bc)
    or a,a
    jr z,00001$
    ld (_rt),a
    exx
    ld a,b
    add a,a
    add a,a
    ld c,a
    exx
    call 00010$
    jr z,00002$
    exx
    dec c
    dec c
    jr 00003$
00002$:
    add hl,de
    exx
    add hl,de
00003$:
    exx
    call 00010$
    jr z,00004$
    exx
    dec c
    jr 00005$
00004$:
    add hl,de
    exx
    add hl,de
00005$:
    ld a,c
    ld (_rd),a
    exx
    ld a,h
    or a,a
    sbc hl,de
    cp a,h
    ld a,#1
    jr z,00006$
    inc a
00006$:
    ld (_zn),a
    ret
00010$:
    sra d
    rr e
    or a,a
    sbc hl,de
    ld a,h
    exx
    sra d
    rr e
    or a,a
    sbc hl,de
    xor a,h
    and a,#0x0f
    xor a,h
    exx
    ld c,a
    ld a,(bc)
    or a,a
    ret
__endasm; }
/* fills zh lines from z1 down with zn */
void fill(void) __naked { __asm
    ld a,(_zh)
    or a,a
    ret z
    ld b,a
    ld hl,(_z1)
    ld de,#40
    ld a,(_zn)
00001$:
    ld (hl),a
    add hl,de
    djnz 00001$
    ret
__endasm; }
static const u8 PAT[4]={0,0x55,0xAA,0x99};
/* paints lines a to b-1 of column c as they should be: wall in the middle, nothing over and under it */
void seg(u8 c,u8 a,u8 b){
    u8 t=50-hh[c],e=50+hh[c],k; z1=SCR+(u16)a*40+c;
    if(a<t){ k=t<b?t:b; zh=k-a; zn=0; fill(); z1+=(u16)zh*40; a=k; }
    if(a<e&&a<b){ k=e<b?e:b; zh=k-a; zn=PAT[pt[c]]; fill(); z1+=(u16)zh*40; a=k; }
    if(a<b){ zh=b-a; zn=0; fill(); }
}
/* one column of a robot, as tall as zw lines, zh lines in the picture */
void rcol(void) __naked { __asm
    ld hl,(_z1)
    ld de,(_z2)
    ld a,(_zn)
    ld b,a
    exx
    ld a,(_zw)
    ld b,a
    ld e,a
    ld a,(_zh)
    ld d,a
    ld c,#0
    exx
00001$:
    ld a,(de)
    ld c,a
    rrca
    or a,c
    and a,#0x55
    ld c,a
    add a,a
    or a,c
    cpl
    and a,(hl)
    ld c,a
    ld a,(de)
    or a,c
    ld (hl),a
    ld a,l
    add a,#40
    ld l,a
    jr nc,00002$
    inc h
00002$:
    exx
    ld a,c
    add a,d
    cp a,e
    jr c,00003$
    sub a,e
    ld c,a
    exx
    ld a,e
    add a,b
    ld e,a
    jr nc,00004$
    inc d
00004$:
    exx
    jr 00005$
00003$:
    ld c,a
00005$:
    dec b
    exx
    jr nz,00001$
    ret
__endasm; }
static const u16 PSTEPS[4]={STEPS0,STEPS1,STEPS2,STEPS3}; static const u8 PACE[4]={5,4,5,8};
/* the parts at 3000 begin with two jumps */
#define BEGIN() ((void(*)(void))0x3000)()
#define STEPF() ((void(*)(void))0x3003)()
static u8 dummy; static void bank(u8 n){ dummy=((volatile u8*)0x3FC0)[n]; }
static void enter(u8 n){ static const u8 ONE[]={0,7,180}; show(ONE); bank(n); BEGIN(); }
void main(void){
    u8 i,t; u16 n; const u8 *p;
    bar(0,90,0); MODE=0; SPLIT=0x3F; VBL=180; S0=MASTER; SVIB=0; mus=1; bang=0; list[2]=180;
    INFB=0x12; INLIN=180; INMOD=8; __asm__("ei");
    due=tick; enter(4);
#ifndef PART
    wait(240);
#endif
    for(scene=0;scene<4;scene++){
#ifdef PART
        if(scene!=PART) continue;
#endif
        for(i=0;i<N;i++) op[i]=255;
        nj=0; pos=0; step=0; bar(0,90,0); enter(scene); tk=0; due=t=tick;
        for(n=PSTEPS[scene];n;n--){
            if((u8)(tick-due)>=PACE[scene]) sync();
            STEPF(); sum(x[nj]); sum(y[nj]); sum(rb); step++;
            wait(PACE[scene]); if((u8)(tick-due)>=PACE[scene]) due=tick;
            tk+=(u8)(due-t); t=due;
        }
        n=PSTEPS[scene]*60; fi[scene]=n/tk; fd[scene]=(n%tk)*10/tk;
        for(p=SCR;p<SCR+3600;p+=7) sum(*p);
    }
    bar(0,90,0); enter(4); STEPF(); mus=0; for(;;) ;
}
