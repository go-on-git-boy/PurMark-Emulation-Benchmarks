/* Saturn Benchmark, PurMark Emulation Benchmarks: four scenes that always play the same, for the Sega Saturn. It uses the hardware only: no library and no function of the console's start program.
   Every scene is 600 steps, 60 a second; each step is one picture. What is seen follows the Dreamcast version.
   Both SH-2 processors turn and sort everything, the first picture chip (VDP1) draws it, the second (VDP2) adds the sky and the light of the lamps, the music is track 2 of the disc. */
typedef unsigned u32; typedef volatile unsigned vu32; typedef unsigned short u16; typedef volatile unsigned short vu16; typedef unsigned char u8; typedef volatile unsigned char vu8; typedef signed char s8; typedef short s16; typedef int s32; typedef long long s64;
#include "data.h"
#ifndef PART
#define PART -1
#endif
#define CONSOLE "SEGA SATURN"
#include "load.h"
#define STEPS_ 600
#define R8(a) (*(vu8*)(a))
#define R16(a) (*(vu16*)(a))
#define R32(a) (*(vu32*)(a))
#define RAW(p) (*(volatile __typeof__(p)*)((u32)&(p)|0x20000000)) /* past the cache: what the other processor sees */
#define V1(r) R16(0x25D00000+(r))
#define V2(r) R16(0x25F80000+(r))
#define SCU(r) R32(0x25FE0000+(r))
#define VRAM1 0x25C00000
#define VRAM2 0x25E00000
#define CRAM 0x25F00000
#define PICS 0x00200000 /* the second file of the disc lies here */
void* memset(void* d,int c,u32 n) { u8* p=d; while (n--) *p++=c; return d; }
void* memcpy(void* d,const void* s,u32 n) { u8* p=d; const u8* q=s; while (n--) *p++=*q++; return d; }
static void copy32(u32 d,const void* s,u32 n) { vu32* p=(vu32*)d; const u32* q=s; for (n>>=2;n--;) *p++=*q++; }

/* ---- numbers ---- */
#define DVSR R32(0xFFFFFF00)
#define DVDNT R32(0xFFFFFF04)
#define DVH R32(0xFFFFFF10)
#define DVL R32(0xFFFFFF14)
#define SPLIT(a,b) (DVSR=(b),DVDNT=(a)) /* begin to divide; the result is read later */
static inline s32 quo(s32 a,s32 b) { SPLIT(a,b); return DVDNT; }
typedef struct { s16 m[9],pad; s32 t[3]; } M; typedef struct { s16 w[12]; s32 h,ox,oy; } Rows; /* far, across, down */
/* x / 4096 and x / 256 for results of 16 bits: these processors shift by 2, 8 and 16 only */
#define S12(x) ((s32)(s16)((u32)(x)<<4>>16))
#define S8(x) ((s32)(s16)((u32)(x)<<8>>16))
static inline s32 ab(s32 a) { return a<0?-a:a; }
static int root(u32 v) { u32 r=0,b=1u<<30; while (b>v) b>>=2; while (b) { if (v>=r+b) { v-=r+b; r=(r>>1)+b; } else r>>=1; b>>=2; } return r; }
static inline s32 isin(int a) { return sint[a&1023]; } static inline s32 icos(int a) { return sint[(a&1023)+256]; }
static u32 rs; static u32 rnd(void) { rs=rs*1103515245u+12345u; return rs>>16; }

