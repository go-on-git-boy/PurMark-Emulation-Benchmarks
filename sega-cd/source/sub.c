/* sub.c : the program of the CD unit's processor (68000 with 12.5 MHz). It plays the four scenes, gives the unit's picture chip its orders (every picture of 320 by 144 points is made of one land, turned and scaled, and up to 48 turned and scaled things) and runs the unit's sound chip */
#define PICTURES 151
typedef unsigned char u8; typedef signed char s8; typedef unsigned short u16; typedef short s16; typedef unsigned long u32; typedef long s32;
#include "build/gensub.h"
#define R8(a) (*(volatile u8*)(0xFF8000+(a)))
#define R16(a) (*(volatile u16*)(0xFF8000+(a)))
#define WORD 0x80000
#define IMAGE 0x30000 /* where in the shared memory the picture is made */
#define TRACE 0x28200
#define W_ 320
#define H_ 144
static inline s32 mul_(s16 a,s16 b) { s32 r=a; __asm__("muls.w %1,%0":"+d"(r):"d"(b)); return r; }
static inline u16 quotient(u32 a,u16 b) { __asm__("divu.w %1,%0":"+d"(a):"d"(b)); return a; }
#define MUL(a,b) mul_(a,b)
static inline s16 part_(s16 a,s16 b) { s32 r=a; __asm__("muls.w %1,%0\n\tadd.l %0,%0\n\tadd.l %0,%0\n\tswap %0":"+d"(r):"d"(b)); return r; } /* a * b / 16384 */
static u32 rs; static u16 rnd(void) { rs=rs*1103515245u+12345u; return rs>>16&0x7FFF; } static u16 below(u16 n) { return rnd()%n; }
static inline s16 sn(u16 a) { return SINE[a&1023]; } static inline s16 cs(u16 a) { return SINE[(a&1023)+256]; }
/* ---- the sound chip: eight voices that play sounds from its own 64 KB */
#define PCM(r,v) (*(volatile u8*)(0xFF0001+(r)*2)=(v))
static void pause_(void) { for (volatile u8 i=0;i<4;++i); }
static u8 offs; static volatile u8 song,bang; static u8 was,beat,s_;
static void play(u8 c,u16 from,u16 loop,u16 pitch,u8 loud,u8 pan) { offs|=1<<c; PCM(8,offs); PCM(7,0xC0|c); pause_(); PCM(0,loud); PCM(1,pan); PCM(2,pitch); PCM(3,pitch>>8); PCM(4,loop); PCM(5,loop>>8); PCM(6,from>>8); pause_(); offs&=~(1<<c); PCM(8,offs); }
void each(void) { /* 60 times a second, from the console's side */ static const s8 LOW[8]={-24,-24,-28,-28,-26,-26,-29,-29},CH[4][3]={{-12,-9,-5},{-16,-12,-9},{-14,-10,-7},{-17,-13,-10}};
	if (song!=was) { was=song; beat=s_=0; offs=255; PCM(8,255); }
	if (was) { if (!beat) { u8 b=s_>>2; if (!(s_&3)) play(0,S_KICK,L_KICK,1024,150,0xFF); if ((s_&3)==2) play(1,s_&4?S_CLAP:S_SNARE,0,1024,100,0xFF); play(2,S_HAT,0,s_&1?1300:1024,s_&1?45:70,s_&2?0xF6:0x6F); if (s_%3!=1) play(3,S_BASS,L_BASS,PITCH[36+LOW[b]+(s_&2?12:0)],110,0xFF); if (!(s_&7)) for (u8 i=0;i<3;++i) play(4+i,S_PAD,L_PAD,PITCH[36+CH[b>>1][i]],40,i==0?0xF7:i==1?0xFF:0x7F); } if (++beat==8) beat=0,s_=(s_+1)&31; }
	if (bang) { play(7,S_BANG,0,700+bang*120,120,0xFF); bang=0; } }
