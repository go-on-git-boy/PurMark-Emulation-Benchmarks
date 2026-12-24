/* Jaguar Benchmark, version 1. A game that plays itself the same way every time and counts its pictures.
   Made from nothing but this folder; needs no library. PART=0..3 repeats one scene. */
typedef unsigned char u8; typedef signed char s8; typedef unsigned short u16; typedef short s16; typedef unsigned long u32; typedef long s32;
typedef volatile u32 vu32; typedef volatile u16 vu16;
#include "font.h"
#include "gpu.h"
#include "dsp.h"
#include "assets.h"
#ifndef PART
#define PART -1
#endif
#define VERSION 2
#define STEPS 300          /* game steps in a scene, 30 a second */
#define SLOT 630           /* 60ths of a second for a scene */
#define INTRO 240
#define IL(a) (*(vu32*)(a))
#define IW(a) (*(vu16*)(a))
extern const u8 assets[]; void* memcpy(void*,const void*,u32); void* memset(void*,int,u32);
#define AS(n) ((const void*)(assets+A_##n))
#define ASW(n) ((const s16*)(assets+A_##n))
#define WHITE C_WHITE
#define GREY C_GREY
#define GOLD C_GOLD
#define FB0 0x100000
#define FB1 0x14B000       /* picture and depth take turns, 8 bytes each: 320 x 240 x 4 */
#define FAR 1180
static volatile u32 ticks; static u32 rs; static u32 rnd(void) { rs=rs*1103515245u+12345u; return rs>>8; }
static inline s32 mul(s32 a,s32 b) { return (s32)(s16)a*(s16)b; }
static inline s32 dv(s32 a,s32 b) { __asm__("divs.w %1,%0":"+d"(a):"dm"((s16)b)); return (s16)a; } /* answer has to fit 16 bits */
static inline s32 sn(int a) { return ASW(SINE)[a&255]; } static inline s32 cs(int a) { return ASW(SINE)[(a&255)+64]; }

/* ---- object lists: two are written in turn, the picture interrupt copies the finished one to where the chip reads it */
#define OLN 800
static u32 ol[2][OLN] __attribute__((aligned(32))),live[OLN] __attribute__((aligned(32))); static u32 *op; static int oln[2]; static volatile int olshow; static int olb; static int vtop;
static void olink(u32 hi,u32 lo,const u32* next) { u32 a=(u32)live+(u32)((const u8*)next-(const u8*)ol[olb]); op[0]=hi|a>>11; op[1]=(a<<21)|lo; }
static void obegin(void) { op=ol[olb]; for (int i=0;i<2;i++) { /* above and below the picture: stop */ u32* stop=ol[olb]+6; olink(0,(u32)(i?1:2)<<14|(u32)(i?vtop:vtop+479)<<3|3,stop); op+=2; } olink(0,3|0x7ff<<3|1<<14,op+4); op+=2; op[0]=0; op[1]=4; op+=2; }
static void obj(const void* d,int x,int y,int h,int depth,int pitch,int dw,int iw,int index,int flags,int first) { /* flags: 1 mirror, 2 add, 4 see-through */
	if (y<0) { d=(const u8*)d+(-y)*dw*8; h+=y; y=0; } if (y+h>240) h=240-y; if (h<=0) return; if ((op-ol[olb])&2) { op[0]=0; op[1]=3|0x7ff<<3|1<<14; /* never above line 2047: goes on */ olink(0,3|0x7ff<<3|1<<14,op+2); op+=2; }
	olink(((u32)d&0xfffff8)<<8,(u32)h<<14|(u32)(vtop+y*2)<<3,op+4); op+=2;
	op[0]=(u32)first<<17|(u32)flags<<13|(u32)index<<6|(u32)iw>>4; op[1]=(u32)iw<<28|(u32)dw<<18|(u32)pitch<<15|(u32)depth<<12|(x&0xfff); op+=2; }
static void sobj(const void* d,int x,int y,int h,int depth,int dw,int iw,int index,int flags,int sx,int sy) { /* scaled, 32 is full size; not above the picture */
	if (y<0||y>=240) return; while ((op-ol[olb])&6) { olink(0,3|0x7ff<<3|1<<14,op+2); op+=2; } olink(((u32)d&0xfffff8)<<8,(u32)h<<14|(u32)(vtop+y*2)<<3|1,op+8); op+=2;
	op[0]=(u32)flags<<13|(u32)index<<6|(u32)iw>>4; op[1]=(u32)iw<<28|(u32)dw<<18|1u<<15|(u32)depth<<12|(x&0xfff); op+=2; op[0]=0; op[1]=0x20ul<<16|(u32)sy<<8|sx; op+=2; op[0]=0; op[1]=4; op+=2; }
static void oend(void) { op[0]=0; op[1]=4; op+=2; oln[olb]=op-ol[olb]; olshow=olb; }