/* ---- the lists for the first picture chip: made in the main memory by both processors, then sent. Two in the main memory, two in the picture memory ---- */
#define NC 1200 /* orders for each processor */
#define NG 800  /* tables with a light for each corner */
#define ADR_C(b,cpu) (0x100+((b)*2+(cpu))*NC*32)
#define ADR_G(b,cpu) (0x100+4*NC*32+((b)*2+(cpu))*NG*8)
#define ADR_L (0x100+4*NC*32+4*NG*8) /* 256 sets of 16 colours, made while the game runs */
#if ADR_L+0x2000 != T0
#error the picture memory is shared out in another way in pack.py
#endif
#define OTN 1392
#define FAR 16 /* 0 to 15: letters and bars; from FAR on: the scene */
typedef struct { u32 c[2][NC*8]; u16 g[2][NG][4]; } List; static List list[2] __attribute__((aligned(16)));
static u32 ot[OTN+4]; static u16 tail[OTN+4][2]; static int buf;
/* the fast two kilobytes inside each processor: both have their own at the same address */
typedef struct { u32 xy[128],z[128]; Rows w; u32* c; u16 (*g)[4]; const M* rot; u16 at,ga,left,gleft,id,pad; u32 junk[8]; u16 gjunk[4]; } Own;
#define C ((Own*)0xC0000000)
#define sxy ((u32*)0xC0000000)
#define NEAR_Z (110<<12)
void points(const V3* p,int n,u32* xy,const Rows* w);
static inline u32* cmd(int z) { Own* o=C; if (!o->left) return o->junk; o->left--; u32* c=o->c; int a=o->at; o->c=c+8; o->at=a+4; u16* h=(u16*)&ot[z]+o->id; u32 was=*h; *h=a; if (!was) tail[z][o->id]=a; c[0]=was; return c; }
static inline u16* corners(u32* c) { Own* o=C; if (!o->gleft) return o->gjunk; o->gleft--; c[7]=(u32)o->ga++<<16; return *o->g++; }
#define XY(x,y) ((u32)(x)<<16|((y)&0xFFFF))
static inline u16 c15(u32 c) { return 0x8000|(c>>3&31)|(c>>11&31)<<5|(c>>19&31)<<10; }
#define SOLID 0x00C0 /* no holes, no end marks */
#define HOLES 0x0080
#define MESH 0x0100
#define DARK 0x0001 /* halves what is there */
#define HALF 0x0003 /* see-through */
/* is all of it outside on one side? or so far outside that the chip can't count that far? Both halves of a place at once */
static inline int out4(u32 a,u32 b,u32 c,u32 d) { const u32 K=319u<<16|223; return (((a&b&c&d)|((K-a)&(K-b)&(K-c)&(K-d)))&0x80008000)|(((a+0x04000400)|(b+0x04000400)|(c+0x04000400)|(d+0x04000400))&0xF800F800); }
static inline s32 facing(u32 a,u32 b,u32 c) { s32 ax=(s32)a>>16,ay=(s16)a; return (s32)(s16)(((s32)b>>16)-ax)*(s16)((s16)c-ay)-(s32)(s16)((s16)b-ay)*(s16)(((s32)c>>16)-ax); }
static inline int depth(int z) { z=FAR+(z>>3); return z>OTN-4?OTN-4:z; }
/* corners a b c d go around, beginning at the top left of the picture */
static inline void t4(int z,u32 a,u32 b,u32 c,u32 d,int lut,const Tile* t,int mode) { u32* q=cmd(z); q[0]|=0x10020000; q[1]=(u32)(0x0008|mode)<<16|lut; q[2]=(u32)t->at<<16|t->size; q[3]=a; q[4]=b; q[5]=c; q[6]=d; }
static inline void gt4(int z,u32 a,u32 b,u32 c,u32 d,int lut,const Tile* t,int ga,int gb,int gc,int gd) { u32* q=cmd(z); q[0]|=0x10020000; q[1]=(u32)(0x000C|SOLID)<<16|lut; q[2]=(u32)t->at<<16|t->size; q[3]=a; q[4]=b; q[5]=c; q[6]=d; u16* g=corners(q); g[0]=ga; g[1]=gb; g[2]=gc; g[3]=gd; }
static inline void p4(int z,u32 a,u32 b,u32 c,u32 d,int col,int mode) { u32* q=cmd(z); q[0]|=0x10040000; q[1]=(u32)(SOLID|mode)<<16|col; q[3]=a; q[4]=b; q[5]=c; q[6]=d; }
static inline void g4(int z,u32 a,u32 b,u32 c,u32 d,int ga,int gb,int gc,int gd) { u32* q=cmd(z); q[0]|=0x10040000; q[1]=(u32)(SOLID|4)<<16|0xC210; q[3]=a; q[4]=b; q[5]=c; q[6]=d; u16* g=corners(q); g[0]=ga; g[1]=gb; g[2]=gc; g[3]=gd; }
static inline void line(int z,u32 a,u32 b,int col) { u32* q=cmd(z); q[0]|=0x10060000; q[1]=(u32)SOLID<<16|col; q[3]=a; q[4]=b; }

/* ---- colours: a picture in another colour gets its own 16 colours. 0x808080: as it was painted. Only the first processor makes them ---- */
static u32 lutkey[256]; static int lutn;
static int lut_for(int cell,u32 c) { int r=(c&255)+4>>3,g=(c>>8&255)+4>>3,b=(c>>16&255)+4>>3; u32 key=(u32)(cell+1)<<18|r<<12|g<<6|b; int i=(key*0x9E3779B1u)>>24; for (int n=0;n<40;n++,i=i+1&255) { if (lutkey[i]==key) break; if (!lutkey[i]&&lutn<240) { lutkey[i]=key; lutn++; vu16* p=(vu16*)(VRAM1+ADR_L+i*32); const u16* q=CPAL+cell*16; int glow=cell==7||cell==11||cell==16||cell==20; for (int k=0;k<16;k++) { u32 v=q[k]; int R=v&31,G=v>>5&31,B=v>>10&31; if (!k&&!v||glow&&R+G+B<20) { p[k]=0; continue; } R=R*r>>4; G=G*g>>4; B=B*b>>4; p[k]=0x8000|(R>31?31:R)|(G>31?31:G)<<5|(B>31?31:B)<<10; } break; } } return (ADR_L>>3)+i*4; }
/* the light of one corner: how much the picture gets lighter or darker there than with the colour base */
static u16 off_(int cell,u32 c,u32 base) { int o=0; for (int k=0;k<3;k++) { int v=16+(((int)(c>>k*8&255)-(int)(base>>k*8&255))*CMEAN[cell][k]>>7); o|=(v<0?0:v>31?31:v)<<k*5; } return o; }