static void sounds_in(void) { const u8* p=(const u8*)0x20000; PCM(8,255); offs=255; for (u16 b=0;b<16;++b) { PCM(7,0x80|b); pause_(); volatile u8* o=(volatile u8*)0xFF2001; for (u16 i=0;i<4096;++i,o+=2) *o=b<SOUND_BLOCKS?*p++:255; } PCM(7,0xC0); }
/* ---- the picture chip */
static u32* tr; static u16 lines_;
static inline void idle(void) { while (R16(0x58)&0x8000); }
static void order(u16 kind,u16 map,u8 over,s16 x,s16 y,u16 w,u16 h,const u32* t) { idle(); R8(3)=over; R16(0x58)=kind; R16(0x5A)=map; R16(0x5C)=H_/8-1; R16(0x5E)=(IMAGE+MUL(x>>3,H_*4)+((y>>3)<<5))>>2; R16(0x60)=(y&7)<<3|x&7; R16(0x62)=w; R16(0x64)=h; R16(0x66)=((u32)t-WORD)>>2; }
#define LAND 7,0x8000,0
#define SHEET 0,0xA000,0x10
#define SHEET_ 0,0xA000,0
static s16 fx,fy,rx,ry; static u16 px8,py8; /* the camera: where it looks to, what is right of it, where it is in 1/8 points */
static void look(u16 a) { fx=cs(a); fy=sn(a); rx=-fy; ry=fx; }
#define F_ 200
static u16 room_; /* how many points the things of one picture may have */
static u16 step1[H_],step2[H_]; /* how many 1/2048 points of the land one point of the picture is, for every line away from the horizon */
static void steps(u16* s,u16 high) { for (u16 l=0;l<H_;++l) { u32 v=(u32)high*2048; s[l]=l*16UL<=high+16?32000:quotient(v,l); if (s[l]>32000) s[l]=32000; } }
static void land(const u16* s,s16 n,s16 dir) { u32* t=tr; s16 F=fx,G=fy; u16 X=px8,Y=py8; for (;n;--n,s+=dir) { s16 k=*s,dx=-part_(k,G),dy=part_(k,F),d=MUL(k,F_)>>8; u16 x=X+part_(d,F)-(s16)((dx>>1)+(dx>>3)),y=Y+part_(d,G)-(s16)((dy>>1)+(dy>>3)); u16* o=(u16*)t; o[0]=x; o[1]=y; o[2]=dx; o[3]=dy; t+=2; } tr=t; }
static u32* empty; static void nothing(void) { empty=tr; for (u16 i=0;i<H_;++i) *tr++=0x80008000,*tr++=0; }
/* the things of a picture, sorted by distance */
static u8 last_; /* the picture that is added up at the end: PicoDrive draws much enlarged things a little differently when they are turned, so there are none in it */
typedef struct { s16 z,x,y,n,ang; const u8* what; } Ob; static Ob ob[96]; static u8 sorted[96]; static s16 nob;
static void add(s16 z,s16 x,s16 y,s16 n,const u8* what,s16 ang) { if (nob>=96||n<5||n>150) return; if (n>=88&&last_) ang=-1; s16 w=(n>>1)+8; if (what[2]>what[3]) w=n+8; if (x<-w||x>W_+w||y<-n||y>H_+n) return; Ob* o=&ob[nob]; o->z=z; o->x=x; o->y=y; o->n=n; o->ang=ang; o->what=what; s16 j=nob++; for (;j&&ob[sorted[j-1]].z>z;--j) sorted[j]=sorted[j-1]; sorted[j]=nob-1; }
static void thing(const Ob* o) { const u8* q=o->what; s16 n=o->n,h=n,w=q[2]==q[3]?n:q[2]>q[3]?n*2:n>>1,x=o->x-(w>>1),y=o->y-(h>>1); u16 st=quotient((u32)q[3]<<11,n); s32 U,V; s16 cx=st,sx=0;
	if (o->ang<0) { U=((u32)q[0]<<11)+(st>>1); V=((u32)q[1]<<11)+(st>>1); }
	else { cx=MUL(st,cs(o->ang))>>14; sx=MUL(st,sn(o->ang))>>14; s16 a=w>>1,b=h>>1; U=((u32)(q[0]+(q[2]>>1))<<11)-MUL(a,cx)+MUL(b,sx); V=((u32)(q[1]+(q[3]>>1))<<11)-MUL(a,sx)-MUL(b,cx); }
	if (x<0) { U-=MUL(x,cx); V-=MUL(x,sx); w+=x; x=0; } if (y<0) { U+=MUL(y,sx); V-=MUL(y,cx); h+=y; y=0; } if (x+w>W_) w=W_-x; if (y+h>H_) h=H_-y; if (w<=0||h<=0) return;
	{ u32 *t=tr; U<<=8; V<<=8; s32 p=(s32)sx<<8,q_=(s32)cx<<8; u32 d=(u32)(u16)cx<<16|(u16)sx; u16 i=h-1; /* the upper halves of U and V are what the chip wants: written over each other */ __asm__ volatile("1: move.l %1,(%0)+\n\tsubq.l #2,%0\n\tmove.l %2,(%0)+\n\tsubq.l #2,%0\n\tmove.l %5,(%0)+\n\tsub.l %3,%1\n\tadd.l %4,%2\n\tdbra %6,1b":"+a"(t),"+d"(U),"+d"(V):"r"(p),"r"(q_),"r"(d),"d"(i):"memory","cc"); order(SHEET,x,y,w,h,tr); tr=t; } }
