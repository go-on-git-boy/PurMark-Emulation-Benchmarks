/* game.c : the four scenes for the Tomy Tutor. The computer has 256 bytes of memory for programs, so all that moves is kept in the picture chip's memory (8 bytes each) and fetched one after another.
   The movement is that of the other TMS9918 versions, step for step; on a PC both give the same check number (testrom/check.py) */
#include "tutor.h"
#define NAME1 "TOMY TUTOR"
#ifndef PART
#define PART -1
#endif
#define HZ 60
static const u16 STEPS[4]={600/T0,600/T1,600/T2,600/T3}; static const u8 TICKS[4]={T0,T1,T2,T3}, SECOND[4]={(60+T0/2)/T0,(60+T1/2)/T1,(60+T2/2)/T2,(60+T3/2)/T3};
#define FW 256
#define FT 12
#define FH 78
#define FSPEED 3
#define FAR 256
#define RSPEED 5
#define CW 256
#define BTURN 8
#define BWALK 60
#define NFLY 16
#define NCAR 12
#define NTREE 12
#define FLOORS 6
#define NFIG 30
#define PER 5
#define NROB 12
#define SLOT (HZ*10+HZ/2)
#define SETUP (HZ/2)
#define sn(a) ((s8)sine[(u8)(a)])
#define cs(a) ((s8)sine[(u8)((u8)(a)+64)])
extern const u8 sine[256],maze[256],font[],tune[],bass[],spr_ufo[],spr_man[],spr_car[],spr_tree[],spr_rob[],hills[],landz[],roadz[],roadw[],tiles[],tilec[],wallp[],wallc[],water[],ph[128];
/* free places in the picture chip's memory */
#define OBJ 0x1B80	/* 30 times 8 bytes */
#define MID 0x1C80	/* middle of the road, 48 lines */
#define ORD 0x1CC0	/* order of the cars and trees */
#define RES 0x1CE0	/* results */
typedef struct { s16 x,y; s8 vx,vy; u8 t,h; } Ob;
/* memory: one place of 64 bytes for whatever a part needs, one figure, and the rest in single bytes */
ZP union { Ob w[5]; u8 b[64]; struct { u8 h[32],t[32]; } ray; struct { u8 far[24],ord[24]; } s; struct { u8 l[4],r[4],g[4],e[4]; } road; } W;
ZP Ob t; ZP volatile u16 tick; ZP u16 step,rs,ch,ck,pos,px,pz,begin; ZP s16 bend; ZP u8 nact,scn,yaw,turn,sp,beat,lastb; ZP const u8* pp;
static u8 rnd(void) { rs=(u16)(rs*13u+0x3DB5u); rs^=rs>>9; return (u8)((u8)rs^(u8)(rs>>8)); }
static u16 umod(u16 a,u16 b) { return a%b; } static u16 udiv(u16 a,u16 b) { return a/b; }
static void music(u8 n) { u8 i=n&31; note(0x80|tune[i*2]); note(tune[i*2+1]); note(0xA0|bass[(i>>2)*2]); note(bass[(i>>2)*2+1]); note(0x94); note(0xB6); note(0xE4|(i&1)); note(i&3?0xFF:0xF9); }
static void sound(void) { u8 b=(u8)(tick>>3); if (!beat) return; if (b!=lastb) { lastb=b; music(b); } else if (((u8)tick&7)==3) note(0xFF); }
void poll(void) { if (vstat()&0x80) { ++tick; sound(); } }
#define POLL poll()
static u16 now(void) { poll(); return tick; }
static void hush(void) { beat=0; note(0x9F); note(0xBF); note(0xDF); note(0xFF); }
static void at(u16 a) { poll(); setw(a); }
static void load(void* p,u16 a,u16 n) { poll(); setr(a); vget(p,n); }
static void save(const void* p,u16 a,u16 n) { at(a); vcopy(p,n); }
static void get(u8 i) { load(&t,OBJ+((u16)i<<3),8); } static void put(u8 i) { save(&t,OBJ+((u16)i<<3),8); }
static u8 peek(u16 a) { u8 v; setr(a); vget(&v,1); return v; }
#define absd(a) ((a)<0?-(a):(a))

