/* Saturn Benchmark: four scenes that always play the same, for the Sega Saturn. It uses the hardware only: no library and no function of the console's start program.
   Both SH-2 processors turn, light and sort everything, the first picture chip (VDP1) draws it, the second (VDP2) adds the sky and a turned ground, the 68000 plays the sound.
   Every scene is a fixed number of steps; in FLIGHT and RACE two steps make one picture, in CROWD and BATTLE each step is one picture. */
typedef unsigned u32; typedef volatile unsigned vu32; typedef unsigned short u16; typedef volatile unsigned short vu16; typedef unsigned char u8; typedef volatile unsigned char vu8; typedef signed char s8; typedef short s16; typedef int s32;
#include "data.h"
#ifndef PART
#define PART -1
#endif
#ifdef STV
#define SYSTEM "ST-V BENCHMARK"
#else
#define SYSTEM "SATURN BENCHMARK"
#endif
#ifndef EXPECT
#define EXPECT 0x43A7C386u
#endif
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
#define SRAM 0x25A00000
void* memset(void* d,int c,u32 n) { u8* p=d; while (n--) *p++=c; return d; }
void* memcpy(void* d,const void* s,u32 n) { u8* p=d; const u8* q=s; while (n--) *p++=*q++; return d; }
static void copy32(u32 d,const void* s,u32 n) { vu32* p=(vu32*)d; const u32* q=s; for (n>>=2;n--;) *p++=*q++; }
static void copy16(u32 d,const void* s,u32 n) { vu16* p=(vu16*)d; const u16* q=s; for (n>>=1;n--;) *p++=*q++; }

/* ---- numbers ---- */
#define DVSR R32(0xFFFFFF00)
#define DVDNT R32(0xFFFFFF04)
#define SPLIT(a,b) (DVSR=(b),DVDNT=(a)) /* begin to divide; the result is read later */
static inline s32 quo(s32 a,s32 b) { SPLIT(a,b); return DVDNT; }
typedef struct { s16 x,y,z; } V3; typedef struct { s16 m[9],pad; s32 t[3]; } M;
static s32 isin(int a) { return sint[a&1023]; } static s32 icos(int a) { return sint[(a&1023)+256]; }
static u32 rs; static u32 rnd(void) { rs=rs*1103515245u+12345u; return rs>>16; }
static void mmul(M* r,const M* a,const M* b) { const s16* p=a->m; s16* q=r->m; for (int i=0;i<3;i++,p+=3,q+=3) { s32 x=p[0],y=p[1],z=p[2]; const s16* w=b->m; q[0]=(x*w[0]+y*w[3]+z*w[6])>>12; q[1]=(x*w[1]+y*w[4]+z*w[7])>>12; q[2]=(x*w[2]+y*w[5]+z*w[8])>>12; } }
static void mvec(const M* a,s32 x,s32 y,s32 z,s32* o) { const s16* m=a->m; for (int i=0;i<3;i++,m+=3) o[i]=(m[0]*x+m[1]*y+m[2]*z)>>12; }
static void turn(M* m,int ax,int ay,int az) { s32 a=isin(ax),b=icos(ax),c=isin(ay),d=icos(ay),e=isin(az),f=icos(az); /* y, then x, then z */
	s32 ca=c*a>>12,da=d*a>>12; m->m[0]=(d*f+ca*e)>>12; m->m[1]=(ca*f-d*e)>>12; m->m[2]=c*b>>12; m->m[3]=b*e>>12; m->m[4]=b*f>>12; m->m[5]=-a; m->m[6]=(da*e-c*f)>>12; m->m[7]=(da*f+c*e)>>12; m->m[8]=d*b>>12; }