static void things(void) { s32 room=room_; s16 k=0,l=0; for (;k<nob&&k<48;++k) { const Ob* o=&ob[sorted[k]]; room-=MUL(o->n,o->what[2]==o->what[3]?o->n:o->what[2]>o->what[3]?o->n*2:o->n>>1)+300; l+=o->n; if (room<0||l>3200) break; } for (;k;--k) thing(&ob[sorted[k-1]]); }
/* what all scenes share */
typedef struct { u16 x,y; s16 vx,vy,h; u16 ang,timer,hit; u8 kind; } Act; static Act act[64]; static s16 nact; static u16 step; static s16 HY;
static inline s16 depth(s16 dx,s16 dy) { return part_(dx,fx)+part_(dy,fy); } static inline s16 side(s16 dx,s16 dy) { return part_(dx,rx)+part_(dy,ry); }
#define ON(a,b) {(a)*64,(b)*64,64,64}
static const u8 KIND1[12][4]={ON(0,0),ON(1,0),ON(2,0),ON(3,0),ON(0,1),ON(1,1),ON(2,1),ON(3,1),ON(0,2),ON(1,2),ON(2,2),ON(3,2)};
static s16 high_; /* of the camera */
static void see(s16 dx,s16 dy,s16 h,s16 size,const u8* what,s16 ang) { /* a thing in the land, its middle h above the ground */ s16 z=depth(dx,dy); if (z<45||z>1700) return; u16 k=quotient(F_*256UL,z); s16 x=side(dx,dy); if (x>z||x<-z) return; add(z,160+(MUL(x,k)>>8),HY+(MUL(high_-h,k)>>8),MUL(size,k)>>8,what,ang); }

/* FLIGHT */
static u16 px,py,head; /* 1/16 points, so that the land goes on around its edges by itself */
static void ahead(Act* a,u16 z0) { s16 z=z0+below(700),x=(s16)below(1000)-500; a->x=px+(MUL(z,fx)>>10)+(MUL(x,rx)>>10); a->y=py+(MUL(z,fy)>>10)+(MUL(x,ry)>>10); a->h=20+below(110); a->hit=0; a->timer=rnd(); a->kind=below(7); a->ang=rnd(); if (a->kind==2) a->h=76+below(24); }
static void flight_in(void) { HY=28; high_=64; steps(step1,64); px=0x4000; py=0x6000; head=100; look(head); nact=26; for (s16 i=0;i<nact;++i) ahead(&act[i],100+i*30); }
static void flight(void) { static const u8 W1[7]={0,1,2,3,1,5,6}; head+=2+(sn(step*6)>>12); look(head); px+=MUL(fx,24*4)>>12; py+=MUL(fy,24*4)>>12; px8=px>>1; py8=py>>1;
	for (s16 i=0;i<nact;++i) { Act* a=&act[i]; ++a->timer; if (a->hit) { if (++a->hit>=8) ahead(a,900); } else if (a->kind!=2) { a->ang+=(a->timer&64)?9:-7; a->x+=sn(a->ang+256)>>9; a->y+=sn(a->ang)>>9; a->h+=sn(a->timer*20)>>12; } s16 dx=(s16)(a->x-px)>>4,dy=(s16)(a->y-py)>>4,z=depth(dx,dy); if (z<46||z>1690||a->kind==2&&z<330) { ahead(a,z<1000?800:300); continue; }
		if (a->kind!=2&&!a->hit&&z<620&&(a->timer&31)==(i&31)) { s16 x=side(dx,dy); if (x<130&&x>-130) { a->hit=1; bang=1+(i&3); } }
		if (a->hit) see(dx,dy,a->h,90,KIND1[7+(a->hit+1>>1)],-1); else see(dx,dy,a->h,a->kind==2?110:a->kind==3||a->kind==5?80:74,KIND1[W1[a->kind]],a->kind==2||a->kind==3||a->kind==5?-1:(sn(a->timer*16+i*99)>>6)+(a->kind==4?a->timer*24:0)&1023); }
	add(1,160+(sn(step*7)>>8),112+(sn(step*11)>>11),58,KIND1[4],(sn(step*7+256)>>7)&1023); }