/* ---- what moves */
static void flight_start(void) { u8 i; nact=NFLY; pos=0; for (i=0;i<NFLY;++i) { t.x=16+(s16)umod(rnd(),FW-32); t.y=FT+4+(s16)umod(rnd(),FH-8); t.vx=(rnd()&1)?2:-2; t.vy=(rnd()&1)?1:-1; if (rnd()&1) t.vx+=t.vx>>1; t.t=rnd(); t.h=0; put(i); } }
static void flight_step(void) { u8 i,k; s16 d; pos+=FSPEED;
	for (i=0;i<NFLY;++i) { get(i); t.x+=t.vx; if (t.x<4) { t.x=4; t.vx=-t.vx; } else if (t.x>FW-20) { t.x=FW-20; t.vx=-t.vx; } if (++t.t&1) { t.y+=t.vy; if (t.y<FT) { t.y=FT; t.vy=-t.vy; } else if (t.y>FT+FH) { t.y=FT+FH; t.vy=-t.vy; } } put(i); }
	i=(u8)umod((u8)step,NFLY); get(i); if (t.h) t.h-=1; for (k=0;k<NFLY;++k) if (k!=i) { load(W.w,OBJ+((u16)k<<3),8); d=W.w[0].x-t.x; if (d<14&&d>-14) { d=W.w[0].y-t.y; if (d<10&&d>-10) { t.h=3; W.w[0].h=3; t.vx=-t.vx; W.w[0].vy=-W.w[0].vy; save(W.w,OBJ+((u16)k<<3),8); } } } put(i); }

static void race_start(void) { u8 i; nact=NCAR+NTREE; pos=0; bend=0; for (i=0;i<nact;++i) { t.h=0; t.t=rnd(); t.vx=0; if (i<NCAR) { t.y=20+(s16)i*(FAR/NCAR); t.x=((s16)umod(i,3)-1)*40; t.vy=1+(i&3); } else { t.y=(s16)(i-NCAR)*(FAR/NTREE)+10; t.x=(i&1)?100:-100; t.vy=5; } put(i); save(&i,ORD+i,1); } }
static void race_step(void) { u8 i,k,v; s16 d; pos+=RSPEED; bend=sn((u8)(step*(HZ/20)/(STEPS[1]/200+1)))>>1; bend+=sn((u8)(pos>>4))>>2;
	for (i=0;i<nact;++i) { get(i); d=t.y-t.vy; if (d<4) { d+=FAR-8; if (i<NCAR) t.vy=1+(rnd()&3); } t.y=d; if (i<NCAR) W.b[24+i]=(u8)d; put(i); }
	for (i=0;i<NCAR;++i) { get(i); if (t.h) t.h-=1; else if (!(++t.t&15)) t.vx=(rnd()&1)?2:-2; t.x+=t.vx; if (t.x>52) { t.x=52; t.vx=0; } else if (t.x<-52) { t.x=-52; t.vx=0; }
		v=W.b[24+i]+11; for (k=i+1;k<NCAR;++k) { if ((u8)(v-W.b[24+k])>22) continue; load(W.w,OBJ+((u16)k<<3),8); d=t.y-W.w[0].y; if (d<12&&d>-12) { d=t.x-W.w[0].x; if (d<24&&d>-24&&!t.h) { t.h=10; if (d<0) { t.vx=-3; W.w[0].vx=3; } else { t.vx=3; W.w[0].vx=-3; } save(W.w,OBJ+((u16)k<<3),8); } } } put(i); } }