/* ---- sound: the picture interrupt plays the notes, the sound chip mixes 12 voices */
typedef struct { u32 at,step,loud,wave; } Voice; static int vol[12]; static u32 seqt; static u8 fx[3];
#define V ((volatile Voice*)X_V) 
#undef V
#define VO(i,k) IL(dsp_code_X_VOICES+(i)*16+(k)*4)
static const u32 note[12]={51391,54447,57685,61115,64749,68599,72678,77000,81579,86430,91569,97014}; /* times 1000: steps for the octave at 261 Hz */
static u32 pitch(int n) { u32 s=note[n%12]*1000; int o=n/12-5; return o>=0?s<<o:s>>-o; }
static void play(int v,int n,int wave,int l,int r,int loud) { VO(v,1)=n<0?0x38000000u:pitch(n); VO(v,3)=0xF1C000+wave*512; vol[v]=loud<<8; VO(v,2)=(u32)l<<16|r; }
static const u8 bass[8]={36,36,43,36,41,41,34,43}; static const u8 lead[32]={72,0,75,79,0,75,72,0,70,0,74,77,0,74,70,0,68,0,72,75,0,72,68,0,67,71,74,79,0,77,74,71};
static u8 pan[12];
static void sound(void) { u32 t=seqt++; int s=t/8;
	if (t%8==0) { if (!(s&1)) { play(0,bass[s>>3&7],2,8,8,60); pan[0]=8; } int n=lead[s&31]; if (n) { play(1+(s&1),n,3,5+(s&1)*6,11-(s&1)*6,34); pan[1+(s&1)]=5+(s&1)*6; }
		if (s%8==0) { int b=bass[s>>3&7]+24; for (int k=0;k<3;k++) { static const u8 c[3]={0,3,7}; play(3+k,b+c[k],1,8,8,20); pan[3+k]=4+k*4; } } if (s%4==2) { play(6,-1,4,8,8,26); pan[6]=8; } if (s%4==0) { play(7,31,0,8,8,90); pan[7]=8; } play(8,-1,4,4,12,8); pan[8]=11; }
	for (int i=0;i<3;i++) if (fx[i]) { play(9+i,fx[i]==1?88:fx[i]==2?50:-1,fx[i]==3?4:2,8,8,48); pan[9+i]=4+i*4; fx[i]=0; }
	for (int i=0;i<12;i++) { int d=i==0?240:i<3?200:i<6?60:i==7?1100:i==8?300:i==6?500:420; vol[i]-=d; if (vol[i]<0) vol[i]=0; int v=vol[i]>>8; VO(i,2)=(u32)(v*pan[i]>>1)<<16|(u32)(v*(16-pan[i])>>1); if (i==7) VO(7,1)-=VO(7,1)>>4; } }
void tick(void) { u32 n=oln[olshow],*d=live; const u32* s=ol[olshow]; for (n>>=1;n--;) { *d++=*s++; *d++=*s++; } ticks++; sound(); }

/* ---- blitter from the main processor, and the job list for the graphics processor */
static u32 job[1400],job2[1000],*jp,*js; static void jopen(u32* j) { jp=js=j; } static u32 done; static u32 fb;
static void bwait(void) { while (!(IL(0xF02238)&1)); }
#ifdef TIMES
static u32 tm[4],tl; static u32 now(void) { return ticks*524+(IW(0xF00006)&0x7ff); } static void lap(int i) { u32 n=now(); if (i>=0) tm[i]=(tm[i]*7+(n-tl)*8)>>3; tl=n; }
#else
#define lap(i)
#endif
static void gpu_go(void) { *jp++=0; while (IL(gpu_code_X_DONE)!=done); done++; IL(gpu_code_X_LIST)=(u32)js; }
static void gpu_wait(void) { while (IL(gpu_code_X_DONE)!=done); }
static u32* blits; static void bopen(void) { *jp++=2; blits=jp; *jp++=0; } static void bclose(void) { if (!*blits) jp=blits-1; }
static void band(int y,int h,u32 colour,int depth) { /* one colour over the whole width, and the depth behind it */ (*blits)++;
	jp[0]=fb; jp[1]=0x00004261; jp[2]=0; jp[3]=(u32)y<<16; jp[4]=1ul<<16|(u16)-320; for (int i=5;i<14;i++) jp[i]=0; jp[14]=(u32)h<<16|320; jp[15]=colour<<16|colour; jp[16]=0; jp[17]=0x00010200|(depth?0x20:0); jp+=18; }
static void stamp(const void* pic,int x,int y,int w,int h,int turn) { /* a 64 by 64 picture at x y (middle), turned and sized, 0 is see-through */
	if (w<2||h<2||x+w/2<=0||x-w/2>=320||y+h/2<=0||y-h/2>=240) return; s32 iw=dv(64*256,w)*256l,ih=dv(64*256,h)*256l; int x0=x-w/2,y0=y-h/2,x1=x0+w,y1=y0+h; s32 c=cs(turn),s=sn(turn);
	s32 ux=mul(c,iw>>6)>>8,vx=mul(s,iw>>6)>>8,uy=-(mul(s,ih>>6)>>8),vy=mul(c,ih>>6)>>8; int cx=x0<0?0:x0,cy=y0<0?0:y0; if (x1>320) x1=320; if (y1>240) y1=240; int n=x1-cx,m=y1-cy;
	s32 u=(32l<<16)+(cx-x)*ux+(cy-y)*uy,v=(32l<<16)+(cx-x)*vx+(cy-y)*vy,su=uy-n*ux,sv=vy-n*vx; (*blits)++;
	*jp++=(u32)pic; *jp++=0x00033020; *jp++=0x00400040; *jp++=(v&0xffff0000)|(u32)u>>16; *jp++=(sv&0xffff0000)|(u32)su>>16; *jp++=(u32)sv<<16|(su&0xffff); *jp++=(u32)v<<16|(u&0xffff); *jp++=(vx&0xffff0000)|(u32)ux>>16; *jp++=(u32)vx<<16|(ux&0xffff);
	*jp++=fb; *jp++=0x00014221; *jp++=0; *jp++=(u32)cy<<16|cx; *jp++=1ul<<16|(u16)-n; *jp++=(u32)m<<16|n; *jp++=0; *jp++=0; *jp++=0x09800F41; }