/* ---- turning ---- */
static int zm=256,zx,zy; static void focal(int h) { static int was; if (h==was) return; was=zm=h; zx=quo(160*256,h); zy=quo(112*256,h); } /* how many points one step to the side is at depth 1 */
static inline void setrot(const M* a) { C->rot=a; }
static void mmul(M* r,const M* a,const M* b) { const s16* p=a->m; s16* q=r->m; C->rot=a; for (int i=0;i<3;i++,p+=3,q+=3) { s32 x=p[0],y=p[1],z=p[2]; const s16* w=b->m; q[0]=S12((x*w[0]+y*w[3]+z*w[6])); q[1]=S12((x*w[1]+y*w[4]+z*w[7])); q[2]=S12((x*w[2]+y*w[5]+z*w[8])); } }
static void mvec_again(s32 x,s32 y,s32 z,s32* o) { const s16* m=C->rot->m; for (int i=0;i<3;i++,m+=3) o[i]=S12((m[0]*x+m[1]*y+m[2]*z)); } /* with the turning of the last one */
static void mvec(const M* a,s32 x,s32 y,s32 z,s32* o) { C->rot=a; mvec_again(x,y,z,o); }
static void turn(M* m,int ax,int ay,int az) { if (!(ax|az)) { s32 c=isin(ay),d=icos(ay); m->m[0]=d; m->m[1]=0; m->m[2]=c; m->m[3]=0; m->m[4]=4096; m->m[5]=0; m->m[6]=-c; m->m[7]=0; m->m[8]=d; return; } s32 a=isin(ax),b=icos(ax),c=isin(ay),d=icos(ay),e=isin(az),f=icos(az); /* y, then x, then z */
	s32 ca=S12(c*a),da=S12(d*a); m->m[0]=S12((d*f+ca*e)); m->m[1]=S12((ca*f-d*e)); m->m[2]=S12(c*b); m->m[3]=S12(b*e); m->m[4]=S12(b*f); m->m[5]=-a; m->m[6]=S12((da*e-c*f)); m->m[7]=S12((da*f+c*e)); m->m[8]=S12(d*b); }
static void place(M* m,s32 x,s32 y,s32 z) { m->t[0]=x; m->t[1]=y; m->t[2]=z; }
static s32 farz=13000; static M cam; static s32 cx,cy,cz; /* where the eye is and how it looks */
static void eye(void) { C->rot=&cam; }
/* the rows for points(): how a thing stands before the eye */
static inline void rows(const s16* m,s32 x,s32 y,s32 z) { Rows* w=&C->w; s16* q=w->w; q[0]=m[6]; q[1]=m[7]; q[2]=m[8]; q[3]=z; q[4]=m[0]; q[5]=m[1]; q[6]=m[2]; q[7]=x; q[8]=m[3]; q[9]=m[4]; q[10]=m[5]; q[11]=y; w->h=zm; w->ox=160<<16; w->oy=112; }