static const u8 JUMP[16]={0,4,8,11,13,15,16,16,16,16,15,13,11,8,4,0};
static void crowd_start(void) { u8 i; nact=NFIG; for (i=0;i<NFIG;++i) { t.y=udiv(i,PER); t.x=(s16)umod(i,PER)*(CW/PER)+(rnd()&7); t.vx=(rnd()&1)?1:-1; if (rnd()&1) t.vx*=2; t.t=rnd(); t.vy=0; t.h=0; put(i); } }
static void crowd_step(void) { u8 b,x,y; Ob *p,*q; s8 v; for (b=0;b<NFIG;b+=PER) { load(W.w,OBJ+((u16)b<<3),PER*8); for (p=W.w;p<W.w+PER;++p) { v=p->vx; x=(u8)p->x+(u8)v; p->x=x; ++p->t; if (p->h) { p->h-=1; p->vy=JUMP[p->h]; continue; } if ((p->t&63)==7) { p->h=15; continue; }
			if ((p->t^(u8)step)&1) continue; for (q=W.w;q<W.w+PER;++q) { y=(u8)q->x; if ((u8)(y-(u8)(x-10))<21&&q!=p&&!q->h) { p->vx=y<x?absd(v):-absd(v); q->h=15; break; } } } save(W.w,OBJ+((u16)b<<3),PER*8); } }

#define wall(x,y) maze[(u8)((u8)((y)>>4)&0xF0|(u8)((x)>>8))]
/* moves the figure in t; 1: there is a wall */
static u8 go(u8 d,s16 v) { s16 b=v+70; d&=3; if (d&2) { b=-b; v=-v; } if (d&1) { if (wall(t.x,t.y+b)) return 1; t.y+=v; } else { if (wall(t.x+b,t.y)) return 1; t.x+=v; } return 0; }
static void battle_start(void) { u8 i,x,y; nact=NROB+1; yaw=0; turn=0; for (i=0;i<=NROB;++i) { do { x=rnd()&15; y=rnd()&15; } while (maze[(u8)(y<<4|x)]); if (i==NROB) x=y=1; t.x=((s16)x<<8)+128; t.y=((s16)y<<8)+128; t.vx=rnd()&3; t.vy=0; t.t=rnd(); t.h=0; put(i); } px=t.x; pz=t.y; }
static void battle_step(void) { u8 i,d; s16 e; if (turn) { --turn; yaw+=BTURN; } else { get(NROB); d=yaw>>6; if (go(d,BWALK)) turn=wall(d==1?px-256:d==3?px+256:px,d==0?pz+256:d==2?pz-256:pz)?128/BTURN:64/BTURN; put(NROB); px=t.x; pz=t.y; }
	for (i=0;i<NROB;++i) { get(i); if (t.h) t.h-=1; else if (go(t.vx,BWALK/3)) t.vx=rnd()&3; e=t.x-(s16)px; if (e<500&&e>-500) { e=t.y-(s16)pz; if (e<500&&e>-500&&!t.h) { t.h=12; t.t+=1; } }
		else if (!(((u8)step+i*8)&63)) { t.x=px; t.y=pz; d=yaw>>6; for (e=0;e<4;++e) if (go(d,180)) break; t.vx=rnd()&3; } put(i); } }