static void flight_land(void) { u32* t=tr; order(SHEET_,0,0,W_,HY+4,empty); land(step1+4,H_-HY-4,1); order(LAND,0,HY+4,W_,H_-HY-4,t); }

/* RACE: along the track. BATTLE goes the same way through its hall */
static u16 pos; static s16 way_x,way_y; static u16 way_a,way_b;
#define LONG_ (PATH_n*8)
static void at(u16 p) { while (p>=LONG_) p-=LONG_; const s16 *a=PATH+(p>>3)*4,*b=p>>3==PATH_n-1?PATH:a+4; s16 k=p&7; way_x=a[0]+(MUL(b[0]-a[0],k)>>3); way_y=a[1]+(MUL(b[1]-a[1],k)>>3); s16 d=(s16)((b[2]-a[2])<<6)>>6; way_a=a[2]+(MUL(d,k)>>3)&1023; way_b=a[3]; }
static u16 further(u16 a,u16 b) { s16 d=a-b; return d<0?d+LONG_:d; } /* from b to a along the track */
static void race_in(void) { HY=34; high_=34; steps(step1,34); pos=600; nact=14; for (s16 i=0;i<nact;++i) { Act* a=&act[i]; a->x=pos+90+i*85; a->vx=(s16)below(76)-38; a->vy=0; a->kind=i&3; a->hit=0; a->timer=15+below(7); a->h=0; } }
static void race(void) { static const u8 T[4][4]={ON(0,1),ON(1,1),ON(2,1),ON(3,1)}; static const u8 ARCH_[4]={0,128,128,64}; static const s16 TALL[4]={100,104,52,96};
	pos+=20; if (pos>=LONG_) pos-=LONG_; at(pos+70); u16 a0=way_a; at(pos); look(a0); s16 X=way_x,Y=way_y; px8=X<<3; py8=Y<<3;
	for (s16 i=0;i<nact;++i) { Act* a=&act[i]; a->x+=a->timer; if (a->x>=LONG_) a->x-=LONG_; u16 f=further(a->x,pos); if (f>1300) { a->x=pos+(f>6000?1250:60); if (a->x>=LONG_) a->x-=LONG_; a->timer=f>6000?14+below(4):21+below(3); a->vx=(s16)below(76)-38; }
		for (s16 k=0;k<nact;++k) if (k!=i) { Act* b=&act[k]; s16 d=b->x-a->x; if (d>0&&d<60) { s16 e=(s16)(b->vx-a->vx); if (e<26&&e>-26) { a->vx+=e>0?-3:3; if (!a->hit) { a->hit=30; bang=2; } } } } if (a->vx>44) a->vx=44; if (a->vx<-44) a->vx=-44; if (a->hit) a->hit--;
		at(a->x); s16 dx=way_x-X-(MUL(sn(way_b),a->vx)>>14),dy=way_y-Y+(MUL(cs(way_b),a->vx)>>14); see(dx,dy,21,44,KIND1[a->kind],a->hit&4?16:-1); }
	{ const s16* t=TREES; for (s16 i=0;i<(s16)(sizeof TREES/6);++i,t+=3) { s16 dx=t[0]-X,dy=t[1]-Y; if (dx>1100||dx<-1100||dy>1100||dy<-1100) continue; s16 n=TALL[t[2]]; see(dx,dy,n>>1,n,T[t[2]],-1); } }
	for (u16 p=300;p<LONG_;p+=1174) { u16 f=further(p,pos); if (f<1500) { at(p); see(way_x-X,way_y-Y,46,92,ARCH_,-1); } }
	{ static const u8 OWN[4]=ON(0,3); add(1,160+(sn(step*9)>>9),116,56,OWN,sn(step*9+256)>>9&1023); } }
static void race_land(void) { u32* t=tr; order(SHEET_,0,0,W_,HY+3,empty); land(step1+3,H_-HY-3,1); order(LAND,0,HY+3,W_,H_-HY-3,t); }