/* ---- the lists for the first picture chip: made in the main memory by both processors, then sent ---- */
typedef struct { u16 ctrl,link,pmod,colr,srca,size; u32 a,b,c,d; u16 grda,pad; } Cmd;
#define NC 1500
#define OTN 900
#define FAR 72 /* 0 to 7: letters and bars; 8 to 71: the mirror; from FAR on: the scene */
#define ADR_C(cpu) (0x100+(cpu)*NC*32)
#define ADR_G (0x100+2*NC*32)
#define ADR_T 0x1E000 /* pictures, colours, letters, film */
typedef struct { Cmd c[2][NC]; u16 g[2][NC][4]; Cmd pre[8]; } List; static List list[2] __attribute__((aligned(16)));
static u16 ot[2][OTN],nx[2][NC];
typedef struct { M m; s32 x,y,z; int ox,oy,h; } View; /* where the eye is and how it looks */
static View view,mirror; static M light; static s32 amb[3]; static s32 farz;
static int buf,cnt[2];
/* the fast two kilobytes inside each processor: both have their own at the same address */
typedef struct { Cmd* c; u16 (*g)[4]; u16 *ot,*nx; int n,id; const View* v; u32 xy[14]; u16 z[14],col[14]; s32 wt[3]; s16 w[9]; } Own;
#define C ((Own*)0xC0000000)
static u32 texa[14][4]; static u32 luta,lettera,filma; 
static inline Cmd* cmd(int z) { Own* o=C; int n=o->n; if (n<NC-1) o->n=n+1; Cmd* c=o->c+n; o->nx[n]=o->ot[z]; o->ot[z]=n; return c; }
#define XY(x,y) ((u32)(x)<<16|((y)&0xFFFF))
#define GRD(q_) ((ADR_G+(C->id*NC+((q_)-C->c))*8)>>3)
static inline u16 g15(int r,int g,int b) { return r|g<<5|b<<10; }
static inline u16 c24(u32 c) { return (c>>3&31)|(c>>11&31)<<5|(c>>19&31)<<10; }
#define GREY(l) ((l)>255?31*0x421:((l)>>3)*0x421)
#define P_CLIP 0x0400
#define P_SOLID 0x00C0 /* no holes, no end marks */
#define P_HOLES 0x0080
enum { T_GRASS,T_ROCK,T_ROAD,T_BRICK,T_METAL,T_CAR,T_TREE,T_GLOW,T_TILE,T_FACE,T_WATER,T_CLOUD,T_ROADL,T_ROADR };
static const u32 TINT[]={0x808080,0x8080A0,0x5080C0,0xA08050,0x60A060,0xA060A0,0x3040E0,0xE08030,0x40D0E0,0x50C040,0xD050C0,0x7090B0,0xA09080,0x4050D0,0xD07040,0x50B050,0x40B0D0,0xB050B0,0xB0B0B0,0x90B0E0,0x8090A0,0xD08040,0x4060E0,0x40B0D0,0x9098A0,0x606870,0x50C0C0,0xC0A050,0x705848,0x202020,0x303030,0x907060};
#define NT ((int)(sizeof TINT/4))
enum { INK_WHITE,INK_GOLD,INK_YELLOW,INK_BLUE,INK_GREEN,INK_RED,INK_DIM,INK_ORANGE }; static const u32 INK[8]={0xF8F8F8,0x60B0F0,0x40FFFF,0xF0D060,0x50E050,0x5050FF,0xC09070,0x50A0F0};
#define LUT(cell,t) ((luta>>3)+((((cell)>11?2:(cell))*NT+(t))<<2))
static inline int mip(int z) { return z<900?0:z<1900?1:z<3800?2:3; }
static const u16 SIZE[4]={8<<8|64,4<<8|32,2<<8|16,1<<8|8}, SIZH[4]={4<<8|64,2<<8|32,1<<8|16,1<<8|16};
/* the corners go around: a top left, b top right, d bottom right, c bottom left (a b / c d as seen) */
static inline void gt4(int z,u32 a,u32 b,u32 c,u32 d,int ca,int cb,int cc,int cd,int cell,int t,int m,int p) { Cmd* q=cmd(z); u16* g=C->g[q-C->c]; q->ctrl=0x1002; q->pmod=0x000C|P_SOLID|p; q->colr=LUT(cell,t); q->srca=texa[cell][m]; q->size=cell>11?SIZH[m]:SIZE[m]; q->a=a; q->b=b; q->c=d; q->d=c; q->grda=GRD(q); g[0]=ca; g[1]=cb; g[2]=cd; g[3]=cc; }
static inline void ft4(int z,u32 a,u32 b,u32 c,u32 d,int cell,int t,int m,int p) { Cmd* q=cmd(z); q->ctrl=0x1002; q->pmod=0x0008|p; q->colr=LUT(cell,t); q->srca=texa[cell][m]; q->size=SIZE[m]; q->a=a; q->b=b; q->c=d; q->d=c; }
static inline void g4(int z,u32 a,u32 b,u32 c,u32 d,int ca,int cb,int cc,int cd,int p) { Cmd* q=cmd(z); u16* g=C->g[q-C->c]; q->ctrl=0x1004; q->pmod=0x0004|P_SOLID|p; q->colr=0xC210; q->a=a; q->b=b; q->c=d; q->d=c; q->grda=GRD(q); g[0]=ca; g[1]=cb; g[2]=cd; g[3]=cc; }
static inline void f4(int z,u32 a,u32 b,u32 c,u32 d,int col,int p) { Cmd* q=cmd(z); q->ctrl=0x1004; q->pmod=P_SOLID|p; q->colr=0x8000|col; q->a=a; q->b=b; q->c=d; q->d=c; }
static void box(int z,int x,int y,int w,int h,int col,int p) { f4(z,XY(x,y),XY(x+w-1,y),XY(x,y+h-1),XY(x+w-1,y+h-1),col,p); }
static void text(int x,int y,int ink,const char* t) { for (;*t;t++,x+=8) { int k=*t-32; if (k<=0||k>63) continue; Cmd* q=cmd(2); q->ctrl=0x1000; q->pmod=0x0008|P_HOLES; q->colr=(luta>>3)+((12*NT+ink)<<2); q->srca=(lettera+k*40)>>3; q->size=1<<8|10; q->a=XY(x,y); } }
static char* num(char* e,int v,int point) { *--e=0; int k=0; do { *--e='0'+v%10; v/=10; if (++k==point) *--e='.'; } while (v||k<=point&&point); return e; }
static inline s32 side(u32 a,u32 b,u32 c) { s32 ax=(s32)a>>16,ay=(s16)a; return (s32)(s16)(((s32)b>>16)-ax)*(s16)((s16)c-ay)-(s32)(s16)((s16)b-ay)*(s16)(((s32)c>>16)-ax); }
#ifndef LIM
#define LIM 440
#endif
#define BAD 0x7FFF0000
static inline int out4(u32 a,u32 b,u32 c,u32 d) { s32 e=(s32)a>>16,f=(s32)b>>16,g=(s32)c>>16,h=(s32)d>>16; if (e<0&&f<0&&g<0&&h<0) return 1; if (e>319&&f>319&&g>319&&h>319) return 1; if (a==BAD||b==BAD||c==BAD||d==BAD) return 1; e=(s16)a; f=(s16)b; g=(s16)c; h=(s16)d; if (e<0&&f<0&&g<0&&h<0) return 1; return e>223&&f>223&&g>223&&h>223; }
static inline int depth(int z) { z=FAR+(z>>4); return z>OTN-4?OTN-4:z; }
static inline u32 screen(const View* v,s32 x,s32 y,s32 r) { x=v->ox+(x*r>>16); y=v->oy+(y*r>>16); if (x>LIM||x<-LIM||y>LIM||y<-LIM) return BAD; return XY(x,y); }
/* one point of the world, from the eye: its place on the screen, and how far */
static u32 point(s32 x,s32 y,s32 z,int* far) { const View* v=C->v; const s16* m=v->m.m; x-=v->x; y-=v->y; z-=v->z; s32 d=(m[6]*x+m[7]*y+m[8]*z)>>12; *far=d; if (d<130) return BAD; SPLIT(v->h<<16,d); s32 a=(m[0]*x+m[1]*y+m[2]*z)>>12,b=(m[3]*x+m[4]*y+m[5]*z)>>12; s32 r=DVDNT; if (a>16000||a<-16000) return BAD; return screen(v,a,b,r); }
/* a picture that always faces the eye */
static void sprite(s32 x,s32 y,s32 z,int size,int cell,int t,int col,int p) { const View* v=C->v; s32 ax=x-v->x,az=z-v->z; if (ax>16000||ax<-16000||az>16000||az<-16000) return; int d; u32 q=point(x,y,z,&d); if (q==BAD) return; int w=quo(size<<8,d),px=(s32)q>>16,py=(s16)q; if (px+w<0||px-w>319||py+w<0||py-w>223||w<1||w>(cell==T_TREE?84:110)) return; int m=w>40?0:w>18?1:w>8?2:3; Cmd* c=cmd(depth(d)); c->ctrl=0x1001; c->colr=LUT(cell,t); c->srca=texa[cell][m]; c->size=SIZE[m]; c->a=XY(px-w,py-w); c->c=XY(px+w-1,py+w-1); if (col>=0) { u16* g=C->g[c-C->c]; g[0]=g[1]=g[2]=g[3]=col; c->grda=GRD(c); c->pmod=0x000C|P_HOLES|p; } else c->pmod=0x0008|P_HOLES|p; }
#define HALF 3 /* see-through */
#define MESH 0x0100