static u8 bits[64][16] __attribute__((aligned(8))),big[64][48] __attribute__((aligned(8)));
static void letters(void) { for (int c=0;c<64;c++) for (int r=0;r<12;r++) { int v=0; for (int i=0;i<8;i++) if (font[c][r]>>i&1) v|=128>>i; bits[c][r]=v; u32 w=0; for (int i=0;i<8;i++) if (v>>i&1) w|=3ul<<(i*2); big[c][r*4]=big[c][r*4+2]=w>>8; big[c][r*4+1]=big[c][r*4+3]=w; } }
static void text(int x,int y,int s,u16 colour,const char* t) { bwait(); IL(0xF02200)=fb; IL(0xF02204)=0x00014221; IL(0xF02208)=0x00F00140; IL(0xF02210)=1ul<<16|(u16)-8; IL(0xF02234)=1ul<<16|(u16)-8; IL(0xF02214)=0; IL(0xF02268)=(u32)colour<<16|colour; IL(0xF0226C)=(u32)colour<<16|colour;
	if (s==2) { IL(0xF02228)=0x00012000; IL(0xF02210)=1ul<<16|(u16)-16; IL(0xF02234)=1ul<<16|(u16)-16; for (;*t;t++,x+=14) { if (*t==' ') continue; bwait(); IL(0xF02224)=(u32)big[(*t-32)&63]; IL(0xF02230)=0; IL(0xF0220C)=(u32)y<<16|(x&0xffff); IL(0xF0223C)=24ul<<16|16; IL(0xF02238)=0x04010641; } }
	else if (s==1) { IL(0xF02228)=0x00011800; for (;*t;t++,x+=7) { if (*t==' ') continue; bwait(); IL(0xF02224)=(u32)bits[(*t-32)&63]; IL(0xF02230)=0; IL(0xF0220C)=(u32)y<<16|(x&0xffff); IL(0xF0223C)=12ul<<16|8; IL(0xF02238)=0x04010641; } }
	else for (;*t;t++,x+=7*s) { const u8* b=bits[(*t-32)&63]; for (int r=0;r<12;r++) for (int i=0,n;i<8;i+=n) { n=1; if (!(b[r]<<i&128)) continue; while (i+n<8&&(b[r]<<(i+n)&128)) n++; bwait(); IL(0xF0220C)=(u32)(y+r*s)<<16|(x+i*s); IL(0xF02210)=1ul<<16|(u16)-(n*s); IL(0xF0223C)=(u32)s<<16|n*s; IL(0xF02238)=0x00010240; } } }
static void bar(int x,int y,int w,int h,u16 c) { if (w<=0) return; bwait(); IL(0xF02200)=fb; IL(0xF02204)=0x00004221; IL(0xF0220C)=(u32)y<<16|x; IL(0xF02210)=1ul<<16|(u16)-w; IL(0xF02268)=(u32)c<<16|c; IL(0xF0226C)=(u32)c<<16|c; IL(0xF0223C)=(u32)h<<16|w; IL(0xF02238)=0x00010200; }

/* ---- bodies in space */
typedef s16 M3[9]; static M3 view; static s32 ex,ey,ez;
static void camera(s32 x,s32 y,s32 z,int yaw,int pit) { ex=x; ey=y; ez=z; s32 c=cs(yaw),s=sn(yaw),cp=cs(pit),sp=sn(pit); view[0]=c; view[1]=0; view[2]=-s; view[3]=-(mul(s,sp)>>14); view[4]=cp; view[5]=-(mul(c,sp)>>14); view[6]=mul(s,cp)>>14; view[7]=sp; view[8]=mul(c,cp)>>14; }
static void turned(M3 r,int yaw,int roll,int pit) { s32 c=cs(yaw),s=sn(yaw),cr=cs(roll),sr=sn(roll),cp=cs(pit),sp=sn(pit); s32 a=mul(sr,sp)>>14,b=mul(cr,sp)>>14; r[0]=(mul(c,cr)+mul(s,a))>>14; r[1]=(-mul(c,sr)+mul(s,b))>>14; r[2]=mul(s,cp)>>14; r[3]=mul(cp,sr)>>14; r[4]=mul(cp,cr)>>14; r[5]=-sp; r[6]=(-mul(s,cr)+mul(c,a))>>14; r[7]=(mul(s,sr)+mul(c,b))>>14; r[8]=mul(c,cp)>>14; }
static const s16 light[3]={-7000,-12800,-7400};
static int body(const u32* v,int nv,int nt,const u32* t,s32 x,s32 y,s32 z,const s16* r,int size,s32 reach,int bright) { /* 0 if it can't be seen */
	s32 dx=x-ex,dy=y-ey,dz=z-ez; if (dx>reach||dx<-reach||dz>reach||dz<-reach) return 0; s32 tz=(mul(dx,view[6])+mul(dy,view[7])+mul(dz,view[8]))>>14; if (tz<-size||tz>reach) return 0; s32 tx=(mul(dx,view[0])+mul(dz,view[2]))>>14; s32 lim=tz*5/8+size+size/2; if (tx>lim||tx<-lim) return 0; s32 ty=(mul(dx,view[3])+mul(dy,view[4])+mul(dz,view[5]))>>14;
	u32* j=jp; *j++=1; *j++=0; if (r) { for (int i=0;i<9;i+=3) for (int k=0;k<3;k++) *j++=(mul(view[i],r[k])+mul(view[i+1],r[k+3])+mul(view[i+2],r[k+6]))>>14; } else for (int i=0;i<9;i++) *j++=view[i];
	*j++=tx; *j++=ty; *j++=tz; for (int k=0;k<3;k++) *j++=r?(mul(light[0],r[k])+mul(light[1],r[k+3])+mul(light[2],r[k+6]))>>14:light[k]; *j++=bright; u32* h=j; (void)h; jp[1]=(u32)j; /* the four words about the body follow the job, jumped over by the next one */
	(void)nv; (void)nt; (void)t; (void)v; return 1; }
