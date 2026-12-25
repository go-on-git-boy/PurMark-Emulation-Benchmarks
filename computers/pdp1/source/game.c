/* game.c : benchmark for the DEC PDP-1, made of points for its round screen. Compiled by commonvm/c16.py and gen1.py for the PDP-1, and by gcc for the comparison (pc.c).
   One kind of number: 18 bits in ones' complement on the PDP-1. So: no number over 131071, no >> and no & on negative ones (/ by a power of two instead) */
#include "tables.h"
typedef int s16;
#ifndef FRAME
#define FRAME
#define PAGE
#define LAST 1
#define DONE
#endif
extern s16 line_x,line_y,line_a,line_b,line_n,show_x,show_y,show_p,show_s;	/* numbers for the drawing parts in start.asm */
void line_(void);	/* n points from x,y on, a,b further each time; everything 256 times */
void glyph_(void);	/* the picture p of 5 by 6 points, its points s apart */
s16 mulf(s16 a,s16 b);	/* a*b/256, b from 0 to 255 */
s16 mull(s16 a,s16 b);	/* a*b */
s16 at_(s16 n);		/* address of the picture n */
#define sn(a) SIN[(a)&63]
#define ABS(a) ((a)<0?-(a):(a))
static s16 rs,mix,ch,ck,step,way,bend,yaw,turn,k; static s16 ax[12],ay[12],vx[12],vy[12],land[40],lx[8],ly[8],deep[RAYS];
static s16 rnd(void) { rs=rs*5+0x1DB5&0x3FFF; return rs>>6; }
static void ln(s16 x0,s16 y0,s16 x1,s16 y1) { s16 a,b; if (x0>500||x0<-500||x1>500||x1<-500||y0>500||y0<-500||y1>500||y1<-500) return; mix=(mix&0x7FFF)+x0+y1+1024; line_x=x0*256; line_y=y0*256; x1-=x0; y1-=y0; a=ABS(x1); b=ABS(y1); if (b>a) a=b;
	if (a<48) { line_a=x1*128; line_b=y1*128; line_n=2; } else if (a<96) { line_a=x1*64; line_b=y1*64; line_n=4; } else if (a<192) { line_a=x1*32; line_b=y1*32; line_n=8; } else if (a<384) { line_a=x1*16; line_b=y1*16; line_n=16; } else { line_a=x1*8; line_b=y1*8; line_n=32; } line_(); }
/* picture n, its middle at x and its feet at y */
static void pic(s16 n,s16 x,s16 y,s16 s) { s16 a; a=s*2; if (x+a>505||x-a<-505||y<-505||y>505) return; mix=(mix&0x7FFF)+x+y+1024; show_x=(x-a)*256; show_y=(y+s*5)*256; show_s=s*256; show_p=at_(n); glyph_(); }

static void enter(void) { s16 i; way=0; bend=0; yaw=0; turn=0; for (i=0;i<40;++i) land[i]=rnd()&7; for (i=0;i<12;++i) { ax[i]=k==3?(rnd()&7)*256+2176:rnd()&63; ay[i]=k==3?(rnd()&7)*256+2176:k==1?i*10+4:0; vx[i]=rnd()&1?1:-1; vy[i]=k==1?1+(i&1):0; } if (k==3) ax[0]=ay[0]=2048+640; }
static void hills(s16 off,s16 base) { s16 x,h,o; o=base; for (x=0;x<=20;++x) { h=base+30+sn(x*5+off+256)/8+sn(x*11+off+256)/16; if (x) ln(x*48-528,o,x*48-480,h); o=h; } }