/* ---- pictures */
static void fill(u16 a,u8 v,u16 n) { while (n>256) { at(a); vfill(v,256); a+=256; n-=256; } at(a); vfill(v,n); }
/* unpacks: 1 to 127: so many bytes follow, 128+n: n times the next byte, 0: end */
static void more(u16 a,const u8* p) { u8 n; u8 m; at(a); if (p) pp=p; while ((n=*pp++)!=0) { m=n&127; if (n&128) vfill(*pp++,m); else { vcopy(pp,m); pp+=m; } } }
static void hide(void) { fill(0x1B00,208,128); }
static void text(u8 y,u8 x,const char* s,u8 c) { at(0x1800+((u16)y<<5)+x); while (*s) out((*s++-32)|c); }
static const u8 INK[4]={0xF1,0xB1,0x71,0x31};
static void letters(void) { u8 c; u16 a; for (a=0;a<0x1800;a+=512) { c=(u8)(a>>9)&3; more(a,font); fill(0x2000+a,INK[c],512); } }
static void clear(void) { hide(); fill(0x1800,0,768); }
static const char NAME[4][8]={"FLIGHT","RACE","CROWD","BATTLE"};
static void hud(void) { static const u8 E0[16]={0,0,255,0,0,255,0,0,0,0,255,255,255,255,0,0}; more(0,font); fill(0x2000,0xF1,528); save(E0,512,16); fill(0x1800,0,32); text(0,1,NAME[scn],0); fill(0x1800+12,64,18); }
static void bar(void) { at(0x1800+12+udiv(step*18,STEPS[scn])); out(65); }
static void count(u16 a,u8 v,u16 n) { at(a); while (n--) { out(v++); if (!(v&31)) at(a+=32); } }
static void sprite(u8 y,u8 x,u8 p,u8 c) { out(y-1); out(x); out(p<<2); out(c); ++sp; }
static void sprites(void) { at(0x1B00); sp=0; }
static void nomore(void) { if (sp<32) out(208); }
/* 32 signs of one line of land: the colour changes every time a counter runs over */
static void landdraw(void) { u8 x,y,i,l,r,n,d,e; u16 a,s; for (y=0;y<64;++y) { s=udiv(3072,y+6); d=(u8)s; e=(u8)(s>>8); a=0x1000+((u16)(y>>3)<<8)+(y&7); l=r=n=0; s=d>>1; for (x=0;x<16;++x) { for (i=8;i;--i) { s=(s&255)+d; n+=e+(u8)(s>>8); l=l>>1|(n&1?128:0); r=r<<1|(n&1); } at(a+((u16)(15-x)<<3)); out(~l); at(a+((u16)(16+x)<<3)); out(r); } } }
static void scene_out(void);
static void scene_in(void) { u8 i; u16 a; vreg(0x8182); /* dark until all is ready */ fill(0x1800,0,768); hide(); hud();
	if (scn<2) { fill(0x0210,0,8); fill(0x2210,0x55,8); fill(0x1820,66,224); fill(0x2800,0x55,1024); fill(0x0800,0,1024); }
	if (scn==0) { save(spr_ufo,0x3800,64); fill(0x1900,0,128); more(0x0C00,hills); fill(0x2C00,0x25,1024); count(0x1980,128,128); landdraw(); fill(0x3000,0x23,2048); count(0x1A00,0,256); }
	else if (scn==1) { more(0x3800,spr_car); more(0x3980,spr_tree); more(0x0800,hills); fill(0x2800,0x65,1024); fill(0x0C00,0,3072); fill(0x2C00,0x22,3072); count(0x1900,0,512); fill(MID,128,48); }
	else if (scn==2) { save(spr_man,0x3800,256); for (a=0;a<0x1800;a+=0x800) { more(a+528,tiles); more(0x2000+a+528,tilec); } fill(0x1820,66,736); for (i=6;i<24;i+=3) fill(0x1800+((u16)i<<5),67,32); fill(0x1AC0,68,32); fill(0x1AE0,69,32); }
	else { more(0x3800,spr_rob); for (a=0;a<0x1800;a+=0x800) { more(a+1024,wallp); more(0x2000+a+1024,wallc); fill(a+528,0,8); fill(0x2000+a+528,0x11,8); } fill(0x1820,66,736); }
	scene_out(); vreg(0x81C2); }