#define NBODY 160
static u32 heads[NBODY][4]; static int nhead;
static int show(const u32* v,int nv,int nt,const u32* t,s32 x,s32 y,s32 z,const s16* r,int size,s32 reach,int bright) { u32* j=jp; if (nhead>=NBODY||!body(v,nv,nt,t,x,y,z,r,size,reach,bright)) return 0; u32* h=heads[nhead++]; h[0]=nv; h[1]=nt; h[2]=(u32)v; h[3]=(u32)t; j[1]=(u32)h; jp=j+18; return 1; }
static int thing(u32 at,s32 x,s32 y,s32 z,const s16* r,int size,s32 reach,int bright) { const u32* p=(const u32*)(assets+at); return show(p+2,p[0],p[1],p+2+p[0]*3,x,y,z,r,size,reach,bright); }
static s32 height(s32 x,s32 z) { int i=(x+17920)>>9,j=(z+17920)>>9; if (i<0||j<0||i>69||j>69) return 0; return ASW(LANDH)[mul(j,71)+i]; }
static void land(s32 reach) { for (int j=0;j<10;j++) for (int i=0;i<10;i++) { const u32* p=(const u32*)(assets+A_LAND+(u32)(j*10+i)*A_LANDSIZE); show(p+2,64,98,p+2+192,(i*7l+3)*512+256-17920+0,0,(j*7l+3)*512+256-17920,0,2600,reach,54); } }
static void sky(int horizon) { bopen(); for (int k=0;k<15;k++) { int d=horizon-k*16; if (d<0) d=0; int q=d>170?170:d; u32 c=k*16<horizon-24?(C_SKY&0xff00)|(245-(q>>1)):C_HAZE; band(k*16,16,c,1); } bclose(); }

/* ---- the players */
typedef struct { s32 x,y,z; s16 vx,vy,yaw,roll,pit,kind,timer,hit; } Actor; static Actor act[48]; static int nact; static s32 bpos; static u32 step;
static M3 rot;
static s32 far2(s32 a,s32 b) { if (a<0) a=-a; if (b<0) b=-b; return a>b?a+b/2:b+a/2; }
static void fly_reset(int ships,int rocks) { nact=ships+rocks; for (int i=0;i<nact;i++) { Actor* a=&act[i]; int q=i*256/(i<ships?ships:rocks)*(i<ships?1:1); a->kind=i>=ships; a->yaw=q; if (a->kind) { a->x=mul(sn(i*61),9000)>>14; a->z=mul(cs(i*61),9000)>>14; a->y=-2100-(s32)(rnd()%1500); a->vx=(rnd()&3)+1; } else { a->x=mul(sn(q>>3),8200+i*300)>>14; a->z=mul(cs(q>>3),8200-i*260)>>14; a->y=-1900; } a->timer=rnd()&63; } }
static void fly(int ships) { for (int i=0;i<nact;i++) { Actor* a=&act[i]; if (a->kind) { a->yaw+=a->vx; a->pit+=2; a->roll+=1; a->x+=sn(i*37)>>10; a->z+=cs(i*37)>>10; if (a->x>12000) a->x=-12000; if (a->x<-12000) a->x=12000; if (a->z>12000) a->z=-12000; if (a->z<-12000) a->z=12000; if (a->hit) a->hit--; continue; }
		/* ships go round the middle, turn away from others, follow the ground, aim at the nearest rock */ int want; s32 r=far2(a->x,a->z); int out=mul(sn(a->yaw),a->x>>2)+mul(cs(a->yaw),a->z>>2)>0; s32 side=mul(cs(a->yaw),a->x>>2)-mul(sn(a->yaw),a->z>>2); want=0; if (r>8800&&out) want=side>0?-3:3; if (r<5600) want=side>0?1:-1; s32 best=1l<<30; Actor* near=0;
		for (int k=0;k<nact;k++) { Actor* b=&act[k]; if (b==a) continue; s32 d=far2(b->x-a->x,b->z-a->z); if (!b->kind&&d<1500) { s32 s=mul(cs(a->yaw),(b->x-a->x))-mul(sn(a->yaw),(b->z-a->z)); want+=s>0?-1:1; } if (b->kind&&d<best) { best=d; near=b; } }
		if (near&&best<5200&&!near->hit&&--a->timer<0) { near->hit=24; a->timer=20+(rnd()&31); fx[i%3]=3; } int rr=want*7; a->roll+=(rr>a->roll)-(rr<a->roll); a->roll+=(rr>a->roll)-(rr<a->roll); a->yaw+=want; s32 g=-height(a->x+(sn(a->yaw)>>4),a->z+(cs(a->yaw)>>4))-900-i*120; s32 dy=(g-a->y)>>4; if (dy>60) dy=60; if (dy<-60) dy=-60; a->y+=dy; a->pit=dy>>2; a->x+=sn(a->yaw)*3>>9; a->z+=cs(a->yaw)*3>>9; } (void)ships; }