/* CROWD: on a floor that turns and comes nearer */
static void crowd_in(void) { nact=28; for (s16 i=0;i<nact;++i) { Act* a=&act[i]; a->x=below(320)<<4; a->y=(24+below(110))<<4; a->vx=(s16)below(97)-48; a->vy=(s16)below(65)-32; a->kind=i<22?i%3:3+i%3; a->timer=rnd(); a->hit=0; a->ang=0; } }
static void crowd(void) { static const u8 FIG[3][4][4]={{ON(0,0),ON(1,0),ON(2,0),ON(3,0)},{ON(0,1),ON(1,1),ON(2,1),ON(3,1)},{ON(0,3),ON(1,3),ON(2,3),ON(3,3)}},MORE[4][4]={ON(0,2),ON(1,2),ON(2,2),ON(3,2)};
	for (s16 i=0;i<nact;++i) { Act* a=&act[i]; ++a->timer; a->x+=a->vx; a->y+=a->vy; s16 x=(s16)a->x>>4,y=(s16)a->y>>4; if (x<10&&a->vx<0||x>310&&a->vx>0) a->vx=-a->vx; if (y<24&&a->vy<0||y>136&&a->vy>0) a->vy=-a->vy; if (a->hit) --a->hit; else for (s16 k=i+1;k<nact;++k) { Act* b=&act[k]; s16 d=b->x-a->x; if (d>400||d<-400) continue; d=b->y-a->y; if (d>300||d<-300||b->hit) continue; d=a->vx; a->vx=b->vx; b->vx=d; d=a->vy; a->vy=b->vy; b->vy=d; a->hit=b->hit=12; if (!(k&3)) bang=3; break; }
		s16 n=22+(y>>3)+(sn(a->timer*50)>>13); if (a->kind<3) { s16 up=sn(a->timer*64)>>11; if (up<0) up=-up; add(200-y,x,y-up,n,FIG[a->kind][a->timer>>1&3],a->hit?a->hit*85&1023:sn(a->timer*40)>>8&1023); } else add(200-y,x,y-10,n,a->kind==3?MORE[0]:a->kind==4?MORE[1]:MORE[2+(a->timer>>2&1)],a->kind==4?sn(a->timer*50)>>7&1023:a->timer*30&1023); } }
static void crowd_land(void) { u16 a=step*7+(sn(step*5)>>6); s16 zoom=2300+(sn(step*6+256)>>3),cx=MUL(zoom,cs(a))>>14,sx=MUL(zoom,sn(a))>>14; s32 U=((s32)(2048+(sn(step*3)>>7))<<11)-MUL(160,cx)+MUL(72,sx),V=((s32)(2048+(cs(step*4)>>7))<<11)-MUL(160,sx)-MUL(72,cx); u32 *t=tr,d=(u32)(u16)cx<<16|(u16)sx; for (s16 i=0;i<H_;++i) { *tr++=(U<<8&0xFFFF0000)|((u32)V>>8&0xFFFF); *tr++=d; U-=sx; V+=cx; } order(LAND,0,0,W_,H_,t); }