static void sort(void) { u8 i,j,k,w; load(W.s.ord,ORD,24); for (i=0;i<24;++i) { get(i); W.s.far[i]=t.y>255?255:(u8)t.y; } for (i=1;i<24;++i) { k=W.s.ord[i]; w=W.s.far[k]; for (j=i;j&&W.s.far[W.s.ord[j-1]]>w;--j) W.s.ord[j]=W.s.ord[j-1]; W.s.ord[j]=k; } save(W.s.ord,ORD,24); }
/* waits for the end of the picture, so that no figure is missing while the list is written */
static void still(void) { u8 a=(u8)tick; do POLL; while (a==(u8)tick); }
static const u8 SIZEP[6]={0,4,8,9,10,11}, SIZEH[6]={32,24,16,12,8,5};
/* a picture in one of six sizes, x: middle, y: foot */
static void sized(s16 x,s16 y,u8 s,u8 p,u8 c) { u8 h=SIZEH[s]; x-=h>>1; y-=h; if (x<0||x>240||y<8||y>190) return; p+=SIZEP[s]; if (s<2) { if (sp>28) return; h=s?12:16; at(0x1B00+((u16)sp<<2)); sprite((u8)y,(u8)x,p,c); if (x+h<240) sprite((u8)y,(u8)x+h,p+1,c); sprite((u8)y+h,(u8)x,p+2,c); if (x+h<240) sprite((u8)y+h,(u8)x+h,p+3,c); } else if (sp<32) { at(0x1B00+((u16)sp<<2)); sprite((u8)y,(u8)x,p,c); } }
static void flight_out(void) { u8 i,r,c,j,q=(u8)pos;
	for (r=0;r<64;r+=8) { j=!step; for (i=0;i<8;++i) { c=landz[r+i]; W.b[i]=(u8)(c+q)&16?0x23:0x3C; if (((u8)(c+q)^(u8)(c+q-FSPEED))&16) j=1; } if (j) { at(0x3000+((u16)r<<5)); for (i=32;i;--i) { vcopy(W.b,8); if (!(i&15)) POLL; } } }
	c=128; q=(u8)step>>3; for (r=0;r<4;++r) { at(0x1980+((u16)r<<5)); for (i=0;i<32;++i) out(c+((q+i)&31)); c+=32; }
	r=(u8)umod((u8)step,NFLY); still(); for (i=0;i<NFLY;++i) { get(r); at(0x1B00+((u16)i<<3)); sprite((u8)t.y,(u8)t.x,0,t.h?8:14); sprite((u8)t.y,(u8)t.x,1,(t.t&8)?7:11); if (++r==NFLY) r=0; } }
static const u8 LP[8]={255,127,63,31,15,7,3,1};
static u8 lof(u8 m,u8 w) { return m<w?0:m-w; } static u8 rof(u8 m,u8 w) { return (u8)(255-m)<w?255:m+w; }
static void edge(u16 a,u8 n,u8 v) { setw(a|(n&0xF8)); out(v); }
/* new middle of a pair of lines: take the old edges away, draw the new ones */
static void mid2(u8 i,u8 m) { u8 l,w=roadw[i],o=peek(MID+i); u16 a=0x0C00+((u16)(i>>2)<<8)+((i&3)<<1); if (o!=m) { edge(a,lof(o,w),0); edge(a,rof(o,w),0); edge(a,o,0); setw(MID+i); out(m); } l=lof(m,w); edge(a,l,LP[l&7]); l=rof(m,w); edge(a,l,(u8)~LP[l&7]); edge(a,m,i<20?0x10:0x3C); }
static void road(void) { s16 x=128<<5,d=0; u8 i; for (i=48;i;) { --i; if (!(i&7)) POLL; x+=d; d+=bend>>4; mid2(i,x<0?0:x>255*32?255:(u8)(x>>5)); } }
#define R W.road
static void rows(void) { u8 r,i,x,c,l,m,w; for (r=0;r<12;++r) { load(R.g,MID+(r<<2),4); for (i=0;i<4;++i) { l=(r<<2)+i; m=R.g[i]; w=roadw[l]; R.l[i]=m<w?0:(m-w)>>3; R.r[i]=(u8)(255-m)<w?31:(m+w)>>3; if (R.r[i]==R.l[i]) { if (R.l[i]) --R.l[i]; else ++R.r[i]; } w=(u8)(roadz[l]+(u8)pos); R.g[i]=w&32?0x2C:0x23; R.e[i]=w&8?0xEF:0xE8; }
		at(0x2C00+((u16)r<<8)); for (x=0;x<32;++x) { for (i=0;i<4;++i) { c=R.g[i]; if (x>=R.l[i]&&x<=R.r[i]) c=x==R.l[i]||x==R.r[i]?R.e[i]:0xFE; out(c); out(c); } if (!(x&15)) POLL; } } }