static void flight(void) { s16 r,i,z,q,px,x,y,ox,oy; ++way; if (!(way&7)) for (i=0;i<7;++i) land[((way>>3)+5&7)*5+(i>4?i-3:i)]=rnd()&7; px=sn(step);
	for (i=0;i<12;++i) { line_x=(sn(i*11)*2-sn(i*7))/2*256; line_y=(200+i*21)*256; line_a=2048; line_b=0; line_n=i&3?1:3; line_(); }
	for (r=5;r;) { --r; z=r*8+11-(way&7); q=REC[z]; ox=oy=0; for (i=0;i<7;++i) { x=mulf(i*720-2160-px,q); y=80-mulf(900-land[((way>>3)+r&7)*5+(i>4?i-3:i)]*90,q); if (i) ln(ox,oy,x,y); if (r<4) ln(lx[i],ly[i],x,y); ox=lx[i]=x; oy=ly[i]=y; } }
	for (i=0;i<3;++i) { ax[i]+=vx[i]; if (ax[i]<4||ax[i]>59) vx[i]=-vx[i]; x=(ax[i]-32)*13; y=170+i*60+sn(step+i*16)/8; r=step*2+i*20; ox=x+mulf(sn(r),44); oy=y+mulf(sn(r+16),30); z=x+mulf(sn(r+24),44); q=y+mulf(sn(r+40),30); ln(ox,oy,z,q); px=x+mulf(sn(r+40),44); y=y+mulf(sn(r+56),30); ln(z,q,px,y); ln(px,y,ox,oy); } }

static s16 mid(s16 z) { return bend<0?-mull(z,-bend):mull(z,bend); }
static void race(void) { s16 i,z,q,x,y,w,o,p,c; if (!(step&15)) vx[11]=(rnd()&15)-8; if (bend<vx[11]) ++bend; else if (bend>vx[11]) --bend; way+=3; hills(bend*2+way/8,60);
	o=0; for (i=0;i<9;++i) { z=ROWS[i]; q=REC[z]; c=mid(z); w=mulf(440,q); y=60-mulf(520,q); if (i) { ln(o-p,lx[0],c-w,y); ln(o+p,lx[0],c+w,y); } o=c; p=w; lx[0]=y; }
	for (i=0;i<6;++i) { z=i*8+12-(way&7); c=mid(z); q=REC[z]; w=mulf(600,q); y=60-mulf(520,q); ln(c-w,y,c-w,y+mulf(300,q)); ln(c+w,y,c+w,y+mulf(300,q)); x=REC[z-2]; ln(c,y,mid(z-2),60-mulf(520,x)); }
	for (i=0;i<4;++i) { ay[i]-=vy[i]; if (ay[i]<5) ay[i]+=44; z=ay[i]; q=REC[z]; pic(CAR,mid(z)+mulf(vx[i]*200,q),60-mulf(520,q),(q>>4)+3); } pic(CAR,bend*8,-440,22); }

static void crowd(void) { s16 i,j,x; ++way; hills(way,120); for (i=0;i<4;++i) { x=512-((i*256+way*8)&1023); j=x-90; if (j>-500&&x<500) { ln(j,70,j,300-i*30); ln(j,300-i*30,x,300-i*30); ln(x,300-i*30,x,70); } } ln(-480,-70,480,-70); ln(-500,-290,500,-290); for (i=0;i<16;++i) { x=i*64-(way*8&63)-480; ln(x,-290,x-30,-340); }
	for (i=0;i<12;++i) { ax[i]=ax[i]+vx[i]+64&63; if (vy[i]||!(rnd()&15)) { if (!vy[i]) vy[i]=1; ay[i]+=vy[i]-5; ++vy[i]; if (vy[i]>9) vy[i]=0; } for (j=0;j<i;++j) if (ax[i]==ax[j]&&!((j+i)&1)) vx[i]=-vx[i]; pic(ax[i]&2?MAN:MAN2,(ax[i]-32)*14,(i&1?-280:-60)-ay[i]*9,15); } }