/* a thing made of points and faces with four corners, lit by the lamps; r: how it stands in the world */
typedef struct { u8 nv,nf; const V3* v; const V3* n; const u8 (*f)[4]; } Model;
static void model(const Model* mo,const M* r,int cell,int t,int flat) { Own* o=C; const View* v=o->v; s32 x=r->t[0]-v->x,y=r->t[1]-v->y,z=r->t[2]-v->z; if (x>15000||x<-15000||z>15000||z<-15000) return; s32 wt[3]; mvec(&v->m,x,y,z,wt); if (wt[2]<150||wt[2]>farz) return; { s32 k=wt[2]+500,q=wt[0]<0?-wt[0]:wt[0]; if (q>k) return; }
	M w,l; mmul(&w,&v->m,r); mmul(&l,&light,r); const s16 *a=w.m,*b=l.m; int nv=mo->nv; const V3 *p=mo->v,*n=mo->n;
	if (nv==8) { /* a box: three edges are enough */ s32 e[3][3],c[3][3]; const V3* q=p+7; for (int i=0;i<3;i++) { s32 A=a[i*3],B=a[i*3+1],D=a[i*3+2]; e[i][0]=A*p->x+B*p->y+D*p->z+(wt[i]<<12); s32 u=A*(q->x-p->x),k=B*(q->y-p->y); c[i][0]=u; c[i][1]=k; e[i][1]=D*(q->z-p->z); }
		s32 N[3],U[3],K[3],W[3]; for (int i=0;i<3;i++) { s32 A=b[i*3]*2365>>12,B=b[i*3+1]*2365>>12,D=b[i*3+2]*2365>>12; N[i]=amb[i]-A-B-D; U[i]=A*2; K[i]=B*2; W[i]=D*2; }
		for (int i=0;i<8;i++) { s32 X=e[0][0],Y=e[1][0],Z=e[2][0]; s32 r0=N[0],r1=N[1],r2=N[2]; if (i&1) { X+=c[0][0]; Y+=c[1][0]; Z+=c[2][0]; r0+=U[0]; r1+=U[1]; r2+=U[2]; } if (i&2) { X+=c[0][1]; Y+=c[1][1]; Z+=c[2][1]; r0+=K[0]; r1+=K[1]; r2+=K[2]; } if (i&4) { X+=e[0][1]; Y+=e[1][1]; Z+=e[2][1]; r0+=W[0]; r1+=W[1]; r2+=W[2]; }
			Z>>=12; if (Z<130) return; SPLIT(v->h<<16,Z); r0>>=7; r1>>=7; r2>>=7; if (r0<0) r0=0; else if (r0>31) r0=31; if (r1<0) r1=0; else if (r1>31) r1=31; if (r2<0) r2=0; else if (r2>31) r2=31; o->col[i]=g15(r0,r1,r2); o->z[i]=Z; X>>=12; Y>>=12; s32 q=DVDNT; o->xy[i]=screen(v,X,Y,q); } }
	else for (int i=0;i<nv;i++,p++,n++) { s32 Z=((a[6]*p->x+a[7]*p->y+a[8]*p->z)>>12)+wt[2]; if (Z<130) return; SPLIT(v->h<<16,Z); o->z[i]=Z; s32 X=((a[0]*p->x+a[1]*p->y+a[2]*p->z)>>12)+wt[0],Y=((a[3]*p->x+a[4]*p->y+a[5]*p->z)>>12)+wt[1]; s32 q=DVDNT; o->xy[i]=screen(v,X,Y,q); s32 c[3]; for (int k=0;k<3;k++) { s32 g=(amb[k]+((b[k*3]*n->x+b[k*3+1]*n->y+b[k*3+2]*n->z)>>12))>>7; c[k]=g<0?0:g>31?31:g; } o->col[i]=g15(c[0],c[1],c[2]); }
	const u8 (*f)[4]=mo->f; for (int i=mo->nf;i--;f++) { int i0=(*f)[0],i1=(*f)[1],i2=(*f)[2],i3=(*f)[3]; u32 A=o->xy[i0],B=o->xy[i1],D=o->xy[i2],E=o->xy[i3]; if (side(A,B,D)<=0) continue; if (out4(A,B,D,E)) continue; int q=(o->z[i0]+o->z[i1]+o->z[i2]+o->z[i3])>>2; if (flat) { Cmd* c=cmd(depth(q)); u16* g=o->g[c-o->c]; c->ctrl=0x1004; c->pmod=0x0004|P_SOLID; c->colr=0x8000|c24(TINT[t]); c->a=A; c->b=B; c->c=E; c->d=D; c->grda=GRD(c); g[0]=o->col[i0]; g[1]=o->col[i1]; g[2]=o->col[i3]; g[3]=o->col[i2]; } else gt4(depth(q),A,B,D,E,o->col[i0],o->col[i1],o->col[i2],o->col[i3],cell,t,mip(q),0); } }