static void fly_show(int ships,s32 reach) { Actor* f=&act[0]; int yaw=f->yaw+((sn(step)*20)>>14); s32 x=f->x-(sn(yaw)*21>>8),z=f->z-(cs(yaw)*21>>8),y=f->y-420,g=-height(x,z)-500; if (y>g) y=g; camera(x,y,z,yaw,8); sky(120-36+8); land(reach); gpu_go(); jopen(job2);
	for (int i=0;i<nact;i++) { Actor* a=&act[i]; turned(rot,a->yaw,a->roll,a->pit); thing(a->kind?A_ROCK:A_SHIP,a->x,a->y,a->z,rot,600,reach,a->hit?190:60); } for (int i=0;i<6;i++) { s32 tx=mul(sn(i*43+9),7300)>>14,tz=mul(cs(i*43+9),7300)>>14; thing(A_TOWER,tx,-height(tx,tz)+100,tz,0,2400,reach,60); } (void)ships; }
static int spot(s32 x,s32 y,s32 z,int* sx,int* sy,int size) { s32 dx=x-ex,dy=y-ey,dz=z-ez; if (dx>16000||dx<-16000||dz>16000||dz<-16000) return 0; s32 tz=(mul(dx,view[6])+mul(dy,view[7])+mul(dz,view[8]))>>14; if (tz<300) return 0; s32 tx=(mul(dx,view[0])+mul(dz,view[2]))>>14,ty=(mul(dx,view[3])+mul(dy,view[4])+mul(dz,view[5]))>>14; if (tx>tz||tx<-tz||ty>tz||ty<-tz) return 0; *sx=160+dv(tx*256,tz); *sy=120+dv(ty*256,tz); return dv(size*256l,tz); }

static s16 wood[64][2]; static void way(s32 at,int side,s32* x,s32* y,s32* fx_,s32* fy);
static void race_reset(void) { nact=12; for (int i=0;i<nact;i++) { Actor* a=&act[i]; a->x=(i*7+4)*4096l; a->y=((int)(rnd()%24)-12)*16; a->vx=700+(rnd()%500); a->kind=i%3; } bpos=0; for (int i=0;i<64;i++) { s32 x,y,a,b; way((s32)i<<14,(i&1)?-470-(i*37&127):470+(i*53&127),&x,&y,&a,&b); wood[i][0]=x; wood[i][1]=y; } }
static void way(s32 at,int side,s32* x,s32* y,s32* fx_,s32* fy) { /* place on the track, 1/16 squares; at: 4096 for each of 256 points */ int i=at>>12&255,k=(i+1)&255; s32 f=at&4095; const s16* w=ASW(WAY); s32 ax=w[i*2],ay=w[i*2+1],bx=w[k*2],by=w[k*2+1]; s32 dx=bx-ax,dy=by-ay,l=far2(dx,dy); if (l<1) l=1; *fx_=dv(dx<<13,l)*2; *fy=dv(dy<<13,l)*2; *x=ax+(mul(dx,f)>>12)-(mul(*fy,side)>>14); *y=ay+(mul(dy,f)>>12)+(mul(*fx_,side)>>14); }
static void race(void) { bpos+=1100+(sn(step)>>6); for (int i=0;i<nact;i++) { Actor* a=&act[i]; int slow=0; for (int k=0;k<nact;k++) { Actor* b=&act[k]; if (b==a) continue; s32 d=(b->x-a->x)&0xfffff; if (d<9000) { int s=b->y-a->y; if (s<120&&s>-120) { slow=1; a->y+=s>0?-5:5; } } } if (a->y>220) a->y=220; if (a->y<-220) a->y=-220; a->vy+=slow?-30:12; if (a->vy>300) a->vy=300; if (a->vy<-300) a->vy=-300; a->x=(a->x+a->vx+a->vy+(slow?0:200))&0xfffff; if (slow&&!a->hit) { a->hit=30; fx[1]=2; } if (a->hit) a->hit--; } }
typedef struct { s32 d; s16 x,y,s,k; } Spr; static Spr spr[80]; static int nspr;
static void put(s32 wx,s32 wy,s32 cx,s32 cy,s32 dx,s32 dy,int size,int kind) { s32 rx=wx-cx,ry=wy-cy; if (rx>3000||rx<-3000||ry>3000||ry<-3000) return; s32 d=(mul(rx,dx)+mul(ry,dy))>>14,l=(-mul(rx,dy)+mul(ry,dx))>>14; if (d<200||d>3000||l>d||l<-d||nspr>=80) return; Spr* s=&spr[nspr++]; s->d=d; s->x=160+dv(l*256,d); s->y=90+dv(16*16*256l,d); s->s=dv(size*256l,d); s->k=kind; }
static void race_show(void) { s32 cx,cy,dx,dy,x,y,a,b; way(bpos,0,&cx,&cy,&dx,&dy); way(bpos+9000,0,&x,&y,&a,&b); dx=(dx+a)>>1; dy=(dy+b)>>1; { s32 l=far2(dx,dy); dx=dv(dx<<13,l)*2; dy=dv(dy<<13,l)*2; if (dx>16383) dx=16383; if (dy>16383) dy=16383; }
	bopen(); for (int k=0;k<6;k++) band(k*16,16,(C_SKY&0xff00)|(150+k*20),0); band(96,144,C_GRASS,0); bclose();
	/* the ground */ *jp++=3; *jp++=(u32)AS(MAP); *jp++=94; *jp++=240; *jp++=90; *jp++=65536; *jp++=cx<<12; *jp++=cy<<12; *jp++=dy; *jp++=dx; *jp++=fb;
	nspr=0; for (int i=0;i<nact;i++) { way(act[i].x,act[i].y,&x,&y,&a,&b); put(x,y,cx,cy,dx,dy,190,act[i].kind); } for (int i=0;i<64;i++) { put(wood[i][0],wood[i][1],cx,cy,dx,dy,360,3); }
	for (int i=1;i<nspr;i++) { Spr t=spr[i]; int k=i; while (k>0&&spr[k-1].d<t.d) { spr[k]=spr[k-1]; k--; } spr[k]=t; } bopen(); for (int i=0;i<nspr;i++) { Spr* s=&spr[i]; static const u32 p[4]={A_CAR0,A_CAR1,A_CAR2,A_TREE}; stamp(assets+p[s->k],s->x,s->y-s->s/2,s->s,s->s,0); } stamp(assets+A_CAR0,160+(sn(step*2)>>10),205,76,76,(sn(step*2)>>11)&255); bclose(); }