static u16 clock16(void) { u16 h=R8(0xFFFFFE12); return h<<8|R8(0xFFFFFE13); } /* 32 clocks each */
#define CKS 1
/* ---- both processors at once: what is long to do is noted with its cost and goes to the one with less to do. The other processor begins at once, this one when the scene has said everything ---- */
typedef struct Job { void (*f)(const struct Job*); s32 a[19]; } Job;
static Job jobs[256]; static u32 posted,done_,mine; static int counted[2];
#define CCR R8(0xFFFFFE92)
static inline void purge(void) { CCR=0x19; } /* two kilobytes of cache, two of fast memory; forget what is in the cache */
static void clear_own(int id) { Own* o=C; List* l=&list[RAW(buf)]; int b=RAW(buf); o->c=l->c[id]; o->g=l->g[id]; o->at=ADR_C(b,id)>>3; o->ga=ADR_G(b,id)>>3; o->left=NC-1; o->gleft=NG-1; o->id=id; }
#ifdef TIME
static struct { void* f; u32 t[2],n; } prof[24]; static void tally(void* f,int id,u32 t) { for (int i=0;i<24;i++) { if (RAW(prof[i].f)&&RAW(prof[i].f)!=f) continue; RAW(prof[i].f)=f; RAW(prof[i].t[id])+=t; if (id) RAW(prof[i].n)++; else RAW(prof[i].n)++; return; } }
#ifdef PROF
#define RUN(j,id) { u16 t_=clock16(); (j)->f(j); tally((void*)(j)->f,id,(u16)(clock16()-t_)); }
#endif
#endif
#ifndef RUN
#define RUN(j,id) (j)->f(j)
#endif
/* one list for both: whoever is free takes the next. The other processor begins at once, this one when the scene has said everything */
static u32 want_[2],turn_,taken_,news_;
static int claim(int id) { int o=id^1; RAW(want_[id])=1; RAW(turn_)=o; while (RAW(want_[o])&&RAW(turn_)==(u32)o); u32 t=RAW(taken_); int i=-1; if (t!=RAW(posted)) { i=t&255; RAW(taken_)=t+1; } RAW(want_[id])=0; return i; }
static void copy_job(Job* to,const Job* from) { const u32* p=(const u32*)((u32)from|0x20000000); u32* q=(u32*)to; for (int i=0;i<20;i+=4) { q[i]=p[i]; q[i+1]=p[i+1]; q[i+2]=p[i+2]; q[i+3]=p[i+3]; } }
void slave(void) { CCR=0x10; purge();
#ifdef TIME
	R8(0xFFFFFE16)=CKS; R8(0xFFFFFE10)=1; R8(0xFFFFFE11)=0;
#endif
	 u32 n=0,seen=0; Job here; for (;;) { while (RAW(posted)==RAW(taken_)) for (int i=0;i<6;i++) __asm__ volatile("nop"); int k=claim(1); if (k<0) continue; u32 e=RAW(news_); if (e!=seen) { purge(); if ((e^seen)>>8) clear_own(1); seen=e; } copy_job(&here,&jobs[k]); RUN(&here,1); RAW(counted[1])=NC-1-C->left|(NG-1-C->gleft)<<16; n++; RAW(done_)=n; } }
static Job* job_new(void) { while (posted-RAW(taken_)>250); return &jobs[posted&255]; }
static inline void job_go(void) { posted++; RAW(posted)=posted; }
static void post(void (*f)(const Job*),int a,int b) { Job* j=job_new(); j->f=f; j->a[0]=a; j->a[1]=b; job_go(); }
static void look(s32 x,s32 y,s32 z,int yaw,int pitch,int roll) { M t; turn(&t,-pitch,yaw,roll); for (int i=0;i<3;i++) for (int j=0;j<3;j++) cam.m[i*3+j]=t.m[j*3+i]; cx=x; cy=y; cz=z; cam.t[0]=cam.t[1]=cam.t[2]=0; eye(); news_++; RAW(news_)=news_; }

/* ---- time and pictures ---- */
typedef struct { s16 skyx; u16 on,light,back; } Back; static Back back[2]; static volatile int linked=-1,sent=-1,waits=-1,sending=-1; static volatile u32 field,shown_; static volatile int over;
#ifdef TIME
static volatile u32 v1sum,v1max,v1n; static volatile u16 v1from; void draw_end(void) { u32 t=(u16)(clock16()-v1from); v1sum+=t; v1n++; if (t>v1max) v1max=t; }
#endif
static u32 dma[2][512] __attribute__((aligned(2048))); static u8 withlight[2];
#define ADR_X(b) (0x80+(b)*0x20) /* one order before each list, it only points to the list's first */
#define PHYS(p) ((u32)(p)&0x07FFFFFF)
#define BACKS 0x7E000 /* the colour behind everything: one word for black, then one for every line */
static void send(int b) { waits=-1; sending=b; SCU(0x04)=PHYS(dma[b])+(withlight[b]?0:56*12); SCU(0x0C)=0x101; SCU(0x14)=0x01000007; SCU(0x10)=0x101; }
void blank_in(void) { field++; if (!(V1(0x10)&2)) over++; if (linked>=0) { const Back* b=&back[linked]; V2(0x70)=b->skyx; V2(0x20)=b->on; V2(0x84)=b->light; V2(0xAC)=b->back?0x8000|(BACKS+2>>1)>>16:(BACKS>>1)>>16; V2(0xAE)=(BACKS>>1)+(b->back?1:0); }
	if (sent>=0) { R16(VRAM1+2*32+2)=ADR_X(sent)>>3; linked=sent; sent=-1; shown_++; } }
void blank_out(void) {
#ifdef TIME
	v1from=clock16();
#endif
	 if (sent<0&&sending<0&&waits>=0) send(waits); }