#define K 2365
static const V3 cubn[8]={{-K,-K,-K},{K,-K,-K},{-K,K,-K},{K,K,-K},{-K,-K,K},{K,-K,K},{-K,K,K},{K,K,K}}; static const u8 cubf[6][4]={{0,1,2,3},{5,4,7,6},{4,0,6,2},{1,5,3,7},{4,5,0,1},{2,3,6,7}};
#define BOX(n,x0,x1,y0,y1,z0,z1) static const V3 n##v[8]={{x0,y0,z0},{x1,y0,z0},{x0,y1,z0},{x1,y1,z0},{x0,y0,z1},{x1,y0,z1},{x0,y1,z1},{x1,y1,z1}}; static const Model n={8,6,n##v,cubn,cubf}
static void look(View* v,s32 x,s32 y,s32 z,int yaw,int pitch,int roll,int ox,int oy,int h) { M t; turn(&t,-pitch,yaw,roll); for (int i=0;i<3;i++) for (int j=0;j<3;j++) v->m.m[i*3+j]=t.m[j*3+i]; v->x=x; v->y=y; v->z=z; v->ox=ox; v->oy=oy; v->h=h; }
/* three lamps in one: how much red, green and blue each direction gives, 4096: as much as makes a grey of 128 */
static void lamps(int r,int g,int b,int a) { static const s16 L0[9]={2900,2500,1450,-2600,900,-3000,0,-4096,0}; static const s16 share[3][3]={{0,900,500},{500,0,1000},{600,0,1500}}; const int s[3]={r,g,b}; for (int k=0;k<3;k++) for (int j=0;j<3;j++) { s32 q=0; for (int i=0;i<3;i++) { s32 c=i==k?s[k]:share[k][i]; q+=c*(-L0[i*3+j])>>12; } light.m[k*3+j]=q*5>>4; } for (int j=0;j<3;j++) { int m=(light.m[j]+light.m[3+j]+light.m[6+j])/3; for (int k=0;k<9;k+=3) light.m[k+j]=(light.m[k+j]+m*2)/3; } amb[0]=amb[1]=a+900; amb[2]=a+(a>>3)+900; }

/* ---- both processors at once ---- */
typedef void (*Job)(int); static Job job; static u32 asked,done;
static inline void purge(void) { R8(0xFFFFFE92)=0x19; } /* two kilobytes of cache, two of fast memory; forget what is in the cache */
static void par(Job j) { RAW(job)=j; u32 n=RAW(asked)+1; RAW(asked)=n; C->id=0; j(0); while (RAW(done)!=n); purge(); }
void slave(void) { R8(0xFFFFFE92)=0x10; purge(); u32 n=0; for (;;) { while (RAW(asked)==n); n++; purge(); C->id=1; RAW(job)(1); RAW(done)=n; } }