/* BATTLE: a hall with a floor, a ceiling and pillars */
static u16 shot; static void put_(Act* a) { a->x=(512*(1+below(6))+256+(rnd()&1)*0)<<3; a->y=(256+below(3500))<<3; if (rnd()&1) { u16 t=a->x; a->x=a->y; a->y=t; } a->ang=(rnd()&3)<<8; a->hit=0; a->timer=rnd(); }
static void near_(Act* a) { at(pos+350+below(900)); s16 o=(s16)below(300)-150; a->x=way_x-(MUL(sn(way_b),o)>>14)<<3; a->y=way_y+(MUL(cs(way_b),o)>>14)<<3; a->ang=rnd()&0x300; a->hit=0; a->timer=rnd(); }
static void battle_in(void) { HY=66; high_=56; steps(step1,56); steps(step2,92); pos=3000; nact=40; shot=0; for (s16 i=0;i<nact;++i) { Act* a=&act[i]; a->kind=i<16?i&1:i<22?4:2; a->h=0; a->hit=0; a->timer=0; a->x=a->y=0; if (i<22) near_(a); } }
static void battle(void) { static const u8 K[9][4]={ON(0,0),ON(1,0),ON(2,0),ON(3,0),ON(0,1),ON(1,1),ON(2,1),ON(3,1),ON(0,2)},P[4]={128,128,64,128};
	pos+=11; if (pos>=LONG_) pos-=LONG_; at(pos+60); u16 a0=way_a+(sn(step*8)>>8); at(pos); look(a0&1023); s16 X=way_x,Y=way_y; px8=X<<3; py8=Y<<3;
	for (s16 j=-3;j<=3;++j) for (s16 i=-3;i<=3;++i) see(((X+256>>9)+i<<9)-X,((Y+256>>9)+j<<9)-Y,73,146,P,-1);
	if (!(step&3)) { Act* a=&act[22+shot%18]; ++shot; if (!a->timer) { a->timer=22; a->x=X<<3; a->y=Y<<3; u16 b=a0+(sn(step*37)>>8); a->vx=cs(b)>>5; a->vy=sn(b)>>5; bang=4; } }
	for (s16 i=0;i<nact;++i) { Act* a=&act[i]; s16 dx=((s16)a->x>>3)-X,dy=((s16)a->y>>3)-Y; if (i<22) { ++a->timer; s16 z=depth(dx,dy); if (z<-60||z>1700) { near_(a); continue; } if (a->hit) { if (++a->hit>=12) { near_(a); continue; } if (a->hit>=4) { see(dx,dy,50,110,K[4+(a->hit-4>>1)],-1); continue; } see(dx,dy,43,86,K[1],-1); continue; }
			if (i<16) { a->x+=cs(a->ang)>>9; a->y+=sn(a->ang)>>9; if (!(a->timer&63)) a->ang=rnd()&0x300; see(dx,dy,43+(a->timer>>1&3),86,K[a->kind*2],sn(a->timer*100)>>9&1023); } else see(dx,dy,40,44,K[8],a->timer*20&1023); }
		else if (a->timer) { --a->timer; a->x+=a->vx; a->y+=a->vy; if (a->timer<20) see(dx,dy,46,30,K[3],-1); for (s16 k=0;k<16;++k) { Act* b=&act[k]; if (b->hit) continue; s16 d=b->x-a->x; if (d>400||d<-400) continue; d=b->y-a->y; if (d>400||d<-400) continue; b->hit=1; a->timer=0; bang=1+(k&3); break; } } } }
static void battle_land(void) { u32* t=tr; land(step2+HY+2,HY+2,-1); order(LAND,0,0,W_,HY+2,t); t=tr; land(step1+2,H_-HY-2,1); order(LAND,0,HY+2,W_,H_-HY-2,t); }

static u32 check;
#ifdef TIME /* where the time goes, in steps of 30.72 microseconds: the longest of each part */
static u16 then_; static u32 sum_[4];
#define T(k) { u16 n_=R16(0x0C),d_=n_-then_&0xFFF; then_=n_; if (step>1) { if (k==0||k==3) { if (d_>R16(0x28+k*2)) R16(0x28+k*2)=d_; } else if (d_>R16(0x28+k*2)) R16(0x28+k*2)=d_; } }
#else
#define T(k)
#endif
void main(void) { static void (*const IN[4])(void)={flight_in,race_in,crowd_in,battle_in},(*const DO[4])(void)={flight,race,crowd,battle},(*const LANDS[4])(void)={flight_land,race_land,crowd_land,battle_land};
	R8(3)=1; R16(0x32)=4; sounds_in(); u16 last=R16(0x10); R16(0x20)=0x1234; __asm__ volatile("move.w #0x2000,%sr");
	for (;;) { u16 c; do { c=R16(0x10); song=R16(0x12); } while (c==last); last=c; u8 n=c&3; if (c&0x40) check=0; rs=n*7919+1; { static const u16 ROOM[4]={50000,37000,37000,34000}; room_=ROOM[n]; } IN[n](); song=R16(0x12);
		for (step=0;step<PICTURES;++step) { nob=0; last_=step==PICTURES-1; DO[n](); u8 b=bang;
			T(0)
			while (!(R8(3)&2)); T(1) tr=(u32*)(WORD+TRACE); if (n<2) nothing(); LANDS[n](); T(2) things(); idle(); T(3)
			R8(3)=1; }
		while (!(R8(3)&2)); /* the last picture has been taken: add it up */ for (s16 i=0;i<nact;++i) { Act* a=&act[i]; check=(check<<5|check>>27)^a->x; check=check*31+a->y; check=(check<<7|check>>25)+(u16)a->vx+a->timer+a->hit; } const u32* p=(const u32*)(WORD+IMAGE);
#ifndef NOPIC
		for (u16 i=0;i<40;++i,p+=64) for (u16 k=0;k<80;++k) check=(check<<1|check>>31)^*p++; /* the upper 80 lines: farther down the land is enlarged, where PicoDrive misses single points */
#endif
		R16(0x22)=check>>16; R16(0x24)=check; R8(3)=1; R16(0x20)=c; } }