void dma_end(void) { if (sending<0) return; sent=sending; sending=-1; }
static inline void doors(int closed) { __asm__ volatile("ldc %0,sr"::"r"(closed?0xF0:0)); }
static int keep_,step,sc,now,half_; static int skyx_,on_,back_; static u32 bk[5]; static int nray;
static u16 since; static int busy,worst_,waited; static int most,mostg;
static void begin(void) { on_=0; back_=0; nray=0; skyx_=0; bk[0]=bk[2]=0; RAW(counted[1])=0; clear_own(0); news_=(news_|255)+1; RAW(news_)=news_; }
static void lights_out(void); static void backs_out(void);
static void end(void) {
#ifdef PROF
	tally((void*)1,0,(u16)(clock16()-since));
#endif
	 if (back_) backs_out(); if (nray) lights_out(); for (int i;(i=claim(0))>=0;) { RUN(&jobs[i],0); mine++; } { u16 t=clock16(); while (RAW(done_)+mine!=posted); waited+=(u16)(clock16()-t); } purge(); int b=buf;
#ifdef PROF
	u16 tw=clock16();
#endif
	 List* l=&list[b];
	/* one chain through both lists, from far to near */
	u16 first_,*last=&first_; { const u32 c0=(u32)l->c[0]+2-ADR_C(b,0),c1=(u32)l->c[1]+2-ADR_C(b,1); u32* p=ot+(sc>1&&sc<4?760:OTN); while (p!=ot) { u32 h; if (!(h=*--p)) continue; *p=0; u16* t=tail[p-ot]; if (h>>16) { *last=h>>16; last=(u16*)(c0+t[0]*8); } if (h&0xFFFF) { *last=h; last=(u16*)(c1+t[1]*8); } } *last=3*32>>3; }
	int n[2]={NC-1-C->left,RAW(counted[1])&0xFFFF},g[2]={NG-1-C->gleft,RAW(counted[1])>>16}; if (n[0]+n[1]>most) most=n[0]+n[1]; if (g[0]+g[1]>mostg) mostg=g[0]+g[1];
	vu32* d=(vu32*)((u32)dma[b]|0x20000000); int k=56*3; /* the first 56 pieces are the lines of the light, always the same */
#define PIECE(to,from,size) (d[k]=(size),d[k+1]=(to),d[k+2]=PHYS(from),k+=3)
	static u32 lead[2][8] __attribute__((aligned(16))); lead[b][0]=0x50000000|first_; for (int i=1;i<8;i++) lead[b][i]=0; PIECE(0x05C00000+ADR_X(b),lead[b],32);
	for (int i=0;i<2;i++) { if (n[i]) PIECE(0x05C00000+ADR_C(b,i),l->c[i],n[i]*32); if (g[i]) PIECE(0x05C00000+ADR_G(b,i),l->g[i],g[i]*8); }
	withlight[b]=nray!=0;
	d[k-1]|=0x80000000; Back* q=&back[b]; q->skyx=skyx_; q->on=on_; q->light=b*128; q->back=back_|keep_;
	{ u16 t=clock16()-since; busy+=t; if (t>worst_&&step>4) worst_=t; }
#ifdef PROF
	tally((void*)2,0,(u16)(clock16()-tw));
#endif
	while (waits>=0); /* one list may wait, not two: or a finished picture would never be shown */
	doors(1); if (sent<0&&sending<0) send(b); else waits=b; doors(0); b^=1; while (sending==b||waits==b); buf=b; since=clock16(); }

/* ---- the disc: the way every program talks to the drive ---- */
#define HIRQ R16(0x25890008)
static u16 cr[4]; static void order(u32 a,u32 b,u32 c,u32 d) { HIRQ=0xFFFE; R16(0x25890018)=a; R16(0x2589001C)=b; R16(0x25890020)=c; R16(0x25890024)=d; for (volatile u32 i=0;i<400000&&!(HIRQ&1);i++); cr[0]=R16(0x25890018); cr[1]=R16(0x2589001C); cr[2]=R16(0x25890020); cr[3]=R16(0x25890024); }
static void sectors(u32 fad,u32 n,u32 to) { order(0x1080|fad>>16&15,fad,0x0080|n>>16,n); vu32* p=(vu32*)to; while (n) { order(0x5100,0,0,0); u32 k=cr[3]; if (!k||k>200) { for (volatile u32 i=0;i<2000;i++); continue; } if (k>n) k=n; if (k>16) k=16; HIRQ=0xFFFD&~0x80; order(0x6300,0,0,k); for (volatile u32 i=0;i<400000&&!(HIRQ&2);i++); for (u32 i=0;i<k*512;i++) *p++=R32(0x25818000); order(0x0600,0,0,0); for (volatile u32 i=0;i<400000&&!(HIRQ&0x80);i++); n-=k; } }
static void read_pictures(void) { order(0x48FC,0,0,0); for (volatile u32 i=0;i<20000;i++); order(0x6000,0,0,0); order(0x3000,0,0,0); sectors(150+22,FILE_LEN/2048,PICS|0x20000000); }
static void wait_field(void) { u32 f=field; while (field==f); }
static void music(void) { order(0x1000,0x0201,0,0x0263); for (int i=0;i<400;i++) { wait_field(); order(0,0,0,0); if ((cr[0]>>8&15)==3&&(u32)((cr[2]&255)<<16|cr[3])>=MUSIC_AT) break; } } /* until its first sector is heard */