/* ---- time and pictures ---- */
typedef struct { s16 skyx,skyy; int plane,slot; u32 rot[24]; } Back; static Back back[2]; static const Back* due; static const Back* seen;
static volatile u32 field,flip; static volatile int ready=-1,sending,drawn,swap; static volatile int rate=2; static u32 dma[5][3] __attribute__((aligned(64)));
#define TICKS R16(0xFFFFFE12) /* 128 clocks each */
static u16 clock16(void) { u16 h=R8(0xFFFFFE12); return h<<8|R8(0xFFFFFE13); }
static u32 PHYS(const void* p) { return (u32)p&0x07FFFFFF; }
#ifdef STV /* MAME forgets the first chip's 'finished' bit when the pictures change places, so its interrupt is noted instead */
static volatile int finished; void draw_end(void) { if (drawn) finished=1; }
#define FINISHED (finished||V1(0x10)&2)
#else
#define FINISHED (V1(0x10)&2)
#endif
void blank_in(void) { field++; if (ready>=0&&!sending&&(!drawn||FINISHED)&&field-flip>=(u32)rate) { V1(2)=3; swap=1; flip=field; if (due) { seen=due; const Back* b=seen; V2(0x70)=b->skyx; V2(0x74)=b->skyy; if (b->plane) copy32(VRAM2+0x7F000,b->rot,96); V2(0x20)=b->plane?0x0011:0x0001; } } }
void blank_out(void) { if (!swap) return; swap=0; while (V2(4)&4); while (!(V2(4)&4)); while (V2(4)&4); /* the pictures change places in the first pause between two lines */ int b=ready; List* l=&list[b]; due=&back[b]; int k=0;
	vu32* d=(vu32*)((u32)dma|0x20000000); 
#define PIECE(to,from,size) (d[k*3]=(size),d[k*3+1]=(to),d[k*3+2]=PHYS(from),k++)
	PIECE(0x05C00000,l->pre,256); if (cnt[b]&0xFFFF) PIECE(0x05C00000+ADR_C(0),l->c[0],(cnt[b]&0xFFFF)*32); if (cnt[b]>>16) PIECE(0x05C00000+ADR_C(1),l->c[1],(cnt[b]>>16)*32); 
	if (cnt[b]&0xFFFF) PIECE(0x05C00000+ADR_G,l->g[0],(cnt[b]&0xFFFF)*8); if (cnt[b]>>16) PIECE(0x05C00000+ADR_G+NC*8,l->g[1],(cnt[b]>>16)*8);
	d[k*3-1]|=0x80000000; sending=1; SCU(0x04)=PHYS(dma); SCU(0x0C)=0x101; SCU(0x14)=0x01000007; SCU(0x10)=0x101; }
void dma_end(void) { if (!sending) return;
#ifdef STV
	finished=0;
#endif
	V1(4)=1; drawn=1; ready=-1; sending=0; }
static void clear(int id) { Own* o=C; o->c=list[buf].c[id]; o->g=list[buf].g[id]; o->ot=ot[id]; o->nx=nx[id]; o->n=0; o->v=&view; u32* p=(u32*)ot[id]; for (int i=0;i<OTN/2;i+=6,p+=6) p[0]=p[1]=p[2]=p[3]=p[4]=p[5]=0xFFFFFFFF; }
static int step; static int busy,worstbusy,most; static u16 since; static int counted[2]; static volatile u16 slip[64]; static int slips; static void count(int id) { RAW(counted[id])=C->n; }
static void begin(void) { par(clear); }
static int skyx,skyy,plane; static u32 rot[24];
static void end(void) { par(count); int n[2]={RAW(counted[0]),RAW(counted[1])}; List* l=&list[buf]; Cmd* p=l->pre; memset(p,0,256); p[0].ctrl=9; p[0].c=XY(319,223); p[1].ctrl=8; p[1].a=XY(112,10); p[1].c=XY(207,49); p[2].ctrl=10; p[3].ctrl=0x1004; p[3].pmod=P_SOLID; p[3].b=XY(319,0); p[3].c=XY(319,223); p[3].d=XY(0,223); p[4].ctrl=0x8000;
	Cmd* last=&p[3]; for (int z=OTN-1;z>=0;z--) for (int i=0;i<2;i++) { u32 k=ot[i][z]; if (k==0xFFFF) continue; do { last->link=(ADR_C(i)+k*32)>>3; last=&l->c[i][k]; k=nx[i][k]; } while (k!=0xFFFF); } last->link=4*32>>3; if (last==&p[3]) last->link=16;
	cnt[buf]=n[0]|n[1]<<16; if (n[0]+n[1]>most) most=n[0]+n[1]; Back* b=&back[buf]; b->skyx=skyx; b->skyy=skyy; b->plane=plane; if (plane) for (int i=0;i<24;i++) b->rot[i]=rot[i];
	{ u16 t=clock16()-since; busy+=t; if (t>worstbusy&&step>4) worstbusy=t; } while (ready>=0); 
#ifdef TIME
	{ static u32 was; if (step>4&&flip-was>(u32)rate&&slips<60) slip[slips++]=step; was=flip; }
#endif
	ready=buf; buf^=1; since=clock16(); } /* the list has gone out: the other one is free */