static void crowd_reset(void) { nact=44; for (int i=0;i<nact;i++) { Actor* a=&act[i]; a->x=(s32)(rnd()%300)<<8; a->y=(s32)(rnd()%180)<<8; a->vx=(int)(rnd()%700)-350; a->vy=0; a->kind=i<28?0:i<36?1:2; a->roll=rnd()&3; a->timer=rnd()&31; } bpos=0; }
static void crowd(void) { bpos+=3; for (int i=0;i<nact;i++) { Actor* a=&act[i]; a->x+=a->vx; if (a->x<-24*256) a->x=320*256; if (a->x>320*256) a->x=-24*256; if (a->kind==0) { a->vy+=70; a->y+=a->vy; int floor=(150+(i&3)*14)<<8; if (a->y>floor) { a->y=floor; a->vy=-(int)(900+(rnd()&1023)); } a->timer++; } else { a->timer++; a->y=((90+(i&7)*6)<<8)+mul(sn(a->timer*3+i*20),60)/64*(a->kind); }
		if (a->hit) a->hit--; for (int k=i+1;k<nact;k++) { Actor* b=&act[k]; s32 dx=b->x-a->x,dy=b->y-a->y; if (dx<5000&&dx>-5000&&dy<5000&&dy>-5000&&!a->hit&&!b->hit) { int v=a->vx; a->vx=b->vx; b->vx=v; a->hit=b->hit=20; if (!(k&7)) fx[0]=1; } } } }
static void crowd_show(void) { /* three layers, 44 figures, writing on top; all by the object processor */ static const u32 l[3]={A_SKY,A_HILLS,A_EARTH}; static const u8 ly[3]={0,100,176},lh[3]={240,128,64}; for (int k=0;k<3;k++) { int s=(bpos>>(2-k))&511; int b=s>>3; obj(assets+l[k]+b*8,-(s&7),ly[k],lh[k],3,1,64,64-b<41?64-b:41,0,k?4:0,0); if (64-b<41) obj(assets+l[k],(64-b)*8-(s&7),ly[k],lh[k],3,1,64,41-(64-b),0,k?4:0,0);
		if (k==1) for (int i=28;i<nact;i++) { Actor* a=&act[i]; if (a->kind==1) sobj(assets+A_GEM+(u32)(a->timer>>2&3)*1024,a->x>>8,(a->y>>8)-20,32,3,4,4,0,4,24+(i&3)*10,24+(i&3)*10); } }
	for (int i=0;i<28;i++) { Actor* a=&act[i]; int m=a->vx<0; obj(assets+A_CRITTER+(u32)(a->timer>>1&7)*512,(a->x>>8)+(m?31:0),a->y>>8,32,2,1,2,2,(8+(a->roll)*8),4|m,0); } for (int i=36;i<nact;i++) { Actor* a=&act[i]; obj(assets+A_GLOW,a->x>>8,a->y>>8,32,4,1,8,8,0,6,0); } }