/* ---- what all scenes share ---- */
static int cd_ok=1; static s32 gs[24],gv[24]; static int shake; static u32 ch,ck;
static void hit(int v,int s,int p,int vol) { (void)v; (void)s; (void)p; (void)vol; } /* all sounds are in the music track */
#define GOLD 0x206880
#define BONE 0x647278
#define ROSE 0x463870
#define GREY 0x605860
#ifdef PROF
static u16 tfrom; 
#define T(i) { tally((void*)(0x100+i),0,(u16)(clock16()-tfrom)); tfrom=clock16(); }
#else
#define T(i)
#endif
#define V80(f) ((int)((f)*80))
#define LOW(y) ((y)*15>>4) /* the places of letters are for 240 lines, here are 224 */
static int ink(u32 c) { u32 key=63u<<18|(c&255)>>3<<12|(c>>11&31)<<6|c>>19; int i=(key*0x9E3779B1u)>>24; for (int n=0;n<40;n++,i=i+1&255) { if (lutkey[i]==key) break; if (!lutkey[i]) { lutkey[i]=key; lutn++; vu16* p=(vu16*)(VRAM1+ADR_L+i*32); for (int k=0;k<16;k++) p[k]=k==1?0x8421:k?c15((c&0x7F7F7F)<<1):0; break; } } return (ADR_L>>3)+i*4; }
/* The result page has no time left for letters: the mouth alone fills the first picture chip. So the second one shows the panel and the text, as a standing picture in front */
static u32 inkc[8]; static int inkn_,page_;
static int pen(u32 c) { for (int i=1;i<=inkn_;i++) if (inkc[i]==c) return i; inkc[++inkn_]=c; R16(CRAM+inkn_*2)=c15(c); return inkn_; }
static inline void dot(int x,int y,int v) { if ((u32)x<320&&(u32)y<224) ((volatile u8*)VRAM2)[y*512+x]=v; }
static void card2(int x,int y,int w,int h,u32 c) { int e=LOW(y+h),v=pen(c); y=LOW(y); for (;y<e;y++) for (int i=0;i<w;i++) dot(x+i,y,v); }
static void letter2(int x,int y,int k,u32 c) { const u8* g=(const u8*)(VRAM1+LETTERS+k*40); int sh=pen(0x080808),r=(c&255)*2,g_=(c>>8&255)*2,b=(c>>16&255)*2,v=pen((r>255?255:r)|(g_>255?255:g_)<<8|(b>255?255:b)<<16); for (int j=0;j<10;j++) for (int i=0;i<8;i++) { int q=g[j*4+i/2]>>(i&1?0:4)&15; if (q) dot(x+i,y+j,q==1?sh:v); } }
static void words(int x,int y,int step_,u32 c,const char* t,int middle) { y=LOW(y); if (sc==4) { if (page_) return; if (middle) { int n=0; while (t[n]) n++; x-=n*step_>>1; } for (;*t;t++,x+=step_) { int k=*t-32; if (k>0&&k<=63) letter2(x,y,k,c); } return; } int l=ink(c); if (middle) { int n=0; while (t[n]) n++; x-=n*step_>>1; } for (;*t;t++,x+=step_) { int k=*t-32; if (k<=0||k>63) continue; u32* q=cmd(2); q[0]|=0x10000000; q[1]=(u32)(0x0008|HOLES)<<16|l; q[2]=(u32)(LETTERS+k*40>>3)<<16|1<<8|10; q[3]=XY(x,y); } }
static void box(int z,int x,int y,int w,int h,u32 c,int mode) { int e=LOW(y+h); y=LOW(y); p4(z,XY(x,y),XY(x+w-1,y),XY(x+w-1,e-1),XY(x,e-1),c15(c),mode); }
static void hud(void) { box(3,252,15,57,4,0x281018,0); box(2,252,15,1+step*56/STEPS_,4,0x40D0FF,0); }
static char* num(char* e,int v,int point) { *--e=0; int k=0; do { *--e='0'+v%10; v/=10; if (++k==point) *--e='.'; } while (v||k<=point); return e; }
#include "draw.h"
#include "scenes.h"

/* ---- the run ---- */
static const char* const NAME[4]={"FLIGHT","RACE","CROWD","BATTLE"}; static int fps[4],low[4]; static int stat_[4][6];
static void page(void) { begin(); end(); }