/* the ground (or, dir -1, a ceiling of clouds) that the second picture chip turns: high: how far away it is, in points of its picture */
static int slot; static void ground(const View* v,s32 high,s32 px,s32 pz,int dir) { if (high<2) { plane=0; return; } if (high>200) high=200; plane=1; slot=slot+1&3; vu32* t=(vu32*)(VRAM2+slot*0x1400+0x800); int low=(high*2)/120+1; for (int i=0;i<low;i++) t[i]=0x80000000; SPLIT(high<<17,low); for (int i=low;i<700;) { s32 q=DVDNT; int k=i++; SPLIT(high<<17,i); t[k]=q&0x7FFFFF; }
	const s16* m=v->m.m; u32* r=rot; r[0]=0; r[1]=0; r[2]=v->h<<16; r[3]=0; r[4]=1<<16; r[5]=1<<16; r[6]=0; r[7]=m[0]<<4; r[8]=m[3]<<4; r[9]=m[6]<<4; r[10]=m[2]<<4; r[11]=m[5]<<4; r[12]=m[8]<<4; r[13]=v->ox<<16|v->oy; r[14]=0; r[15]=v->ox<<16|v->oy; r[16]=0; r[17]=((px&511)-v->ox)<<16; r[18]=((pz&255)-v->oy)<<16; r[19]=0; r[20]=0; 
	s32 k0=(-m[1]*v->ox-m[4]*v->oy+m[7]*v->h)*dir; r[21]=(slot*0x500+512<<16)+(k0<<5); r[22]=(m[4]*dir)<<5; r[23]=(m[1]*dir)<<5; }

/* ---- the sound program's numbers ---- */
#define BOXS(n) R16(SRAM+0x1F40+(n)*2)
static u16 bangs; static void boom(int v) { u32 p=(rnd()&0x3FF); BOXS(2)=0x7000|p; BOXS(3)=232+(v>>9); BOXS(1)=++bangs; }

/* ---- what all scenes share ---- */
typedef struct { s32 x,y,z; s16 a,v,ph,t,k,hit,vx,vy,vz,b; } Act; static Act act[64]; static int nact; static u32 ch,ck; static int sc;
static const short STEPS[4]={600,600,300,300};
typedef struct { s32 x,y,z; s16 vx,vy,vz,life; u32 c; } Spark; static Spark spk[400]; static int nspk,floorat0,sparksize;
static void burst(s32 x,s32 y,s32 z,int n,u32 c,int v) { static int at; if (at>=nspk) at=0; for (;n--;) { Spark* p=&spk[at]; at=at+1<nspk?at+1:0; p->x=x; p->y=y; p->z=z; p->vx=(rnd()&127)-64; p->vy=-(s32)(rnd()&127)+20; p->vz=(rnd()&127)-64; p->life=20+(rnd()&31); p->c=c; } boom(v); }
static void sparks(void) { for (int i=0;i<nspk;i++) { Spark* p=&spk[i]; if (p->life<=0) continue; if (sc>1) { p->x+=p->vx; p->y+=p->vy; p->z+=p->vz; p->vy+=5; p->life--; } else { p->x+=p->vx>>1; p->y+=p->vy>>1; p->z+=p->vz>>1; if (step&1) { p->vy+=5; p->life--; } } if (p->y>floorat0) { p->y=floorat0; p->vy=-p->vy*5/8; } } }
static void sparks_out(int id) { for (int i=id;i<nspk;i+=2) { const Spark* p=&spk[i]; if (p->life<=0) continue; int l=p->life>31?31:p->life; u32 c=p->c; int k=l>>1; sprite(p->x,p->y,p->z,sparksize+(32-l)*2,T_GLOW,0,g15((c>>3&31)*(16+k)>>5,(c>>11&31)*(16+k)>>5,(c>>19&31)*(16+k)>>5),0); } }
static const char* const NAME[4]={"FLIGHT","RACE","CROWD","BATTLE"};
static void hud(void) { text(16,204,INK_WHITE,NAME[sc]); box(3,200,206,104,8,0,MESH); box(3,201,207,102,6,g15(10,10,10),0); box(2,201,207,1+quo(step*101,STEPS[sc]),6,g15(31,24,8),0); }
static void colours(int),skies(int,int);
#include "scenes.h"