static const u8 CC[4]={8,5,11,13};
static void cars(void) { s16 d,x; u8 i,r,l=47,m,w; sort(); sp=0; for (r=0;r<24;++r) { i=W.s.ord[r]; w=W.s.far[i]; get(i); while (l&&roadz[l]<w) --l; m=roadw[l]; d=(t.x*(s16)m)/64; x=(s16)peek(MID+l)+d; w=l>42?0:l>34?1:l>23?2:l>14?3:l>6?4:5; if (l>1) sized(x,96+(l<<1),w,i<NCAR?0:12,i<NCAR?(t.h?15:CC[i&3]):12); } at(0x1B00+((u16)sp<<2)); nomore(); }
static const u8 FY[6]={33,57,81,105,129,153},FC[6]={15,11,7,9,13,10};
static void crowd_out(void) { u8 i,f=(u8)umod(step,FLOORS); Ob* p; still(); for (i=0;i<NFIG;i+=PER) { load(W.w,OBJ+(u16)f*(PER*8),PER*8); at(0x1B00+((u16)i<<2)); for (p=W.w;p<W.w+PER;++p) sprite(FY[f]-(u8)p->vy,(u8)p->x,(p->vx<0?4:0)+((p->t>>2)&3),FC[f]); if (++f==FLOORS) f=0; } sp=NFIG; nomore(); save(water+((u8)step&7),0x1000+544,8); }
/* a ray for each column: steps of an eighth of a field until a wall; 256 is a field, in y 16 times that */
static void rays(void) { u8 i,n,w,s; const u8* m=maze; s16 qx,qy,e,f; u16 x,y,a,b; { s16 c=cs(yaw),v=sn(yaw); e=-v*4; f=c*4; qx=((c<<4)-(-v*15+(-v>>1)))*4; qy=((v<<4)-(c*15+(c>>1)))*4; }
	for (i=0;i<32;++i) { a=(u16)(qx>>8); b=(u16)(qy>>8)<<4; qx+=e; qy+=f; x=px; y=pz<<4; n=0; for (;;) { ++n; x+=a; if ((w=m[(u8)(y>>8&0xF0)|(u8)(x>>8)])) { s=0x80; break; } y+=b; if ((w=m[(u8)(y>>8&0xF0)|(u8)(x>>8)])) { s=0x90; break; } } W.ray.h[i]=ph[n]; W.ray.t[i]=w==1?s:s|0x20; ck+=n; if (!(i&3)) POLL; } }
static void walls(void) { u8 i,j,w,h,o,e; for (i=0;i<20;++i) { w=i<10?(9-i)<<3:(i-10)<<3; o=i<10?0:8; e=i<10?192:193; at(0x1840+((u16)i<<5)); for (j=0;j<32;++j) { h=W.ray.h[j]; if (h<=w) out(e); else { h-=w; if (h>8) h=8; out(h+o+W.ray.t[j]-1); } } } }
static void robots(void) { u8 r,w; s16 x,y,z,l,c=cs(yaw),s=sn(yaw); sp=0; for (r=0;r<NROB;++r) { get(r); x=(t.x-(s16)px)>>4; y=(t.y-(s16)pz)>>4; if (x>120||x<-120||y>120||y<-120) continue; z=(x*c+y*s)>>7; if (z<8) continue; l=(y*c-x*s)>>7; x=128+l*128/z; if (x<4||x>251) continue; w=(u8)(z>>1); if (ph[w]<W.ray.h[(u8)x>>3]) continue; y=96+(s16)(ph[w]); w=z<20?0:z<28?1:z<40?2:z<60?3:z<90?4:5; sized(x,y,w,0,t.h?11:(r&1)?8:15); } at(0x1B00+((u16)sp<<2)); nomore(); }
static void scene_out(void) { if (scn==0) flight_out(); else if (scn==1) { road(); rows(); cars(); } else if (scn==2) crowd_out(); else { rays(); walls(); robots(); } bar(); }