static void pause_(void) { for (int i=0;i<2;i++) { begin(); p4(3,XY(0,0),XY(319,0),XY(319,223),XY(0,223),c15(0),0); keep_=1; end(); } keep_=0; page(); page(); page(); while (waits>=0||sending>=0||sent>=0); wait_field(); wait_field(); } /* until nothing but black is seen and nothing is drawn */
static void pictures(int k) { copy32(VRAM1+S0,(void*)(PICS+FILE_AT[k+1][0]),FILE_AT[k+1][1]); memset(lutkey,0,sizeof lutkey); lutn=0; }
static void skies(int k) { copy32(VRAM2,(void*)(PICS+FILE_AT[7+k][0]),0x20000); const u16* p=sky_pal+k*256; for (int i=0;i<256;i++) R16(CRAM+i*2)=p[i]; }
static u32 total; static void scene(int k) { u32 t0,from,first; int worst=999; pause_(); first=field; sc=k; memset(bits,0,sizeof bits); memset(gs,0,sizeof gs); memset(gv,0,sizeof gv); shake=0; rs=k*7919+1; step=now=0; fine_=k>1; cx=cy=cz=0;
	pictures(k+1); lamps_in(k); if (k<2) skies(k); if (k==0) flight_in(); else if (k==1) race_in(); else if (k==2) crowd_in(); else battle_in(); while (field-first<24) wait_field(); wait_field(); t0=from=field; since=clock16(); busy=worst_=waited=most=mostg=0; over=0;
	for (;step<STEPS_;step++) { now=step; half_=step&1;
#ifdef PROF
		tfrom=clock16();
#endif
		logic(k); T(8) begin(); T(9) film_step(); if (k==0) flight(); else if (k==1) race(); else if (k==2) crowd(); else battle(); hud();
#ifdef TIME
		{ static int show[8],b0,w0; if (step==0) { b0=w0=0; for (int i=0;i<24;i++) RAW(prof[i].f)=0,RAW(prof[i].t[0])=0,RAW(prof[i].t[1])=0; } if (step%60==59) { show[0]=quo(busy-b0,60); show[1]=quo(waited-w0,60); show[2]=worst_; show[3]=v1n?v1sum/v1n:0; show[4]=v1max; show[5]=most; show[6]=mostg; show[7]=over; b0=busy; w0=waited; worst_=most=mostg=v1sum=v1n=v1max=over=0; vu32* d=(vu32*)0x260F0000; d[0]=0x50524F46; d[1]=step+1; for (int i=0;i<8;i++) d[8+step/60*8+i]=show[i]; for (int i=0;i<24;i++) { d[96+i*3]=(u32)prof[i].f; d[97+i*3]=prof[i].t[0]; d[98+i*3]=prof[i].t[1]; } } }
#endif
		end(); if ((step+1)%60==0) { u32 t=field; int f=quo(3600+(t-from)/2,t-from); if (f<worst) worst=f; from=t; } }
	fps[k]=quo(STEPS_*600+(field-t0)/2,field-t0); low[k]=worst>60?60:worst; stat_[k][0]=worst_; stat_[k][1]=over; stat_[k][2]=busy/STEPS_; stat_[k][3]=waited/STEPS_; stat_[k][4]=most; stat_[k][5]=mostg; for (int i=0;i<24;i++) { ch=(ch<<1|ch>>31)^gs[i]; ck=(ck<<1|ck>>31)+gv[i]+ch; } for (int i=0;i<96;i++) { ch+=bits[i].x*31+bits[i].y; ck^=(ch<<3)+bits[i].z; } ck+=rs; if (PART>=0) return; pause_(); while (field-first<620) wait_field(); total+=field-first; }
static u32 v; static char* secs(char* e,u32 f) { return num(e,(f*1000+2991)/5983,1); } /* 59.83 pictures of the television are a second */
static void right(int x,int y,u32 c,const char* t) { int n=0; while (t[n]) n++; words(x-n*7,y,7,c,t,0); }
static void result(void) { char b[16]; begin(); mouth(); on_|=1; if (!page_) { for (int i=0;i<0x20000;i+=4) R32(VRAM2+i)=0; R16(CRAM)=0x8000; card2(53,33,214,173,0x46382C); card2(55,35,210,169,0x120A1A); } words(160,40,8,GOLD,"YOU HAVE BEEN MEASURED",1); words(68,56,7,GREY,"SCENE",0); right(180,56,GREY,"GAME FPS"); right(246,56,GREY,"LOWEST"); for (int i=0;i<4;i++) { int y=67+i*11; words(68,y,7,BONE,NAME[i],0); right(180,y,GOLD,num(b+16,fps[i],1)); right(246,y,BONE,num(b+16,low[i],0)); }
#ifdef TIME
	for (int i=0;i<4;i++) for (int k=0;k<6;k++) words(8+k*50,5+i*11,7,BONE,num(b+16,stat_[i][k],0),0);
#endif
	words(160,115,8,GOLD,"THAT IS ALL OF YOU.",1); words(68,133,7,GREY,"FULL SPEED",0); right(182,133,BONE,secs(b+16,total)); words(188,133,7,GREY,"SECONDS",0); words(68,145,7,GREY,"YOUR SPEED",0); right(182,145,GOLD,num(b+16,(total*10000+2991)/5983,0)); words(188,145,7,GOLD,"/ SECONDS",0);
	words(68,163,7,GREY,"SAME RUN CHECK",0); for (int i=0;i<8;i++) { int q=v>>(28-i*4)&15; b[i]=q<10?'0'+q:'A'+q-10; } b[8]=0; words(180,163,7,v==EXPECT?BONE:0x2828A0,b,0); words(160,181,7,GREY,"PURMARK EMULATION BENCHMARKS",1); words(160,192,7,GREY,CONSOLE ", VERSION " VERSION,1); page_=1; V2(0xF8)=0x0707; end(); }