/* ---- numbers and pages */
static char* num(char* p,s32 v,int w) { p+=w; char* e=p; *p=0; do { *--p='0'+v%10; v/=10; w--; } while (v&&w>0); while (w-->0) *--p=' '; return e; }
static void tenth(char* s,s32 v) { num(s,v/10,3); s[3]='.'; s[4]='0'+v%10; s[5]=0; }
typedef struct { u32 pics,low,ticks,check; } Result; static Result res[4]; static u16 kept[8]; static u32 check; static int runs;
static u32 mixin(u32 h,const void* p,u32 n) { const u8* b=p; while (n--) h=(h^*b++)*16777619u; return h; }
static void ee_out(u32 v,int n) { while (n--) { IW(0xF14800)=v>>n&1; for (volatile int i=0;i<4;i++); } }
static void ee_cs(void) { (void)IW(0xF15000); for (volatile int i=0;i<4;i++); }
static u16 ee_read(int a) { ee_cs(); ee_out(0x180|a,9); u16 v=0; for (int i=0;i<16;i++) { (void)IW(0xF14800); for (volatile int k=0;k<4;k++); v=v<<1|(IW(0xF14000)&1); } return v; }
static void ee_write(int a,u16 v) { ee_cs(); ee_out(0x130,9); ee_cs(); ee_out(0x140|a,9); ee_out(v,16); ee_cs(); for (long i=0;i<9000&&!(IW(0xF14000)&1);i++); ee_cs(); ee_out(0x100,9); }
/* kept: mark, runs, check high, check low, game FPS in tenths of the last run, sum */
static void load(void) { u16 s=0x4A42; for (int i=0;i<6;i++) { kept[i]=ee_read(i); if (i<5) s=s*31+kept[i]; } if (kept[0]!=0x4A01||kept[5]!=s) memset(kept,0,sizeof kept); runs=kept[1]; }
static u32 lastcheck; static u16 lastfps;
static void finish(void) { u32 h=2166136261u; s32 sum=0; for (int i=0;i<4;i++) { h=mixin(h,&res[i].check,4); sum+=res[i].ticks?(s32)(res[i].pics*5994/res[i].ticks/10):0; } check=h; lastcheck=(u32)kept[2]<<16|kept[3]; lastfps=kept[4]; runs=kept[1]+1; kept[0]=0x4A01; kept[1]=runs; kept[2]=h>>16; kept[3]=h; kept[4]=(sum+2)/4; u16 s=0x4A42; for (int i=0;i<5;i++) s=s*31+kept[i]; kept[5]=s; for (int i=0;i<6;i++) if (ee_read(i)!=kept[i]) ee_write(i,kept[i]); }
static void hex(char* s,u32 v) { for (int i=0;i<8;i++) s[i]="0123456789ABCDEF"[v>>(28-i*4)&15]; s[8]=0; }
static void intro(void) { char s[24]; bopen(); band(0,240,C_NIGHT,0); bclose(); gpu_go(); gpu_wait(); text(28,40,3,WHITE,"JAGUAR"); text(28,78,3,GOLD,"BENCHMARK"); text(29,122,1,GREY,"FOUR SCENES, 10 SECONDS EACH."); text(29,136,1,GREY,"IT PLAYS BY ITSELF, NOTHING TO PRESS."); text(29,156,1,WHITE,"THIS CONSOLE HAS NO CLOCK: TAKE THE TIME"); text(29,168,1,WHITE,"FROM THE FIRST SCENE TO THE RESULTS."); text(29,206,1,GREY,"RUNS SO FAR"); num(s,runs,4); text(120,206,1,WHITE,s); text(214,206,1,GREY,"VERSION 2"); }
static void results(const char* const* name) { char s[40]; bopen(); band(0,240,C_NIGHT,0); bclose(); gpu_go(); gpu_wait(); text(20,16,2,WHITE,"RESULT"); text(20,44,1,GREY,"SCENE      GAME FPS  LOWEST"); for (int i=0;i<4;i++) { int y=58+i*13; Result* q=&res[i]; text(20,y,1,WHITE,name[i]); tenth(s,q->ticks?(s32)(q->pics*5994/q->ticks/10):0); text(97,y,1,GOLD,s); num(s,q->low,3); text(172,y,1,WHITE,s); }
	text(20,116,1,GREY,"YOUR TIME FOR THE SCENES, IN SECONDS"); static const u8 sec[7]={42,45,50,60,70,85,105}; text(20,130,1,GREY,"TIME"); text(20,143,1,GREY,"SPEED"); text(20,156,1,GREY,"SCORE"); for (int i=0;i<7;i++) { int x=66+i*34; num(s,sec[i],3); text(x,130,1,WHITE,s); num(s,i?4204/sec[i]:100,3); text(x,143,1,WHITE,s); num(s,i?42042l/sec[i]:1000,4); text(x-7,156,1,GOLD,s); }
	text(20,178,1,GREY,"SAME RUN CHECK"); hex(s,check); text(132,178,1,WHITE,s); text(20,191,1,GREY,"RUN BEFORE"); if (lastcheck) { hex(s,lastcheck); text(132,191,1,WHITE,s); text(202,191,1,lastcheck==check?GREY:GOLD,lastcheck==check?"THE SAME":"DIFFERENT"); } else text(132,191,1,WHITE,"NONE"); text(20,204,1,GREY,"RUNS SO FAR"); num(s,runs,8); text(132,204,1,WHITE,s); text(20,222,1,GREY,"FINISHED. THESE NUMBERS STAY HERE."); }
static void hud(int part,const char* name) { char s[12]; if (part==2) { /* only writing in this picture, the rest is see-through */ bopen(); band(0,240,0,0); bclose(); gpu_go(); gpu_wait(); } text(12,12,1,GREY,"STEP"); num(s,step,3); text(44,12,1,WHITE,s); bar(200,14,106,8,C_DARK); bar(202,16,102-(int)(step/3),4,part&1?C_ORANGE:C_GREEN); text(12,206,2,WHITE,name); num(s,part+1,1); memcpy(s+1," OF 4",6); text(222,206,2,GOLD,s); }