/* ---- the run ---- */
static volatile int fps[4],low[4],load[4],mostc[4],mean[4]; static u32 total;
static void page(void) { skyx=0; skyy=16; plane=0; begin(); }
static void wait_field(void) { u32 f=field; while (field==f); }
static void scene(int k) { u32 first,t0,from; int worst=999; rate=2; for (int i=0;i<3;i++) { page(); end(); } wait_field(); first=field; sc=k; memset(act,0,sizeof act); memset(spk,0,sizeof spk); rs=k*7919+1; step=0; floorat0=k==1?3000:0; plane=0; BOXS(0)=k+1; BOXS(4)=0;
	SET[k].in(); worstbusy=0; most=0; wait_field(); while (field-first<26) wait_field(); page(); end(); while (ready>=0); t0=from=field; busy=0; worstbusy=0; int pics=0; since=clock16();
	for (;step<STEPS[k];) { SET[k].go(); step++; if (k<2) { SET[k].go(); step++; } begin(); SET[k].out(); hud(); end(); if (++pics%30==0) { u32 t=field; int f=quo(1800+(t-from)/2,t-from); if (f<worst) worst=f; from=t; } }
	while (ready>=0); fps[k]=quo(pics*600+(field-t0)/2,field-t0); low[k]=worst; load[k]=worstbusy; mean[k]=quo(busy,pics); mostc[k]=most; for (int i=0;i<nact;i++) { Act* a=&act[i]; ch=(ch<<1|ch>>31)^a->x; ck=(ck<<1|ck>>31)+a->y+ch; ch+=a->z*31+a->a; ck^=ch<<3; } ck+=rs; BOXS(4)=0; if (PART>=0) return; page(); end(); page(); end(); while (field-first<630) wait_field(); total+=field-first; }
static u32 v; static char* secs(char* e,u32 f) { return num(e,(f*1000+2997)/5994,1); } /* 59.94 pictures of the television are a second */
static void result(void) { char b[16]; page(); text(24,10,INK_YELLOW,SYSTEM); text(24,30,INK_GOLD,"SCENE       GAME FPS    LOWEST"); for (int i=0;i<4;i++) { int y=44+i*12; text(24,y,INK_WHITE,NAME[i]); char* p=num(b+16,fps[i],1); text(184-(int)(b+15-p)*8,y,INK_WHITE,p); p=num(b+16,low[i],0); text(264-(int)(b+15-p)*8,y,INK_WHITE,p);
#ifdef TIME
		text(272,y,INK_DIM,num(b+16,load[i],0)); text(272,y+100,INK_DIM,num(b+16,mostc[i],0)); text(272,y+50,INK_GOLD,num(b+16,mean[i],0)); 
#endif
	}
	text(24,98,INK_WHITE,"AT FULL SPEED THIS RUN LASTS"); text(256,98,INK_YELLOW,secs(b+16,total)); text(24,110,INK_WHITE,"SECONDS. YOUR SPEED IN PER CENT ="); { char* p=num(b+16,(total*10000+2997)/5994,0); text(24,122,INK_YELLOW,p); text(24+(int)(b+15-p)*8,122,INK_YELLOW," / SECONDS BY WATCH"); }
	text(24,140,INK_BLUE,"LESS FPS THAN 30 30 30 30 IS THE"); text(24,152,INK_BLUE,"CONSOLE'S OWN LIMIT, NOT A SLOW"); text(24,164,INK_BLUE,"EMULATOR.");
	text(24,182,INK_GOLD,"SAME RUN CHECK"); for (int i=0;i<8;i++) { int q=v>>(28-i*4)&15; b[i]=q<10?'0'+q:'A'+q-10; } b[8]=0; text(152,182,INK_WHITE,b); text(24,194,v==EXPECT?INK_GREEN:INK_RED,v==EXPECT?"AS IT SHOULD BE":"NOT AS IT SHOULD BE"); text(24,208,INK_DIM,"VERSION 1"); end(); }
#ifdef STV /* on this board a pin of the controller port holds the sound processor, not an order */
static void hold(int on) { R8(0x2010007D)=3; R8(0x2010007F)=0; R8(0x2010007B)=0x1F; R8(0x20100077)=on?0x10:0; }
#else
#define hold(on)
#endif
static void smpc(int c) { while (R8(0x20100063)&1); R8(0x20100063)=1; R8(0x2010001F)=c; while (R8(0x20100063)&1); }
static void colours(int g) { copy16(CRAM+512,ground_pal+g*64,128); for (int i=0;i<2;i++) for (int y=0;y<256;y++) { u32 to=VRAM2+0x20000+y*512+i*256; copy32(to,grounds+(g<<16)+y*256,256); }
#ifdef STV /* unused with a ground of this kind, but MAME looks here to see that the ground is a new one */
	V2(0x50)=g+1;
#endif
	}