/* ---- pages and the run */
static void digits(u8 y,u8 x,u16 v,u8 point) { u8 n=0,b[6]; do { b[n++]=(u8)umod(v,10)+16; v=udiv(v,10); if (point&&n==1) b[n++]=14; } while (v||(point&&n<3)); at(0x1800+((u16)y<<5)+x-n); while (n) out(b[--n]); }
static void hex(u8 x,u16 v) { u8 i,k; at(0x1800+(19<<5)+x); for (i=0;i<4;++i) { k=(u8)(v>>12); v<<=4; out((k<10?16+k:23+k)|64); } }
static void title(void) { hush(); clear(); letters(); text(3,2,NAME1,64); text(5,2,"BENCHMARK",64); text(9,2,"FOUR SCENES OF 10 SECONDS.",0); text(11,2,"IT PLAYS BY ITSELF,",0); text(13,2,"NOTHING TO PRESS.",0); text(16,2,"TAKE THE TIME WITH A WATCH",128); text(18,2,"FROM FLIGHT TO THE RESULTS.",128); text(21,2,"VERSION 1",192); vreg(0x81C2); beat=1; }
static void result(void) { u8 i; u16 r[2]; hush(); clear(); letters(); text(1,2,NAME1 " BENCHMARK 1",64); text(3,2,"SCENE     GAME FPS   LOWEST",128); for (i=0;i<4;++i) { load(r,RES+(i<<2),4); text(5+i*2,2,NAME[i],0); digits(5+i*2,20,r[0],1); digits(5+i*2,29,r[1],0); }
	text(13,2,FULL,192); text(15,2,"SPEED IN PER CENT = 4200 /",0); text(17,2,"SECONDS FROM FLIGHT TO HERE",0); text(19,2,"SAME RUN CHECK",128); hex(18,ch); hex(22,ck);
#ifdef TIMES
	for (i=0;i<4;++i) { load(r,RES+16+(i<<1),2); digits(23,6+i*5,r[0],0); }
#endif
	if (ch==(u16)(EXPECT>>16)&&ck==(u16)(EXPECT&0xFFFF)) text(21,2,"AS IT SHOULD BE",192); else text(21,2,"NOT AS IT SHOULD BE",64); }
static void sum(u8 i) { get(i); ch=(u16)(ch<<1|ch>>15)^(u16)t.x; ck=(u16)(ck<<1|ck>>15)+(u16)t.y+ch; ch+=(u16)((u16)(u8)t.vx<<8)+t.t; ck^=(u16)(t.h<<4); }
static void begin_(void) { if (scn==0) flight_start(); else if (scn==1) race_start(); else if (scn==2) crowd_start(); else battle_start(); }
static void move(void) { if (scn==0) flight_step(); else if (scn==1) race_step(); else if (scn==2) crowd_step(); else battle_step(); }
static void scene(void) { u16 start=now(),from,last,w,worst=255; u8 i=0; rs=(u16)scn*7919u+1; step=0; begin_(); scene_in();
#ifdef TIMES
	{ u16 z=0; save(&z,RES+16+(scn<<1),2); }
#endif
	while ((u16)(now()-start)<SETUP); from=last=begin=now();
	for (;PART>=0||step<STEPS[scn];++step) { move(); scene_out(); sum((u8)umod((u8)step,nact));
#ifdef TIMES
		w=now()-last; load(&t,RES+16+(scn<<1),2); if (step>1&&w>(u16)t.x) save(&w,RES+16+(scn<<1),2);
#endif
		while ((u16)(now()-last)<TICKS[scn]); last=now(); if (++i==SECOND[scn]) { w=last-from; w=udiv(HZ*(u16)SECOND[scn]+(w>>1),w?w:1); if (w<worst) worst=w; from=last; i=0; } }
	w=now()-begin; from=STEPS[scn]*HZ; last=udiv(from,w); last=last*10+udiv((from-last*w)*10,w); save(&last,RES+(scn<<2),2); save(&worst,RES+2+(scn<<2),2); for (i=0;i<nact;++i) sum(i); ck+=rs;
	while ((u16)(now()-start)<SLOT); }
int main(void) { u16 a; hush(); ch=ck=0; tick=0;
	if (PART>=0) { scn=PART; scene(); }
	title(); a=now(); while ((u16)(now()-a)<HZ*4); for (scn=0;scn<4;++scn) scene(); result(); while (1) DONE; }