int main(void) {
	IL(0xF0210C)=0x00070007; IL(0xF1A10C)=0x00070007; IL(0xF02114)=0; IL(0xF1A114)=0; IW(0xF14000)=0x0100; bwait();
	{ int ntsc=IW(0xF14002)&0x10; int w=ntsc?1409:1381,mid=ntsc?823:843,vm=ntsc?266:322; vtop=vm-240; IW(0xF00038)=mid-w/2+4; IW(0xF0003A)=mid-w/2+4; IW(0xF0003C)=(w/2-1)|0x400; IW(0xF00046)=vtop; IW(0xF00048)=vm+240; IW(0xF0004E)=vm+241; }
	IL(0xF0002A)=0; IW(0xF00058)=0; for (int i=0;i<256;i++) IW(0xF00400+i*2)=((const u16*)AS(CLUT))[i];
	letters(); load(); olb=0; obegin(); oend(); olb=1; { u32 n=oln[0]; for (u32 i=0;i<n;i++) live[i]=ol[0][i]; } { u32 a=(u32)live; IL(0xF00020)=a<<16|a>>16; } IW(0xF00038)=189; IW(0xF0003A)=189; IW(0xF0003C)=0x670; /* 320 columns in the middle of the TV's 352 */ IW(0xF00028)=0x6C1;
	for (u32 i=0;i<sizeof gpu_code/4;i++) IL(gpu_code_at+i*4)=gpu_code[i]; for (u32 i=sizeof gpu_code/4;i<1024;i++) IL(gpu_code_at+i*4)=0; for (u32 i=0;i<sizeof dsp_code/4;i++) IL(dsp_code_at+i*4)=dsp_code[i]; for (int i=0;i<640;i++) IL(0xF1C000+i*4)=((const u32*)AS(WAVES))[i]; for (int i=0;i<12;i++) { VO(i,0)=0; VO(i,1)=0; VO(i,2)=0; VO(i,3)=0xF1C000; }
	IL(0xF02110)=gpu_code_at; IL(0xF02114)=1; IL(0xF1A110)=dsp_code_at; IL(0xF1A114)=1; IW(0xF000E0)=0x0101; __asm__ volatile("move.w #0x2000,%sr");
	static const char* const name[4]={"FLIGHT","RACE","CROWD","BATTLE"}; int part=PART<0?0:PART,cur=-1,fin=0,b=0; u32 start=ticks,last=ticks,e0=0,ep=0,drawn=0; step=0;
	for (;;) {
		int show_=PART<0&&cur<0&&ticks<INTRO; if (!fin&&!show_&&(cur<0||(step>=STEPS&&(PART>=0||ticks-start>=SLOT)))) { if (cur>=0&&PART<0&&++part==4) { part=3; fin=1; finish(); } if (!fin) { cur=part; start=ticks; drawn=0; step=0; ep=0; e0=ticks; rs=77+part; memset(act,0,sizeof act); seqt=0; res[part].low=999; if (part==0) fly_reset(4,5); if (part==1) race_reset(); if (part==2) crowd_reset(); if (part==3) fly_reset(5,9); } }
		if (!show_&&!fin&&step<STEPS) { if (part==1) race(); else if (part==2) crowd(); else fly(4); }
		lap(0); fb=b?FB1:FB0; jopen(job); nhead=0; *jp++=4; *jp++=fb; olb=!olshow; obegin(); int only=0; int stay=(fin&&only);
		if (show_) intro(); else if (fin) results(name); else { if (part==0) fly_show(4,7600); if (part==1) race_show(); if (part==3) { fly_show(5,6000); bopen(); for (int i=0;i<nact;i++) if (act[i].hit) { int x,y,s=spot(act[i].x,act[i].y,act[i].z,&x,&y,1100+act[i].hit*60); if (s>4) stamp(AS(BLAST),x,y,s>300?300:s,s>300?300:s,step*5+i*40); } for (int i=0;i<10;i++) { int q=(step*3+i*25)&255; stamp(AS(BLAST),40+i*27,190-(q>>1),20+(q>>3),20+(q>>3),q*2); } bclose(); }
			if (part!=2) { lap(1); gpu_go(); gpu_wait(); lap(2); jopen(job); } hud(part,name[part]);
#ifdef TIMES
	for (int i=0;i<4;i++) { char s[12]; num(s,tm[i]/8,6); text(12+i*50,30,1,WHITE,s); }
#endif
	}
		if (part==2&&!show_&&!fin) { crowd_show(); obj((void*)fb,0,0,240,4,2,160,80,0,4,0); } else obj((void*)fb,0,0,240,4,2,160,80,0,0,0);
		if (part==3&&!show_&&!fin) for (int i=0;i<16;i++) { int q=step*2+i*16; obj(assets+A_GLOW,160+(mul(cs(q),130)>>14)-16,110+(mul(sn(q*2),70)>>14)-16,32,4,1,8,8,0,6,0); } (void)stay;
		bwait(); lap(3); while (ticks-last<2); oend(); { u32 t=ticks; while (ticks==t); } last=ticks-1; b^=1; lap(-1);
		if (step<STEPS&&!fin&&!show_) { drawn++; step++; Result* q=&res[part]; if (ticks-e0>=60) { u32 n=(drawn-ep)*60/(ticks-e0); if (n<q->low) q->low=n; e0=ticks; ep=drawn; } if (step==STEPS) { q->pics=drawn; q->ticks=ticks-start; q->check=mixin(mixin(2166136261u,act,sizeof act),&bpos,4); } }
	}
}