/* page: the whole picture; else its lower part, and below the mountains only their last colour, or green */
static void skies(int k,int page) { static u32 green[4][64]; for (int y=0;y<4;y++) memset(green[y],y&1?32+42:32+43-1,256); for (int y=0;y<256;y++) { int r=page?y:y+72; const u8* p=r<224?sky+(k*57344)+(r<<8):k&&!page?(const u8*)green[y&3]:sky+(k*57344)+(220+(y&3)<<8); copy32(VRAM2+0x40000+y*512,p,256); copy32(VRAM2+0x40000+y*512+256,p,256); } }
static void set_up(void) { SCU(0xA0)=0xBFFF; SCU(0xA4)=0; V2(0)=0; purge();
	/* the first picture chip: pictures, colours, letters */
	V1(0)=0; V1(2)=3; V1(4)=0; V1(0x0C)=0; for (u32 i=0;i<0x80000;i+=4) R32(VRAM1+i)=0; R16(VRAM1)=0x8000; copy32(VRAM1+ADR_T,tex,sizeof tex); for (int c=0;c<14;c++) for (int m=0;m<4;m++) texa[c][m]=(ADR_T+tex_at[c*4+m])>>3;
	luta=ADR_T+sizeof tex+31&~31; for (int c=0;c<12;c++) for (int t=0;t<NT;t++) { u32 q=TINT[t]; for (int i=0;i<16;i++) { u32 p=tex_pal[c*16+i]; int r=(p&31)*(q&255)>>7,g=(p>>5&31)*(q>>8&255)>>7,b=(p>>10&31)*(q>>16)>>7; if (r>31) r=31; if (g>31) g=31; if (b>31) b=31; R16(VRAM1+luta+((c*NT+t)*16+i)*2)=p?0x8000|g15(r,g,b):0; } }
	for (int t=0;t<8;t++) for (int i=0;i<16;i++) R16(VRAM1+luta+((12*NT+t)*16+i)*2)=i?i==1?0x8421:0x8000|c24(INK[t]):0; lettera=luta+(12*NT+8)*32; copy32(VRAM1+lettera,letters,sizeof letters); filma=lettera+sizeof letters+31&~31;
	/* the second: sky (NBG0) and turned ground (RBG0), both 512 by 256 with 256 colours */
	for (u32 i=0;i<0x120;i+=2) if (i!=4&&i!=8&&i!=10) V2(i)=0; V2(0x0E)=0x130D; for (int i=0;i<16;i+=2) V2(0x10+i)=0xFFFF; V2(0x18)=0x44FF; V2(0x1A)=0xFFFF; V2(0x1C)=0xEEEE; V2(0x1E)=0xEEEE; V2(0x28)=0x0012; V2(0x2A)=0x1200; V2(0x2C)=0; V2(0x2E)=1; V2(0x3C)=2; V2(0x3E)=1; V2(0x78)=0; V2(0x7A)=0xCD00; V2(0x7C)=1; V2(0x7E)=0; V2(0xB4)=1; V2(0xBC)=(0x7F000>>1)>>16; V2(0xBE)=(0x7F000>>1)&0xFFFE; V2(0xE0)=0x0020; V2(0xF0)=0x0606; V2(0xF2)=0x0606; V2(0xF4)=0x0606; V2(0xF6)=0x0606; V2(0xF8)=2; V2(0xFC)=3; V2(0xAC)=(0x7E000>>1)>>16; V2(0xAE)=(0x7E000>>1)&0xFFFF; R16(VRAM2+0x7E000)=0x8000|g15(3,2,6);
	for (int s=0;s<4;s++) for (int i=0;i<1280;i++) R32(VRAM2+s*0x1400+i*4)=0x80000000; copy16(CRAM,sky_pal,512);
	/* the sound */
	smpc(7); hold(1); R16(0x25B00400)=0x020F; for (u32 i=0;i<0x8000;i+=2) R16(SRAM+i)=0; copy16(SRAM,snd68,sizeof snd68); copy16(SRAM+0x2000,wave,sizeof wave); smpc(6); hold(0);
	/* the second processor, then the interrupts: picture ends, picture begins, sending done */
	RAW(asked)=0; RAW(done)=0; { extern void slave_start(void); smpc(3); R32(0x26000250)=(u32)slave_start; R32(0x260002AC)=0x060FFF00; for (vu32 i=0;i<2000;i++); smpc(2); }
	R16(0xFFFFFEE0)=1; R8(0xFFFFFE16)=2; R8(0xFFFFFE10)=1; R8(0xFFFFFE11)=0; SCU(0xA4)=0; SCU(0xA0)=0xBFFF&~(1|2|0x800
#ifdef STV
	|0x2000
#endif
	); __asm__ volatile("ldc %0,sr"::"r"(0)); }
int main(void) { set_up(); skies(0,1); rate=1; farz=9000; for (int i=0;i<3;i++) { page(); end(); } V2(0)=0x8000;
	if (PART>=0) for (;;) { scene(PART);
#ifdef TIME
		char b[16]; page(); text(24,30,INK_WHITE,num(b+16,worstbusy,0)); text(24,50,INK_WHITE,num(b+16,busy/150,0)); text(24,70,INK_WHITE,num(b+16,most,0)); text(24,90,INK_WHITE,num(b+16,fps[PART],1)); end(); for (int i=0;i<60;i++) wait_field();
#endif
	}
	for (int i=0;i<240;i++) { if (i<3) { page(); text(160-4*((int)sizeof SYSTEM-1),30,INK_YELLOW,SYSTEM); text(40,72,INK_WHITE,"FOUR SCENES, 10 SECONDS EACH."); text(8,88,INK_WHITE,"IT PLAYS BY ITSELF, NOTHING TO PRESS."); text(16,116,INK_GOLD,"TAKE THE TIME WITH A WATCH FROM THE"); text(16,130,INK_GOLD,"FIRST SCENE TO THE RESULT PAGE."); text(16,200,INK_DIM,"VERSION 1"); end(); } wait_field(); }
	total=0; ch=ck=0; for (int k=0;k<4;k++) scene(k); v=ch^(ck<<7|ck>>25); BOXS(0)=0; page(); end(); wait_field(); wait_field(); skies(1,1); for (int i=0;i<3;i++) result(); for (;;); }