#define WALL(x,y) MAZE[(((y)&0x700)>>5)+(((x)&0x700)>>8)]
static void battle(void) { s16 i,n,h,c,e,x,y,z,l,t,u,o,f,g; c=sn(yaw+16); e=sn(yaw);
	if (turn) { --turn; yaw+=2; } else { x=ax[0]+c; y=ay[0]+e; if (WALL(x,y)) turn=8; else { ax[0]=(ax[0]+c/4&0x7FF)+2048; ay[0]=(ay[0]+e/4&0x7FF)+2048; } }
	c=sn(yaw+16); e=sn(yaw); t=c*RAYS/2+e*RAYS/2-e*RAYS/8; u=e*RAYS/2-c*RAYS/2+c*RAYS/8; o=0; f=99;
	for (i=0;i<RAYS;++i) { l=t/STEP_; z=u/STEP_; t-=e*3/4; u+=c*3/4; x=ax[0]; y=ay[0]; n=0; do { x+=l; y+=z; ++n; } while (n<40&&!WALL(x,y)); n=n*2; x-=l/2; y-=z/2; if (WALL(x,y)) --n; else { x+=l/2; y+=z/2; } deep[i]=n; h=HIGH[n]; g=((x&0x700)>>8)+((y&0x700)>>5); x=i*XSTEP-480;
		if (i&&ABS(h-o)<60&&g==f) { ln(x-XSTEP,o,x,h); ln(x-XSTEP,-o,x,-h); } else ln(x,-h,x,h); o=h; f=g; }
	for (i=1;i<5;++i) { if (step&1) { x=ax[i]+vx[i]*32; if (WALL(x,ay[i])) vx[i]=-vx[i]; else ax[i]=(x&0x7FF)+2048; } x=((ax[i]-ax[0]+0x1400)&0x7FF)-0x400; y=((ay[i]-ay[0]+0x1400)&0x7FF)-0x400; x/=16; y/=16; n=ABS(c); h=ABS(e); z=mulf(x,n); l=mulf(y,h); if (c<0) z=-z; if (e<0) l=-l; z+=l; l=mulf(y,n); g=mulf(x,h); if (c<0) l=-l; if (e<0) g=-g; l-=g; if (z<6||z>63) continue; /* z: 16 = one field */
		x=mulf(l*164,REC[z]); if (x>470||x<-470) continue; n=(x+480)*RAYS/1024; z=z/2+z/8; if (deep[n]<z) continue; h=HIGH[z]; pic(ROBOT,x,-h,(h>>3)+2); } }

/* ---- pages */
static s16 tx,ty; static const s16 GOOD[2]={EXPECT>>16,EXPECT&0xFFFF};
static void letter(s16 c) { if (c>32) { show_x=tx*256; show_y=ty*256; show_s=2048; c=c>64?c-55:c==46?36:c==45?37:c==61?38:c==47?39:c-48; show_p=at_(c); glyph_(); } tx+=50; }
static void type(s16 x,s16 y,const char* t) { tx=x; ty=y; while (*t) { letter(*t); ++t; } }
static void hex(s16 v) { s16 i,d,s; s=v; for (i=0;i<4;++i) { d=s>>12; letter(d<10?48+d:55+d); s=(s&0xFFF)*16; } }
static const char NAME[4][7]={"FLIGHT","RACE","CROWD","BATTLE"}, FPS_[4][5]={FPS};
static void hash(s16 v) { ch=((ch&0x7FFF)*2+(ch>>15))^(v+4096&0xFFFF); ck=((ck&0x7FFF)*2+(ck>>15)+(ch&0xFFF))&0xFFFF; }
void main_(void) { s16 i,j; ch=ck=mix=0;
	for (i=0;i<TITLE;++i) { PAGE; type(-330,300,"PDP-1 BENCHMARK"); type(-330,130,"FOUR SCENES"); type(-330,60,"10 SECONDS EACH"); type(-330,-60,"IT PLAYS"); type(-330,-130,"BY ITSELF"); type(-330,-300,"VERSION 1"); }
	for (k=0;k<4;++k) { rs=k*3919+1; for (i=0;i<INTRO;++i) { PAGE; type(-130,-10,NAME[k]); } enter();
		for (step=0;step<STEPS[k];++step) { FRAME; if (k==0) flight(); else if (k==1) race(); else if (k==2) crowd(); else battle(); }
		for (i=0;i<12;++i) { hash(ax[i]); hash(ay[i]); hash(vx[i]); } hash(rs); hash(mix); DONE; }
	do { PAGE; type(-330,370,"PDP-1 BENCHMARK"); for (i=0;i<4;++i) { type(-330,280-i*62,NAME[i]); type(120,280-i*62,FPS_[i]); }
		type(-330,20,"SCORE = 42000 /"); type(-330,-42,"SECONDS FROM"); type(-330,-104,"FLIGHT TO HERE"); type(-330,-200,"CHECK"); tx+=50; hex(ch); hex(ck); type(-330,-262,ch==GOOD[0]&&ck==GOOD[1]?"AS IT SHOULD BE":"NOT RIGHT"); type(-330,-370,"VERSION 1"); } while (LAST); }