static void smpc(int c) { while (R8(0x20100063)&1); R8(0x20100063)=1; R8(0x2010001F)=c; while (R8(0x20100063)&1); }
static void set_up(void) { SCU(0xA0)=0xBFFF; SCU(0xA4)=0; V2(0)=0; purge();
	/* the first picture chip: it begins again with every picture of the television and wipes the last one itself */
	V1(0)=0; V1(2)=0; V1(4)=2; V1(6)=0; V1(8)=0; V1(0x0A)=40<<9|223; V1(0x0C)=0; for (u32 i=0;i<0x100;i+=4) R32(VRAM1+i)=0; R16(VRAM1)=9; R32(VRAM1+0x14)=XY(319,223); R16(VRAM1+0x20)=10; R16(VRAM1+0x42)=0x60>>3; R16(VRAM1+0x40)=0x5000; R16(VRAM1+0x60)=0x8000;
	/* the second: the sky (NBG0) and the light (NBG1), both 512 by 256 with 256 colours; the light has half as many points, is in front of everything and is added to it */
	for (u32 i=0;i<0x120;i+=2) if (i!=4&&i!=8&&i!=10) V2(i)=0; V2(0x0E)=0x1300; for (int i=0;i<16;i+=2) V2(0x10+i)=0xFFFF; V2(0x10)=0x44EE; V2(0x12)=0xEEEE; V2(0x14)=0x55EE; V2(0x16)=0xEEEE; V2(0x18)=V2(0x1A)=V2(0x1C)=V2(0x1E)=0xEEEE; V2(0x28)=0x1212; V2(0x2C)=0x0100; V2(0x3C)=0x0010; V2(0x78)=1; V2(0x7C)=1; V2(0x8A)=0x8000; V2(0x8E)=0x4000; V2(0xE0)=0x0020; for (int i=0;i<8;i+=2) V2(0xF0+i)=0x0606; V2(0xF8)=0x0701; V2(0xEC)=0x0102;
	V2(0xAC)=(BACKS>>1)>>16; V2(0xAE)=(BACKS>>1)&0xFFFF; for (int i=0;i<256;i++) R16(VRAM2+BACKS+i*2)=0x8000; for (u32 i=0x20000;i<0x40000;i+=4) R32(VRAM2+i)=0;
	/* the sound: only the disc is heard, left and right, at full level */
	smpc(7); R16(0x25B00400)=0x020F; for (int i=0;i<32;i++) for (int r=0;r<0x18;r+=2) R16(0x25B00000+i*32+r)=0; R16(0x25B00216)=0x00FF; R16(0x25B00236)=0x00EF;
	for (int b=0;b<2;b++) for (int y=0;y<LH;y++) { dma[b][y*3]=160; dma[b][y*3+1]=0x05E20000+(b*128+y)*512; dma[b][y*3+2]=PHYS(lightp[0][y]); }
	/* the second processor, then the interrupts: picture ends, picture begins, sending done */
	RAW(posted)=0; posted=0; RAW(done_)=0; { extern void slave_start(void); smpc(3); R32(0x26000250)=(u32)slave_start; R32(0x260002AC)=0x060FFF00; for (vu32 i=0;i<2000;i++); smpc(2); }
	R16(0xFFFFFEE0)=1; R8(0xFFFFFE16)=CKS; R8(0xFFFFFE10)=1; R8(0xFFFFFE11)=0; SCU(0xA4)=0; SCU(0xA0)=0xBFFF&~(1|2|0x800
#ifdef TIME
	|0x2000
#endif
	); doors(0); }
int main(void) { set_up();
#ifdef SEEN
	for (u32 i=0x260C0000;i<0x260D8000;i+=4) R32(i)=0; R32(0x260BFFF0)=0x5345454E;
#endif
	 draw_in(); read_pictures(); copy32(VRAM1+T0,(void*)(PICS+FILE_AT[0][0]),FILE_AT[0][1]); pictures(0); purge(); for (int i=0;i<3;i++) page(); V2(0)=0x8000;
	if (PART>=0) for (;;) scene(PART);
	music(); for (now=0;now<240;now++) { step=now; half_=now&1; begin(); title(); end(); }
	total=0; ch=ck=0; for (int k=0;k<4;k++) scene(k); v=ch^(ck<<7|ck>>25); pause_(); pictures(5); fine_=1; now=0; sc=4; for (;;) { step=now; half_=now&1; film_step(); result(); if (++now>16383) now-=4096; } }
