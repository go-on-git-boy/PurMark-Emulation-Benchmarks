static int LOOP,ONLY=-1; static float FIXT=-1; static int LOOPN=2,LOOPB=0;
#define CT (FIXT>=0?FIXT:T)
static int NOTEXT; static float WIDER=0; static int NOSHAKE;
#define SHV (NOSHAKE?0:g.shake)
#define SKIP(i) if (ONLY>=0&&(i)!=ONLY) continue;
static void hook(int id,float x,float y,float z);
static float hk2[300][4]; static void hook2(int,float,float,float,float);
typedef unsigned u32; typedef volatile unsigned vu32; typedef unsigned short u16; typedef unsigned char u8;
#include "font.h"
#define R(a) (*(vu32*)(a))
#define P(a) R(0xA05F8000+(a))
#define APART __attribute__((noinline)) /* one very large function made the compiler (gcc 13.3) mix up places on the stack */
static void packet(const void*);
void* memset(void* d,int c,u32 n) { u8* p=d; while (n--) *p++=c; return d; }
void* memcpy(void* d,const void* s,u32 n) { u8* p=d; const u8* q=s; while (n--) *p++=*q++; return d; }

volatile u32 irqs, ticks;
static vu32* sq = (vu32*)0xE0000000;
typedef union { u32 u[8]; float f[8]; } W;

static float fsin(float x) { /* period 1 */
	x-=(int)x; if (x<0) x+=1; float s=1; if (x>=.5f) { x-=.5f; s=-1; } if (x>.25f) x=.5f-x; x*=6.2831853f; float y=x*x;
	return s*x*(1-y*(1/6.f-y*(1/120.f-y/5040.f))); }
static float fcos(float x) { return fsin(x+.25f); }
static float fabsf_(float x) { return x<0?-x:x; }
static float fsqrt_(float x) { return __builtin_sqrtf(x); }
static u32 rs=1; static u32 rnd(void) { rs=rs*1103515245u+12345u; return rs>>8; }
static float rn(void) { return (rnd()&0xffff)*(1/65536.f); }

/* ---- tile accelerator ---- */
static u32 npoly,npts;
static inline void send(const u32* d) { for (int i=0;i<8;i++) sq[i]=d[i]; packet((void*)sq); sq=(vu32*)(0xE0000000|(((u32)sq+32)&0x3f)); }
enum { OPAQUE=0, SEETHROUGH=2, CUTOUT=4 };
static void hdr(int list,int src,int dst,int depth,int write,u32 tcw,int us,int vs,int cull) {
	W w; w.u[0]=0x80000002|(list<<24)|(tcw?8:0); w.u[1]=((u32)depth<<29)|(cull<<27)|(write?0:1<<26);
	w.u[2]=((u32)src<<29)|(dst<<26)|(2<<22)|(list!=OPAQUE?1<<20:0)|(1<<13)|((list==OPAQUE?1:3)<<6)|(us<<3)|vs; w.u[3]=tcw; w.u[4]=w.u[5]=w.u[6]=w.u[7]=0; send(w.u); }
static void vtx(float x,float y,float z,float u,float v,u32 c,int end) { W w; w.u[0]=end?0xF0000000:0xE0000000; w.f[1]=x;w.f[2]=y;w.f[3]=z;w.f[4]=u;w.f[5]=v;w.u[6]=c;w.u[7]=0; send(w.u); }
static void quad(float x,float y,float w,float h,float z,float u0,float v0,float u1,float v1,u32 a,u32 b) {
	vtx(x,y+h,z,u0,v1,b,0); vtx(x,y,z,u0,v0,a,0); vtx(x+w,y+h,z,u1,v1,b,0); vtx(x+w,y,z,u1,v0,a,1); npoly+=2; }
static void eol(void) { W w={{0}}; send(w.u); }

/* ---- textures: all calculated at the start ---- */
#define VR 0xA4000000u /* 64-bit area */
#define TX_SKY(i) (0x400000u+(i)*0x20000u) /* four of 256x256, one for every scene */
#define TX_WALL   0x480000u
#define TX_SKIN(i) (0x600000u+(i)*0x20000u) /* eight cats: fur, eye and 24 other colors */
#define TX_AMP    0x4A0000u
#define TX_TONGUE 0x4C0000u
#define TX_FLOOR  0x4E0000u
#define TX_MAP    0x500000u /* the color picture of the public domain models */
#define TX_GLOW   0x520000u
#define TX_FONT   0x528000u
#define TX_FIRE   0x540000u /* two of 128x128, calculated new for every picture */
#define TX_LIVE(i) (0x560000u+(i)*0x20000u) /* two times two of 256x256, new for every picture */
#define TX_SMOKE  0x5E0000u
#define TX_LID    0x5E8000u /* the big eyes: lids with a hole, and a whole small eye */
#define TX_LITTLE 0x5F8000u
#define T565(a) ((1u<<27)|((a)>>3))
#define T4444(a) ((2u<<27)|((a)>>3))
static u16 tw[256]; static u32 twid(int x,int y) { return tw[y]|(tw[x]<<1); }
static float hash(int x,int y) { u32 h=x*374761393u+y*668265263u; h=(h^(h>>13))*1274126177u; return ((h^(h>>16))&0xffff)*(1/65536.f); }
static float noise(float x,float y,int m) { int i=(int)x,j=(int)y; float a=x-i,b=y-j; a=a*a*(3-2*a); b=b*b*(3-2*b);
	#define H(p,q) hash((p)&(m-1),(q)&(m-1))
	return (H(i,j)*(1-a)+H(i+1,j)*a)*(1-b)+(H(i,j+1)*(1-a)+H(i+1,j+1)*a)*b; }
static u32 c565(float r,float g,float b) { int R=r*31,G=g*63,B=b*31; if (R>31)R=31; if (G>63)G=63; if (B>31)B=31; if(R<0)R=0; if(G<0)G=0; if(B<0)B=0; return (R<<11)|(G<<5)|B; }
static void put16(u32 t,int x,int y,u32 c) { *(volatile u16*)(VR+t+twid(x,y)*2)=c; }
static float power(float x,int up) { float l=0,y; if (up) { int n=(int)x; if (x<n) n--; float f=x-n,s=1,b=1.41421356f; for (int i=0;i<20;i++) { f*=2; if (f>=1) { s*=b; f-=1; } b=fsqrt_(b); } while (n>0) { s*=2; n--; } while (n<0) { s*=.5f; n++; } return s; } while (x>=2) { x*=.5f; l+=1; } while (x<1) { x*=2; l-=1; } y=.5f; for (int i=0;i<20;i++) { x*=x; if (x>=2) { x*=.5f; l+=y; } y*=.5f; } return l; }
/* ---- the view ---- */
static float M[12]; /* turn and place of the camera */
static float zoom=560,edge[4]; /* how many points of the screen one step to the side is at depth 1 */
static float VP[12]; /* the same with the size of the screen in it: x and y times depth, depth */
static APART void view(float cx,float cy,float cz,float yaw,float pitch,float roll) { float s=fsin(yaw),c=fcos(yaw),sp=fsin(pitch),cp=fcos(pitch),R=fsin(roll),C=fcos(roll);
	float a[3]={c,0,-s},b[3]={s*sp,cp,c*sp}; for (int i=0;i<3;i++) { M[i]=a[i]*C+b[i]*R; M[4+i]=b[i]*C-a[i]*R; } M[8]=s*cp; M[9]=-sp; M[10]=c*cp;
	for (int i=0;i<12;i+=4) M[i+3]=-(M[i]*cx+M[i+1]*cy+M[i+2]*cz);
	for (int i=0;i<4;i++) { VP[i]=M[i]*zoom+M[8+i]*320; VP[4+i]=M[8+i]*240-M[4+i]*zoom; VP[8+i]=M[8+i]; }
	float a1=1/fsqrt_(zoom*zoom+320*320),b1=1/fsqrt_(zoom*zoom+240*240); edge[0]=zoom*a1; edge[1]=320*a1; edge[2]=zoom*b1; edge[3]=240*b1; }
static float XM[16];
#define FTRV(x,y,z,w) do { float X_=XM[0]*x+XM[4]*y+XM[8]*z+XM[12]*w,Y_=XM[1]*x+XM[5]*y+XM[9]*z+XM[13]*w,Z_=XM[2]*x+XM[6]*y+XM[10]*z+XM[14]*w,W_=XM[3]*x+XM[7]*y+XM[11]*z+XM[15]*w; x=X_; y=Y_; z=Z_; w=W_; } while (0)
#define PREF(q) packet((const void*)(q))
static vu32* sq2(void) { vu32* q=sq; sq=(vu32*)(0xE0000000|(((u32)sq+32)&0x3f)); return q; } /* the two store queues take turns */
static void xmtrx(const float* p) { for (int i=0;i<16;i++) XM[i]=p[i]; }
static u32 shorts(float u,float v) { W a,b; a.f[0]=u; b.f[0]=v; return (a.u[0]&0xffff0000)|b.u[0]>>16; } /* two short floats: saves memory in the console's list of points */

/* ---- light: a color for each of 64 steps from shade to sun, every scene has its own ---- */
static float LX=.48f,LY=.72f,LZ=-.5f; /* where the light comes from */
static u32 lit[64];
static void lights(float r0,float g0,float b0,float r1,float g1,float b1) { for (int i=0;i<64;i++) { float l=i/63.f; int r=(r0+(r1-r0)*l)*255,g=(g0+(g1-g0)*l)*255,b=(b0+(b1-b0)*l)*255; lit[i]=0xff000000|r<<16|g<<8|b; } }

/* ---- poses: three rows of turned x, y, z and the place ---- */
typedef struct { float m[12]; } Pose;
typedef struct { float x,y,z; } P3;
static Pose placed(float x,float y,float z,float turn,float size) { float s=fsin(turn)*size,c=fcos(turn)*size; Pose p={{c,0,s,x, 0,size,0,y, -s,0,c,z}}; return p; }
/* a part that turns around its own point: around z, then x, then y */
static APART void turned(Pose* o,const Pose* p,float x,float y,float z,float rx,float ry,float rz,float size) { float s=fsin(rx),c=fcos(rx),S=fsin(ry),C=fcos(ry),t=fsin(rz),k=fcos(rz); float a[9]={C,S*s,S*c, 0,c,-s, -S,C*s,C*c},q[9]; for (int i=0;i<9;i+=3) { q[i]=(a[i]*k+a[i+1]*t)*size; q[i+1]=(a[i+1]*k-a[i]*t)*size; q[i+2]=a[i+2]*size; }
	Pose r; for (int i=0;i<12;i+=4) { const float* m=p->m+i; for (int e=0;e<3;e++) r.m[i+e]=m[0]*q[e]+m[1]*q[3+e]+m[2]*q[6+e]; r.m[i+3]=m[0]*x+m[1]*y+m[2]*z+m[3]; } *o=r; }
static float LP[12],LL[3]; static const Pose* now_at; static float ambient=24;
static APART void at(const Pose* p) { now_at=p; const float* q=p->m; for (int i=0;i<3;i++) { const float* v=VP+i*4; for (int k=0;k<4;k++) LP[i*4+k]=v[0]*q[k]+v[1]*q[4+k]+v[2]*q[8+k]+(k==3?v[3]:0); } float l=36/fsqrt_(q[0]*q[0]+q[4]*q[4]+q[8]*q[8]); for (int k=0;k<3;k++) LL[k]=(q[k]*LX+q[4+k]*LY+q[8+k]*LZ)*l; }
static void usexf(void) { float m[16]; for (int k=0;k<4;k++) { for (int i=0;i<3;i++) m[k*4+i]=LP[i*4+k]; m[k*4+3]=0; } xmtrx(m); }
static P3 world(P3 a) { const float* m=now_at->m; P3 r={m[0]*a.x+m[1]*a.y+m[2]*a.z+m[3],m[4]*a.x+m[5]*a.y+m[6]*a.z+m[7],m[8]*a.x+m[9]*a.y+m[10]*a.z+m[11]}; return r; }
/* can a ball at this place be seen */
static int seen(float x,float y,float z,float r) { r+=WIDER; float d=M[8]*x+M[9]*y+M[10]*z+M[11],s=fabsf_(M[0]*x+M[1]*y+M[2]*z+M[3]),h=fabsf_(M[4]*x+M[5]*y+M[6]*z+M[7]); return d>-r+.3f&&s*edge[0]-d*edge[1]<r&&h*edge[2]-d*edge[3]<r; }

typedef struct { float x,y,iz; u32 c,uv; } RP;
static inline RP moved(float X,float Y,float Z) { register float x=X; register float y=Y; register float z=Z; register float w=1; FTRV(x,y,z,w); RP p; float iz=z>.2f?1/z:-1; p.x=x*iz; p.y=y*iz; p.iz=iz; return p; }
/* MAME passes over the bit for packed texture places and takes two whole numbers, so the arcade boards get the second one too */
#ifdef BOARD
#define SECOND(o,uv) o[5]=(uv)<<16
#else
#define SECOND(o,uv) (void)0
#endif
static inline void give(const RP* p,int end) { vu32* w=sq2(); volatile float* f=(volatile float*)w; w[0]=end?0xF0000000:0xE0000000; f[1]=p->x; f[2]=p->y; f[3]=p->iz; w[4]=p->uv; SECOND(w,p->uv); w[6]=p->c; PREF(w); }
static u32 fogged=2u<<22; /* 0: into the haze, 2: never */
/* haze from near to far in one color: the console's own table, by depth */
static void haze(float from,float to,u32 color) { P(0xB0)=color; int e=0; float f=to; while (f>=2) { f*=.5f; e++; } P(0xB8)=((int)(f*128)<<8)|e; P(0xBC)=0xffffffff; P(0xC0)=0; for (int i=0;i<128;i++) { int a[2]; for (int k=0;k<2;k++) { int j=i+k; float d=to/((float)(1<<(j>>4))*(16+(j&15))/16.f),t=(d-from)/(to-from); a[k]=t<0?0:t>1?255:(int)(t*255); } P(0x200+i*4)=a[0]<<8|a[1]; } fogged=0; }
static void solid(u32 tcw,int us,int vs,int shadowed) { vu32* h=sq2(); h[0]=0x8000000B|(shadowed?0x80:0); h[1]=6u<<29; h[2]=1u<<29|fogged|1<<13|1<<6|us<<3|vs; h[3]=tcw; PREF(h); }
/* a strip of n pairs; pairs that are too close are left out */
static void band(const RP* a,const RP* b,int n,int step) { int run=0; for (int i=0;i<n;i+=step) { int ok=a[i].iz>0&&b[i].iz>0; if (!ok) { run=0; continue; } int next=i+step<n&&a[i+step].iz>0&&b[i+step].iz>0; if (!run&&!next) continue; give(b+i,0); give(a+i,!next); npts+=2; if (run) npoly+=2; run++; } }

/* ---- clay: bent tubes and balls, a bit lumpy as if made by hand. Every ring gets a matrix of its own that also calculates the light ---- */
/* the color picture of a cat and everything around it: fur, eye, the net of the microphone, and 32 cells of one color each */
enum { EYE,PINK,TOOTH,DARK,MOUTH,LIP,TONGUE,GOLD,STRING,FLESH,WINE,NECK,METAL,BLACK,GUM,BONE,WOOD,VELVET,NIGHT,BILE,BRUISE,WHITE,RED,SKIN,WOUND,WOUNDG,COLORS,FUR=64 };
static const u8 clay[COLORS][3]={{240,184,172},{224,112,140},{234,223,190},{58,20,32},{34,6,15},{176,74,92},{216,90,120},{255,208,64},{236,236,244},{224,168,144},{140,18,42},{58,32,22},{208,208,216},{34,30,40},{176,58,84},{240,228,200},{150,96,54},{170,20,50},{30,14,40},{200,208,72},{100,60,130},{255,255,255},{220,40,50},{184,120,136},{232,232,240},{255,208,64}};
static const u8 furs[8][3][3]={{{185,128,63},{110,68,32},{232,184,120}},{{138,132,148},{74,70,86},{196,192,204}},{{230,220,203},{176,164,140},{255,255,255}},{{92,76,90},{40,26,38},{140,120,140}},{{208,138,88},{138,74,36},{240,180,136}},{{168,154,128},{110,98,76},{212,200,176}},{{126,110,132},{70,54,76},{170,154,176}},{{185,128,63},{110,68,32},{232,184,120}}};
#ifdef STAT /* where the time goes */
static struct { char name[8]; u32 pad[2],t[12]; } prof __attribute__((aligned(32)))={"DCPROF##"}; static u32 mark_;
#define MARK(k) (mark_=(k),own_=0);
#else
#define MARK(k) (mark_=(k),own_=0);
#endif
static u32 skin; /* which of the pictures */
static u32 cell(int c,float u,float v) { if (c==FUR) return shorts(.008f+.484f*u,.008f+.484f*v); return shorts(((c&7)+.06f+.88f*u)*.125f,.5f+((c>>3)+.06f+.88f*v)*.125f); }
#define RING 9
static float ring_c[8][RING],ring_s[8][RING]; static RP rp[2][RING];
static void clay_start(void) { for (int k=0;k<8;k++) for (int i=0;i<RING;i++) { float r=1+(hash(i&7,k+40)-.5f)*.13f; ring_c[k][i]=fcos(i/8.f)*r; ring_s[k][i]=fsin(i/8.f)*r; } }
typedef struct { float x,y,z; u32 uv; float nx,ny,nz,one; } MV;
static P3 lo; static float ls=1; /* place and size inside the pose */
static int fine=1; /* every point of a ring, or every second */
enum { PLAIN,BALL }; enum { SIDE_X,SIDE_Z,SIDE_Y };
/* a tube from a over b to c. The color changes at ring "change" */
static APART void tube(P3 a,P3 b,P3 c,float ra,float rb,float rc,float flat,int kind,int rings,int c0,int change,int c1,int side) { int now=0,good=0,step=fine?1:2; float inv=1.f/(rings-1); float sx=side==SIDE_X,sy=side==SIDE_Y,sz=side==SIDE_Z; if (!fine&&rings>4) rings=(rings+1)/2,change=(change+1)/2,inv=1.f/(rings-1);
	a.x=a.x*ls+lo.x; a.y=a.y*ls+lo.y; a.z=a.z*ls+lo.z; b.x=b.x*ls+lo.x; b.y=b.y*ls+lo.y; b.z=b.z*ls+lo.z; c.x=c.x*ls+lo.x; c.y=c.y*ls+lo.y; c.z=c.z*ls+lo.z; ra*=ls; rb*=ls; rc*=ls;
	for (int k=0;k<rings;k++) { float t=k*inv,o=1-t,A=o*o,B=2*o*t,C=t*t; float ex=2*(o*(b.x-a.x)+t*(c.x-b.x)),ey=2*(o*(b.y-a.y)+t*(c.y-b.y)),ez=2*(o*(b.z-a.z)+t*(c.z-b.z));
		float e=1/(ex*ex+ey*ey+ez*ez+1e-9f),d=sx*ex+sy*ey+sz*ez,wx=sx-ex*d*e,wy=sy-ey*d*e,wz=sz-ez*d*e,l=1/fsqrt_(wx*wx+wy*wy+wz*wz+1e-9f); wx*=l; wy*=l; wz*=l; l=fsqrt_(e); float ux=(ey*wz-ez*wy)*l,uy=(ez*wx-ex*wz)*l,uz=(ex*wy-ey*wx)*l;
		float r=kind==BALL?rb*fsqrt_(1.002f-(t*2-1)*(t*2-1)):t<.5f?ra+(rb-ra)*t*2:rb+(rc-rb)*(t*2-1),r2=r*flat,px=a.x*A+b.x*B+c.x*C,py=a.y*A+b.y*B+c.y*C,pz=a.z*A+b.z*B+c.z*C; int f=(k*3+rings+c0)&7; const float* cc=ring_c[f],*ss=ring_s[f]; float v0=(k&1)?.9f:.1f; int col=k<=change?c0:c1;
		float m[16]; for (int i=0;i<3;i++) { const float* v=LP+i*4; m[i]=(v[0]*wx+v[1]*wy+v[2]*wz)*r; m[4+i]=(v[0]*ux+v[1]*uy+v[2]*uz)*r2; m[8+i]=0; m[12+i]=v[0]*px+v[1]*py+v[2]*pz+v[3]; }
		if (m[14]<r*1.2f*fsqrt_(LP[8]*LP[8]+LP[9]*LP[9]+LP[10]*LP[10])+.25f) { good=0; continue; } m[3]=wx*LL[0]+wy*LL[1]+wz*LL[2]; m[7]=ux*LL[0]+uy*LL[1]+uz*LL[2]; m[11]=0; m[15]=ambient; xmtrx(m);
		RP* q=rp[now]; for (int i=0;i<RING;i+=step) { register float x=cc[i]; register float y=ss[i]; register float z=0; register float w=1; FTRV(x,y,z,w); float iz=1/z; q[i].x=x*iz; q[i].y=y*iz; q[i].iz=iz; int s=(int)w; q[i].c=lit[s<0?0:s>63?63:s]; }
		if (good) { RP* p=rp[now^1]; for (int i=0;i<RING;i+=step) { float u=fabsf_(i-4.f)*.25f; q[i].uv=cell(col,u,v0); p[i].uv=cell(col,u,1-v0); } band(p,q,RING,step); }
		good=1; now^=1; } }
static P3 v3(float x,float y,float z) { P3 p={x,y,z}; return p; }
static void ball(float x,float y,float z,float rx,float ry,int rings,int c) { tube(v3(x,y-ry,z),v3(x,y,z),v3(x,y+ry,z),0,rx,0,1,BALL,rings,c,99,c,SIDE_X); }
static void clayhead(void) { solid(skin,5,5,0); }
/* a box with flat sides in one color, or with a picture over every side when color is below 0 */
static void box(float x0,float y0,float z0,float x1,float y1,float z1,int col) { usexf(); static const u8 s[5][4]={{0,2,1,3},{5,7,4,6},{4,6,0,2},{1,3,5,7},{2,6,3,7}}; static const signed char n[5][3]={{0,0,-1},{0,0,1},{-1,0,0},{1,0,0},{0,1,0}}; RP p[8]; for (int i=0;i<8;i++) { p[i]=moved(i&1?x1:x0,i&2?y1:y0,i&4?z1:z0); if (p[i].iz<0) return; }
	for (int k=0;k<5;k++) { int l=n[k][0]*LL[0]+n[k][1]*LL[1]+n[k][2]*LL[2]+ambient; u32 c=lit[l<0?0:l>63?63:l]; for (int i=0;i<4;i++) { RP* q=p+s[k][i]; q->c=c; q->uv=col<0?shorts(i>>1,i&1?0:1):cell(col,i>>1,i&1); give(q,i==3); } npoly+=2; npts+=4; } }

/* ---- what throws a shadow: from a to b, r wide. Kept until the list for shadows is open ---- */
typedef struct { P3 a,b; float r,ground; } Shadow; static Shadow shadows_[160]; static int nshadow; static float ground;
static void cast(P3 a,P3 b,float r) { if (nshadow<160) shadows_[nshadow++]=(Shadow){world(a),world(b),r,ground-.05f}; }
static void tri3(const float* a,const float* b,const float* c) { vu32* w=sq2(); volatile float* f=(volatile float*)w; w[0]=0xF0000000; f[1]=a[0]; f[2]=a[1]; f[3]=a[2]; f[4]=b[0]; f[5]=b[1]; f[6]=b[2]; f[7]=c[0]; PREF(w); w=sq2(); f=(volatile float*)w; f[0]=c[1]; f[1]=c[2]; w[2]=w[3]=w[4]=w[5]=w[6]=w[7]=0; PREF(w); }
/* each shadow is a closed solid from the limb down to the ground, along the light: 12 triangles */
static APART void shadows(void) { static const u8 t[36]={0,1,2,1,3,2, 4,6,5,5,6,7, 0,4,1,1,4,5, 2,3,6,3,7,6, 0,2,4,2,6,4, 1,5,3,3,5,7}; Pose w=placed(0,0,0,0,1); at(&w); usexf();
	for (int n=0;n<nshadow;n++) { const Shadow* s=shadows_+n; P3 e[2]={s->a,s->b}; float p[8][3],q[8][3]; float dx=e[1].x-e[0].x+(e[1].y-e[0].y)*(-LX/LY),dz=e[1].z-e[0].z+(e[1].y-e[0].y)*(-LZ/LY),l=s->r/fsqrt_(dx*dx+dz*dz+1e-4f),wx=-dz*l,wz=dx*l,gx=dx*l,gz=dz*l; int bad=0;
		for (int i=0;i<2;i++) for (int j=0;j<2;j++) { float S=j?1:-1,E=i?1:-1,X=e[i].x+wx*S+gx*E,Z=e[i].z+wz*S+gz*E,h=e[i].y-s->ground; float* o=p[i*2+j]; o[0]=X; o[1]=e[i].y; o[2]=Z; o=p[4+i*2+j]; o[0]=X-h*(LX/LY); o[1]=s->ground; o[2]=Z-h*(LZ/LY); }
		for (int i=0;i<8;i++) { RP r=moved(p[i][0],p[i][1],p[i][2]); if (r.iz<0) { bad=1; break; } q[i][0]=r.x; q[i][1]=r.y; q[i][2]=r.iz; }
		if (bad) continue; for (int i=0;i<12;i++) { if (i==0||i==11) { vu32* h=sq2(); h[0]=0x81000000; h[1]=i?1u<<29:0; h[2]=h[3]=0; PREF(h); } tri3(q[t[i*3]],q[t[i*3+1]],q[t[i*3+2]]); } } }

/* ---- models from lists (model.py, or tubes that were written down): one matrix for the places, the light with one more instruction for each corner ---- */
typedef struct { const MV* v; const u8* s; int n; float at[3]; } Part;
static APART void model(const Part* p,const Pose* o,u32 tcw,int size,int shadowed) { at(o); usexf(); float near=LP[11]; if (near<-3) return; const MV* v=p->v; const u8* s=p->s; solid(tcw,size,size,shadowed);
	register float a=LL[0],b=LL[1],c=LL[2],d=ambient;
	for (int k=p->n;k;k--) { int n=*s++; const MV* e=v+n; if (near<6) { int bad=0; for (const MV* t=v;t<e;t++) if (LP[8]*t->x+LP[9]*t->y+LP[10]*t->z+near<.3f) bad=1; if (bad) { v=e; continue; } } npoly+=n-2; npts+=n;
		for (;v<e;v++) {  register float x=v->x; register float y=v->y; register float z=v->z; register float w=1; FTRV(x,y,z,w); float iz=1/z,X=x*iz,Y=y*iz; vu32* o=sq2(); volatile float* f=(volatile float*)o; o[0]=v==e-1?0xF0000000:0xE0000000; f[1]=X; f[2]=Y; f[3]=iz; o[4]=v->uv; SECOND(o,v->uv);
			x=v->nx; y=v->ny; z=v->nz; w=1; w=x*a+y*b+z*c+d; int i=(int)w; o[6]=lit[i<0?0:i>63?63:i]; PREF(o); } } }

/* ---- pictures that always look at the camera, for the lists of holes and glass ---- */
static int spot(float x,float y,float z,float* X,float* Y,float* iz) { float d=VP[8]*x+VP[9]*y+VP[10]*z+VP[11]; if (d<.4f) return 0; *iz=1/d; *X=(VP[0]*x+VP[1]*y+VP[2]*z+VP[3])**iz; *Y=(VP[4]*x+VP[5]*y+VP[6]*z+VP[7])**iz; return 1; }
static void card3(float x,float y,float z,float w,float h,float u0,float v0,float u1,float v1,u32 a,u32 b) { float X,Y,iz; if (!spot(x,y,z,&X,&Y,&iz)) return; w*=zoom*iz; h*=zoom*iz; if (X+w<0||X-w>640||Y+h<0||Y-h>480) return; quad(X-w,Y-h,2*w,2*h,iz,u0,v0,u1,v1,a,b); npts+=4; }
/* a ray of light from one place to another */
static void ray(P3 a,P3 b,float ra,float rb,u32 c0,u32 c1) { float X,Y,i,U,V,j; if (!spot(a.x,a.y,a.z,&X,&Y,&i)||!spot(b.x,b.y,b.z,&U,&V,&j)) return; float dx=U-X,dy=V-Y,l=1/fsqrt_(dx*dx+dy*dy+1); dx*=l*zoom; dy*=l*zoom; ra*=i; rb*=j; vtx(X-dy*ra,Y+dx*ra,i,0,.5f,c0,0); vtx(X+dy*ra,Y-dx*ra,i,1,.5f,c0,0); vtx(U-dy*rb,V+dx*rb,j,0,.5f,c1,0); vtx(U+dy*rb,V-dx*rb,j,1,.5f,c1,1); npoly+=2; npts+=4; }
static APART void text(float x,float y,float s,u32 c,const char* t) { if (NOTEXT) return; for (;*t;t++,x+=7*s) { int g=*t-32; if (g<=0||g>95) continue; float u=(g&7)/16.f+(g>>6)*.5f,v=(g>>3&7)/8.f; quad(x,y,7*s,12*s,90,u,v,u+7/128.f,v+12/128.f,c,c); } }
static char* num(char* p,int v,int w) { p+=w; char* e=p; *p=0; do { *--p='0'+v%10; v/=10; w--; } while (v&&w>0); while (w-->0) *--p=' '; return e; }
#include "colormap.h"
#include "art.h"
#include "models.h"
#include "load.h"
/* ---- the four scenes. solid parts first, then what throws shadows, then glass ---- */
typedef struct { float x,y,z,vx,vy,vz,life; } Bit;
static struct { Bit bits[96]; float shake,s[24],v[24]; } g; /* everything that belongs to the SAME RUN CHECK */
static u32 step; enum { FLIGHT,RACE,CROWD,BATTLE };
static const char* const name[4]={"FLIGHT","RACE","CROWD","BATTLE"};
#define SKIN_T(i) T565(TX_SKIN(i))
static float cx_(float z) { return 7*fsin(z*.00557f)+z*z*.0011f; }
static float cy_(float z) { return 1.4f*fsin(z*.0119f); }
static float hills(float x,float z) { return 2.6f*fsin(x*.0143f+.159f)*fcos(z*.0127f)+1.2f*fsin(x*.0334f+z*.0207f); }

/* one step of the game: plus, minus, times and divided by, so that every emulator gets the same. Sparks, drops and dust push each other away, cars keep their distance */
static APART void logic(int part) { float T=(int)step/60.f; static const float fall[4]={.002f,-.006f,-.002f,-.007f}; int every=part==BATTLE?1:part==RACE?2:4;
	if (step%every==0) for (int i=0,m=1;i<(part==BATTLE?72:96)&&m;i++) if (g.bits[i].life<=0) { m--; Bit* p=&g.bits[i]; float a=rn()-.5f,b=rn()-.5f; p->life=1; p->vx=a*.12f; p->vz=b*.12f;
		if (part==FLIGHT) { p->x=a*30+3; p->y=3+rn()*10; p->z=b*30+6; p->vy=.05f; } else if (part==RACE) { p->x=(rnd()&1?3.f:-3.f)+a; p->y=1.6f; p->z=-2+rn()*20; p->vy=.08f+rn()*.1f; p->vz=-.1f; } else if (part==CROWD) { p->x=a*14; p->y=rn()*9+3; p->z=b*8+4; p->vy=0; } else { p->x=(float)((int)(rnd()&3)*2-3)*3.2f+a; p->y=.5f; p->z=12; p->vy=.17f+rn()*.14f; } }
	int many=part==BATTLE?72:96; for (int i=0;i<many;i++) { Bit* p=&g.bits[i]; if (p->life<=0) continue; p->x+=p->vx; p->y+=p->vy; p->z+=p->vz; p->vy+=fall[part]; if (p->y<.1f) { p->y=.1f; p->vy*=-.6f; } p->life-=.0085f; for (int j=0;j<many;j++) if (j!=i&&g.bits[j].life>0) { float dx=g.bits[j].x-p->x,dy=g.bits[j].y-p->y,dz=g.bits[j].z-p->z,d=.0015f/(dx*dx+dy*dy+dz*dz+.4f); p->vx-=dx*d; p->vy-=dy*d; p->vz-=dz*d; } }
	int beat=step%(part==BATTLE?15:part==RACE?20:40)==0; if (beat) g.shake=1; g.shake*=.9f;
	for (int i=0;i<24;i++) { float want=part==RACE?fsin(T*(.05f+i*.006f)+i*.37f)*2.6f:fsin(T*.21f+i*.31f); g.v[i]=g.v[i]*.94f+(want-g.s[i])*.004f; for (int j=0;j<24;j++) if (j!=i) { float d=g.s[i]-g.s[j]; g.v[i]+=d*.0004f/(d*d+.2f); } g.s[i]+=g.v[i]; } }

/* a loudspeaker that breathes: a box whose front is a picture of cones and bends in and out */
static APART void amp(const Pose* p,float breath,int close) { at(p); usexf(); RP q[5][5]; int n=close?5:3; float s=1.f/(n-1); int l=ambient-LL[2]; u32 c=lit[l<0?0:l>63?63:l]; for (int j=0;j<n;j++) for (int i=0;i<n;i++) { float u=i*s,v=j*s,b=(u*(1-u)+v*(1-v)*.8f)*breath; RP r=moved(u-.5f+(u-.5f)*b*.3f,1-v+(.5f-v)*b*.2f,-.32f-b); r.uv=shorts(u,v); r.c=c; q[j][i]=r; }
	solid(T565(TX_AMP),5,5,1); for (int j=0;j+1<n;j++) band(q[j],q[j+1],n,1);
	static const float side[3][4][3]={{{-.5f,0,.32f},{-.5f,1,.32f},{-.5f,0,-.32f},{-.5f,1,-.32f}},{{.5f,0,-.32f},{.5f,1,-.32f},{.5f,0,.32f},{.5f,1,.32f}},{{-.5f,1,-.32f},{-.5f,1,.32f},{.5f,1,-.32f},{.5f,1,.32f}}}; for (int k=0;k<3;k++) { float t=ambient+(k==0?-LL[0]:k==1?LL[0]:LL[1]); int e=(int)t; c=lit[e<0?0:e>63?63:e]; RP w[4]; int bad=0; for (int i=0;i<4;i++) { w[i]=moved(side[k][i][0],side[k][i][1],side[k][i][2]); if (w[i].iz<0) bad=1; w[i].uv=shorts((i>>1)*.02f+.2f,(i&1)*.02f+.03f); w[i].c=c; } if (!bad) { for (int i=0;i<4;i++) give(w+i,i==3); npts+=4; npoly+=2; } } }
static void sky(u32 tcw,float turn) { hdr(OPAQUE,1,0,6,1,tcw,5,5,0); for (int i=-1;i<5;i++) quad(i*160,0,160,480,.0002f,turn+i*.25f,.08f,turn+i*.25f+.25f,.92f,0xffffffff,0xffffffff); }
/* a field of w by h points that a small function places */
static RP field[2][48]; static void ground_of(int w,int h,P3 (*f)(int,int),u32 (*c)(int,int),float us,float vs,u32 tcw) { Pose o=placed(0,0,0,0,1); at(&o); usexf(); solid(tcw,5,5,1); for (int j=0;j<h;j++) { RP* q=field[j&1]; for (int i=0;i<w;i++) { P3 p=f(i,j); q[i]=moved(p.x,p.y,p.z); q[i].uv=shorts(i*us,j*vs); q[i].c=c(i,j); } if (j) band(field[j&1^1],q,w,1); } }
static float travel;
#define LT (LOOP?5.f:(int)(step&~1u)/60.f)
static u32 grey(float k) { int i=k*63; return lit[i<0?0:i>63?63:i]; }

/* big screens with a tired eye on them. The solid part is drawn with the scene, the eye itself with the see-through things */
static int screens(int part,float T,Pose* p) { if (part==FLIGHT) { p[0]=placed(15,15+fsin(T*.13f)*1.2f,34,fsin(T*.07f)*.03f+.03f,9); return 1; } if (part==RACE) { p[0]=placed(cx_(60)-15,cy_(60)+19+fsin(T*.17f)*.6f,60,-.02f,11); return 1; } if (part==BATTLE) { for (int i=0;i<4;i++) p[i]=placed((i-1.5f)*4.7f,8.2f+fsin(T*.3f+i*.25f)*.15f,16,0,4.5f); return 4; } return 0; }
static APART void screens_back(int part,float T) { Pose p[4]; int n=screens(part,T,p); skin=SKIN_T(0); for (int i=0;i<n;i++) { if (part!=BATTLE) own_=90; if (part!=BATTLE) hook(90,p[i].m[3],p[i].m[7],p[i].m[11]); at(p+i); clayhead(); box(-.54f,-.54f,.02f,.54f,.54f,.12f,DARK); usexf(); RP q[4]; int bad=0; for (int k=0;k<4;k++) { q[k]=moved(k>>1?.5f:-.5f,k&1?-.5f:.5f,-.01f); if (q[k].iz<0) bad=1; q[k].uv=cell(EYE,k>>1,k&1); q[k].c=0xffffffff; } if (bad) continue; for (int k=0;k<4;k++) give(q+k,k==3); static const u8 o[12]={0,1,11,2,10,3,9,4,8,5,7,6}; float look=fsin(T*.19f+i*.02f)*.13f; for (int k=0;k<12;k++) { float a=o[k]/12.f,c=fcos(a),e=fsin(a); RP w=moved(look+c*.2f,-.04f+e*.2f,-.05f); w.uv=shorts(.625f+c*.114f,.125f-e*.114f); w.c=0xffffffff; give(&w,k==11); } npts+=16; npoly+=12; } }
static void screens_front(int part,float T) { Pose p[4]; int n=screens(part,T,p); if (part!=BATTLE) own_=90; if (n) hdr(SEETHROUGH,4,5,6,0,T4444(TX_LID),4|3<<12,4,0); for (int i=0;i<n;i++) { float b=fsin(T*.23f+i*.31f),shut=1.55f+(b>.96f?(b-.96f)*200:0); at(p+i); usexf(); RP q[4]; int bad=0; for (int k=0;k<4;k++) { q[k]=moved(k>>1?.5f:-.5f,k&1?-.5f:.5f,-.09f); if (q[k].iz<0) bad=1; } if (!bad) for (int k=0;k<4;k++) vtx(q[k].x,q[k].y,q[k].iz,k>>1,.5f+((k&1)-.5f)*shut,0xffffffff,k==3); npts+=4; npoly+=2; } }
/* FLIGHT: a cat falls upward out of its own mouth, over a land of breathing loudspeakers. Six people are the mountains */
static float high[42][42]; /* the land around, one row and column more on every side */
static APART void heights(void) { static float a[42],b[42],c[42]; for (int i=0;i<42;i++) { float x=(i-21)*5.f; a[i]=2.6f*fsin(x*.0143f+.159f); b[i]=1.2f*fsin(x*.0334f); c[i]=1.2f*fcos(x*.0334f); } for (int j=0;j<42;j++) { float w=LOOP?(j-5)*4.f-(travel-(int)(travel*.25f)*4.f):((int)(travel*.25f)+j-5)*4.f,q0=fcos(w*.0127f),q1=fcos(w*.0207f),q2=fsin(w*.0207f); for (int i=0;i<42;i++) high[j][i]=a[i]*q0+b[i]*q1+c[i]*q2; } }
static P3 land(int i,int j) { return v3((i-20)*5.f,high[j+1][i+1],j*4.f-16-(travel-(int)(travel*.25f)*4.f)); }
static u32 landc(int i,int j) { const float* h=high[j+1]+i+1; return grey(.62f+(h[-1]-h[1])*.07f+(h[42]-h[-42])*.0875f); }
static P3 headp[7]; static float heads[7];
static void flight(float T) { travel=T*4; zoom=370; LX=.42f; LY=.72f; LZ=-.55f; lights(.42f,.26f,.40f,1,.86f,.72f); haze(40,170,0xc87058); view(3+fsin(CT*.05f)*3,7+SHV*.06f,-17,-.03f-fsin(CT*.05f)*.014f,-.032f,fsin(CT*.07f)*.006f);
	living(0,0,LT,6,9); MARK(1); sky(live(0),T*.004f); heights(); ground_of(40,40,land,landc,.6f,.6f,T565(TX_TONGUE));
	MARK(2); int base=(int)(travel/6); for (int j=0;j<SPEAKER_ROWS;j++) for (int i=0;i<13;i++) { int k=j+base,k0=k; if (LOOP) k=k%LOOPN+LOOPB; float x=(i-6)*8.5f+(hash(i,k)-.5f)*7,wz=k0*6.f+hash(i+30,k)*4-10,z=wz-travel; if (fabsf_(x)<6&&z<22) continue; float s=3+hash(i+60,k)*2.6f; if (!seen(x,s*.5f,z,s)) continue; float b=fsin(T*(LOOP?.66667f:.6f)+hash(i+90,k)); float bow=z<14&&fabsf_(x)<14?(14-z)*.42f:0; /* they duck before they would stand in front of the eye */ Pose p=placed(x,hills(x,LOOP?z:wz)-.3f-bow,z,(hash(i,k+50)-.5f)*.17f,s); p.m[5]*=.85f+hash(i+7,k)*.5f+b*.05f; p.m[4]=(hash(i+3,k)-.5f)*.3f*s; amp(&p,.22f+.2f*b+SHV*.12f,z<34); }
	MARK(3); lights(.36f,.24f,.36f,.86f,.6f,.58f); static const Part* const pe[3]={person0,person1,person2}; for (int i=0;i<7;i++) if (i!=4) { float x=(i-3)*21,z=112-fabsf_(i-3)*4; Pose p=placed(x,-3+fsin(T*.09f+i*.3f)*1.2f,z,x*.001f+fsin(T*.05f+i*.2f)*.02f,1); model(pe[i%3],&p,SKIN_T(7),5,0); }
	MARK(4); lights(.42f,.26f,.40f,1,.86f,.72f); Pose w=placed(0,0,0,0,1); at(&w); clayhead(); fine=0; for (int i=0;i<7;i++) if (i!=4) { float x=(i-3)*21,h=fsin(T*1.3f+i*.4f)*1.5f; tube(v3(x,8+i,105),v3(x*.6f+h,50,70),v3(x*.1f,100,18),.13f,.13f,.13f,1,PLAIN,14,WOUND,99,WOUND,SIDE_X); } fine=1; tube(v3(20,-2,106),v3(24,16+fsin(T*.2f)*3,100),v3(31,5,94),.26f,.24f,.2f,1,PLAIN,12,WOUNDG,99,WOUNDG,SIDE_X);
	MARK(22); screens_back(FLIGHT,T); MARK(5); /* the chain of heads: each is .6 of the one it falls out of. The chain moves on without end */
	float ph=T*.16f; int first=(int)ph; float q=ph-first; float x=-2.2f,y=4.2f,z=13,s=4.6f*power(q*.73697f,1); { float a=s*2.55f-4.6f*2.55f; y-=a*.9f; x+=a*.05f; }
	for (int i=0;i<6;i++) { int id=i+first; float o=(id&1?-.034f:.030f)+fsin(T*.21f+id*.3f)*.008f; own_=1+i; hook(i,x,y,z); hook(10+i,x+s,y,z);  Pose p=placed(x,y,z,-o*.8f,s),h; turned(&h,&p,0,0,0,.085f,0,o,1); model(i<1?head_open:head_open2,&h,SKIN_T(id%7),5,0); at(&h); P3 m=world(v3(0,-.82f,-1.1f)); float ns=s*.6f; P3 n={m.x-o*ns*30,m.y+s*2.05f,m.z-ns*.15f}; if (i<2) { ground=hills(x,z+travel); cast(v3(-.7f,0,0),v3(.7f,0,0),.8f); }
		if (i<5) { at(&w); clayhead(); skin=SKIN_T((id+1)%7); clayhead(); tube(v3(m.x,m.y-ns*.1f,m.z+ns*.35f),v3((m.x+n.x)*.5f+fsin(T*.5f+id*.37f)*ns*.3f,(m.y+n.y)*.5f,m.z-ns*1.5f),v3(n.x,n.y-ns*.5f,n.z+ns*.1f),ns*.44f,ns*.38f,ns*.42f,1,PLAIN,13,FUR,99,FUR,SIDE_X); }
		x=n.x; y=n.y; z=n.z; s=ns; } }

/* RACE: a road made of tongue between teeth. Every car is driven by a smaller car. The finish line apologizes and walks backwards */
static float ridge,rowx,rowy,rowz,r1,r2,r3,r4; static P3 road(int i,int j) { static float a[15][4]; if (!i) { if (a[1][0]==0) for (int k=0;k<15;k++) { a[k][0]=fsin(k*1.45f); a[k][1]=fcos(k*1.45f); a[k][2]=fsin(k*.64f); a[k][3]=fcos(k*.64f); } float RS=LOOP?1.5f:1.4f; int r=j+(int)(travel/RS); rowz=j*RS-14-(travel-(int)(travel/RS)*RS); rowx=cx_(rowz); rowy=cy_(rowz); { float A=LOOP?.6f:.525f,B=LOOP?1.2f:1.11f; r1=fsin(r*A); r2=fcos(r*A); r3=fsin(r*B); r4=fcos(r*B); } } /* what is the same in a whole row is worked out once */
	const float* t=a[i]; float u=i/7.f-1; ridge=t[1]*r2-t[0]*r1; return v3(rowx+u*7.5f,rowy+1.2f*(1-u*u)-(i==7?.75f:0)+(t[0]*r2+t[1]*r1+t[2]*r4+t[3]*r3)*.05f-(i==0||i==14?1:0),rowz); }
static u32 roadc(int i,int j) { return grey(.72f+ridge*.12f-(i==7?.3f:0)-fabsf_(i-7)*.02f); }
static void car(int kind,int far,const Pose* p,float roll,float steer) { static const Part* const c[6]={car0,car1,car2,far0,far1,far2}; const Part* m=c[kind+(far?3:0)]; for (int k=0;k<6;k++) { Pose q; turned(&q,p,m[k].at[0],m[k].at[1],m[k].at[2],k>0&&k<5?roll:0,k==3||k==4?steer:0,0,1); model(m+k,&q,T565(TX_MAP),5,0); } }
static float carz(int i,float T) { static const float z0[6]={-4.6f,1,9,19,31,44}; return z0[i]+fsin(T*.07f+i*.23f)*2; }
static void race(float T) { travel=T*(LOOP?22.5f:22); zoom=384; LX=.42f; LY=.76f; LZ=-.5f; lights(.44f,.26f,.36f,1,.9f,.78f); haze(40,150,0xc85060); view(cx_(-12)+fsin(CT*.13f)*1.2f,5.4f+fsin(CT*.4f)*.12f+SHV*.05f,-13.5f,.0f,.017f,fsin(CT*.11f)*.008f);
	living(1,5,LT,0,5); MARK(1); sky(T565(TX_SKY(1)),T*.006f); ground_of(15,100,road,roadc,.143f,.1f,live(1));
	MARK(2); static const Part* const te[3]={tooth0,tooth1,tooth2}; int f=(int)(travel/2.5f); for (int i=0;i<TEETH;i++) { int k=i+f; float z=i*2.5f-12-(travel-f*2.5f); for (int s=-1;s<2;s+=2) { float x=cx_(z)+s*8.6f; if (!seen(x,cy_(z),z,2.6f)) continue; Pose p=placed(x,cy_(z)+.7f,z,(hash(LOOP?k%3:k&63,s+2)-.5f)*.04f+(s<0?.5f:0),1); p.m[1]=s*-.12f; model(te[k%3],&p,SKIN_T(7),5,1); } }
	MARK(3); for (int i=0;i<6;i++) { SKIP(i) float z=carz(i,T),l=(i&1?2.6f:-2.6f)+g.s[i]*.45f,s=1.45f,h=0; int n=TOWER(i); float wob=g.v[i]*.8f; Pose p=placed(cx_(z)+l,cy_(z)+1.15f-l*l*.022f,z,.005f+wob,s); ground=p.m[7]; for (int k=0;k<n;k++) { float hop=fabsf_(fsin(T*(1.3f+k*.4f)+i*.3f+k*.2f))*.07f*(k+1); { P3 a_; at(&p); a_=world(v3(0,h+hop+.6f,0)); own_=10+i*4+k; hook(i*10+k,a_.x,a_.y,a_.z); } Pose q; turned(&q,&p,0,h+hop,k*.1f,fsin(T*1.1f+k*.2f+i)*.006f*k,wob*2*k+fsin(T*.5f+k*.3f+i*.2f)*.02f*k,0,1); if (k==0) { at(&q); cast(v3(-.35f,.7f,-.7f),v3(-.35f,.7f,.7f),.5f); cast(v3(.35f,.7f,-.7f),v3(.35f,.7f,.7f),.5f); } car((i+k)%3,k>0||i>0,&q,T*3.5f,wob*3); p=q; h=1.27f; for (int e=0;e<12;e++) if ((e&3)<3) p.m[e]*=.62f; h/=.62f; } }
	MARK(22); screens_back(RACE,T); MARK(4); /* the finish line */ { float d=T*.09f; d-=(int)d; float z=48-d*16+(d>.8f?(d-.8f)*80:0),x=cx_(z),y=cy_(z)+1,walk=T*1.4f; own_=91; hook(91,x,y,z); Pose p=placed(x,y,z,fsin(T*.2f)*.012f,1),b; turned(&b,&p,0,11.5f+fabsf_(fsin(walk))*.4f,0,0,0,fsin(T*.35f)*.012f,1); at(&b); clayhead(); for (int i=0;i<16;i++) for (int j=0;j<3;j++) if (i<3||i>12||j!=1) box(i*1.06f-8.5f,j*1.1f-1.65f,-.3f,i*1.06f-7.44f,j*1.1f-.55f,.3f,(i+j)&1?BONE:DARK); box(-5.3f,-.55f,-.25f,5.3f,.55f,.3f,DARK); at(&p); clayhead(); for (int s=-1;s<2;s+=2) { float w=fsin(walk+(s>0?.5f:0))*1.3f,u=w>0?w*.6f:0; tube(v3(s*7,10.2f,0),v3(s*9.4f,5.6f+u,-2.4f),v3(s*7.2f,u,w),.62f,.55f,.6f,1,PLAIN,12,FLESH,99,FLESH,SIDE_X); ball(s*7.2f,u-.1f,w-.8f,1.1f,.6f,7,FLESH); } } }

/* CROWD: the microphone tells the jokes, the comedian is its stand, one cat sits there many times */
static float seat[900][3]; static int seats; /* where the cats sit, for the moment when all of them look back */
static P3 bricks(int i,int j) { return v3(i*4.f-18,j*3.f-1,12); }
static u32 bricksc(int i,int j) { float x=i*4.f-18,y=j*3.f-1-5,d=1-(x*x+y*y)*.0075f; return grey(d<.05f?.05f:d); }
static P3 stagetop(int i,int j) { float a=i/24.f,r=j*2.1f; return v3(fcos(a)*r,.45f,8+fsin(a)*r); }
static u32 stagec(int i,int j) { return grey(1-j*.2f); }
static P3 stageside(int i,int j) { float a=i/24.f; return v3(fcos(a)*6.4f,.45f-j*1.1f,8+fsin(a)*6.4f); }
static u32 stagesc(int i,int j) { return grey(.32f-j*.1f); }
#include "jokes.h"
static float now_t; static int curtain_side;
static P3 curtain(int i,int j) { float w=fsin(i*.21f+now_t*.12f+j*.05f); return v3(curtain_side*(8.2f+i*.28f),13-j*1.4f,10.3f+w*.55f-i*.07f+fsin(now_t*.2f+j*.1f)*.12f); }
static u32 curtainc(int i,int j) { float w=fcos(i*.21f+now_t*.12f+j*.05f); return grey(.35f+w*.28f+j*.03f); }
static void crowd(float T) { now_t=T; zoom=451; LX=-.25f; LY=.8f; LZ=-.55f; fogged=2u<<22; view(-.8f+fsin(CT*.06f)*2.4f,4.7f+fsin(CT*.09f)*.5f,-11.2f,.006f-fsin(CT*.06f)*.02f,.008f,0);
	living(0,4,LT,0,2.2f); MARK(1); hdr(OPAQUE,1,0,6,1,0,0,0,0); quad(0,0,640,480,.0002f,0,0,0,0,0xff05020a,0xff170a14); lights(.03f,.01f,.03f,1,.84f,.66f); ground_of(10,6,bricks,bricksc,.9f,.75f,live(0)); ground_of(25,4,stagetop,stagec,.3f,.3f,T565(TX_FLOOR)); ground_of(25,2,stageside,stagesc,.3f,.3f,T565(TX_FLOOR)); lights(.12f,0,.04f,.95f,.16f,.3f); for (curtain_side=-1;curtain_side<2;curtain_side+=2) ground_of(34,11,curtain,curtainc,.1f,.3f,T565(TX_TONGUE));
	MARK(2); lights(.26f,.2f,.34f,1,.95f,.82f); int jt=(int)(T*30); float talk=WIDE_OPEN[jt>299?299:jt]*(1/255.f); /* as far open as the sound is loud */ { float b=fsin(T*.5f)*.012f; Pose p=placed(fsin(T*.21f)*.3f,2.2f+.1f*fsin(T),7.6f,b,1); ground=.45f; own_=1; hook(0,p.m[3],p.m[7],p.m[11]); if (ONLY!=1) model(comedian,&p,SKIN_T(1),5,0); at(&p); cast(v3(-.35f,-1.4f,0),v3(-.3f,.6f,0),.25f); cast(v3(.35f,-1.4f,0),v3(.3f,.6f,0),.25f); cast(v3(0,.4f,0),v3(0,2.4f,0),.8f); cast(v3(0,3.6f,0),v3(0,5.4f,0),1.1f);
		Pose m; turned(&m,&p,0,4.75f,-.6f,-.03f+talk*.03f,fsin(T*.17f)*.09f,.012f+fsin(T*.4f)*.03f,1); own_=2; hook(1,m.m[3],m.m[7],m.m[11]); if (ONLY!=0) model(mic,&m,SKIN_T(1),5,0); for (int i=4;i<8;i++) m.m[i]=m.m[i]; Pose o; turned(&o,&m,0,.33f,-.12f,0,0,0,1); o.m[1]*=.55f+talk; o.m[5]*=.55f+talk; o.m[9]*=.55f+talk; if (ONLY!=0) model(micmouth,&o,SKIN_T(1),5,0); }
	MARK(3); /* the laughter */ { float a=T<3?0:T<8?(T-3)/5:1,x=15-a*7.4f,y=1.3f+fabsf_(fsin(T*1.6f))*(a<1?.3f:.08f); Pose p=placed(x,y,5.4f,-.09f-a*.03f,1),l; l=p; float o=.7f+.4f*fabsf_(fsin(T*2.3f)); p.m[5]*=o; p.m[7]+=2.4f*(1-o); own_=3; hook(2,x,1.3f,5.4f); model(laughter,&p,SKIN_T(7),5,0); for (int s=-1;s<2;s+=2) { Pose q; turned(&q,&l,s*.5f,1.7f,0,a<1?fsin(T*1.6f+(s>0?.5f:0))*.1f:0,0,0,1); model(leg,&q,SKIN_T(7),5,0); } at(&l); cast(v3(-1.2f,2.4f,0),v3(1.2f,2.4f,0),.7f); }
	MARK(4); /* the cats, seen from behind: near ones have more triangles */ lights(.13f,.07f,.17f,.62f,.42f,.40f); seats=0; static const Part* const h[3]={back0,back1,back2}; for (int r=0;r<CAT_ROWS;r++) for (int i=-16;i<=16;i++) { float x=(i+(r&1)*.5f)*1.02f,z=r*1.05f-7.4f; float dz=z-8; if (x*x+dz*dz<49||z>10||!seen(x,.2f,z,.9f)) continue; int k=(i+20)*31+r*17,n=k%24; float laugh=(T>3.2f&&T<3.9f)||T>9.2f?fabsf_(fsin(T*2.2f+n*.13f))*.16f:0; Pose p=placed(x,.05f+r*.03f-(r==0?.2f:0)+laugh+g.s[n]*.05f,z,x*-.012f+g.s[n]*.02f+.5f,.47f),q; turned(&q,&p,0,0,0,.02f+laugh*.2f,0,g.s[(n+5)%24]*.012f,1); q.m[0]=-q.m[0]; q.m[4]=-q.m[4]; q.m[8]=-q.m[8]; model(h[r<1?0:r<3?1:2],&q,SKIN_T((k*7>>3)%5==0?1+k%6:0),5,0); if (seats<900) { seat[seats][0]=x; seat[seats][1]=q.m[7]; seat[seats++][2]=z-.5f; } } }

/* BATTLE: a band plays its own funeral. The guitar is as tall as a church, its strings hold seven small cats */
static P3 deck(int i,int j) { return v3(i*2.5f-15,0,2.6f+j*2.6f); }
static u32 deckc(int i,int j) { float x=i*2.5f-15; return grey(.8f-x*x*.0035f+g.shake*.1f*(i+j&1)); }
static P3 pit(int i,int j) { return v3(i*10.f-60,-2,-14+j*4.f); }
static u32 pitc(int i,int j) { return grey(.15f); }
static P3 front(int i,int j) { return v3(i*2.5f-15,j*-2.f,2.6f); }
static u32 frontc(int i,int j) { return grey(.35f); }
static P3 kitten(int i,float T) { static const float e[7]={1.6f,3.2f,1.2f,4.6f,1.4f,3,1.9f}; float s=i-3; P3 p={s*3.05f+g.s[i]*.8f,3.75f+e[i]+fsin(T*.3f+i*.29f)*.7f+g.shake*.25f,2.2f+(i&1)*1.6f}; float loose=T-1.2f*i-1; if (loose>0) { p.y+=loose*.12f; p.z-=loose*.12f; } return p; }
static void player(int i,float x,float z,float turn,float T) { float bang=fsin(T*2+i*.1f); bang=bang>0?bang*bang:0; ground=0; own_=10+i; hook(20+i,x,1.5f,z); if (ONLY>=0&&ONLY!=i) return; Pose p=placed(x,0,z,turn,1.15f),h; at(&p); static const u8 shirt[4]={BONE,VELVET,BLACK,BRUISE},face[4]={BONE,SKIN,WHITE,BILE}; skin=SKIN_T(7); clayhead(); float up=g.shake*.08f; fine=i==1||i==2;
	tube(v3(0,1.35f-up,0),v3(0,1.8f-up,.05f),v3(0,2.4f-up,-.1f*bang),.30f,.27f,.36f,.65f,PLAIN,8,shirt[i],99,shirt[i],SIDE_X); for (int s=-1;s<2;s+=2) { tube(v3(s*.17f,1.4f-up,0),v3(s*.42f,.75f,-.16f),v3(s*.34f,.08f,0),.17f,.14f,.11f,1,PLAIN,8,BLACK,99,BLACK,SIDE_X); tube(v3(s*.34f,.1f,.1f),v3(s*.36f,.14f,-.12f),v3(s*.38f,.08f,-.36f),.1f,.14f,.08f,1,PLAIN,4,DARK,99,DARK,SIDE_X); cast(v3(s*.17f,1.4f,0),v3(s*.34f,.1f,0),.14f); }
	float st=fsin(T*(i==1?8:4))*.12f; tube(v3(.36f,2.28f-up,0),v3(.72f,1.7f,-.1f),v3(.16f,1.45f+st,-.42f),.13f,.11f,.08f,1,PLAIN,8,shirt[i],4,face[i],SIDE_Z); tube(v3(-.36f,2.28f-up,0),v3(-.85f,1.75f,-.15f),v3(-.95f,2.0f+g.s[i+8]*.12f,-.5f),.13f,.11f,.08f,1,PLAIN,8,shirt[i],4,face[i],SIDE_Z); cast(v3(0,1.4f,0),v3(0,2.8f,0),.4f);
	turned(&h,&p,0,2.45f-up,-.1f*bang,-bang*.13f,0,g.s[i+12]*.03f,1); at(&h); clayhead(); tube(v3(0,-.05f,0),v3(0,.38f,0),v3(0,.82f,0),.1f,.40f,.1f,.95f,BALL,9,face[i],99,face[i],SIDE_X); for (int s=-1;s<2;s+=2) { ball(s*.15f,.44f,-.33f,.1f,.11f,5,EYE); ball(s*.13f,.43f,-.42f,.045f,.05f,4,BLACK); tube(v3(s*.2f,.72f,.05f),v3(s*.46f,.4f+bang*.2f,.1f-bang*.3f),v3(s*.42f,-.45f+bang*.7f,.12f-bang*.9f),.16f,.17f,.05f,1,PLAIN,8,i==1?GOLD:DARK,99,DARK,SIDE_Z); } tube(v3(0,.78f,.02f),v3(0,.6f,.42f),v3(0,-.4f+bang*.8f,.35f-bang*.7f),.22f,.26f,.08f,.8f,PLAIN,7,i==1?GOLD:DARK,99,DARK,SIDE_X); ball(0,.14f,-.36f,.13f,.04f+.08f*bang,5,MOUTH);
	if (i!=2) { Pose u; turned(&u,&p,.05f,1.35f,-.42f,0,0,.18f,.55f); model(guitar,&u,skin,5,0); } fine=1; }
static void battle(float T) { zoom=416; LX=.2f; LY=.78f; LZ=-.6f; lights(.24f,.13f,.26f,1,.86f,.78f); haze(26,90,0x200a1c); view(fsin(CT*.08f)*4,5.2f+fsin(CT*.11f)*.9f,-12.5f+SHV*.12f,fsin(CT*.08f)*-.028f,-.003f,fsin(CT*.5f)*.002f*SHV);
	MARK(1); sky(T565(TX_SKY(3)),T*.002f); ground_of(13,6,pit,pitc,2,.8f,T565(TX_FLOOR)); ground_of(13,6,deck,deckc,.5f,.5f,T565(TX_FLOOR)); ground_of(13,2,front,frontc,.5f,.5f,T565(TX_FLOOR));
	MARK(2); for (int s=-1;s<2;s+=2) for (int i=0;i<4;i++) for (int j=0;j<3;j++) { Pose p=placed(s*(10.4f+j*2.7f),i*3.3f,9.8f-j*1.1f,s*.05f,3.2f); amp(&p,.1f+.35f*SHV*(i&1?1:.6f),1); } for (int i=0;i<6;i++) if (i!=2&&i!=3) { Pose p=placed((i-2.5f)*3.3f,0,14.5f,0,3.4f); amp(&p,.1f+.35f*SHV,1); }
	MARK(22); screens_back(BATTLE,T); MARK(3); /* the frame above */ { Pose w=placed(0,0,0,0,1); at(&w); clayhead(); for (int k=0;k<2;k++) for (int e=0;e<2;e++) box(-16,12.4f+e*1.3f,7+k*1.4f,16,12.55f+e*1.3f,7.15f+k*1.4f,METAL); fine=0; for (int i=0;i<24;i++) { float x=i*1.34f-16; tube(v3(x,12.5f+(i&1)*1.3f,7),v3(x+.67f,13.1f,7),v3(x+1.34f,12.5f+(i&1^1)*1.3f,7),.07f,.07f,.07f,1,PLAIN,3,METAL,99,METAL,SIDE_Z); } for (int s=-1;s<2;s+=2) for (int e=0;e<2;e++) box(s*15.6f+e*.9f-.08f,0,7,s*15.6f+e*.9f+.08f,13.8f,7.2f,METAL); fine=1; }
	MARK(19); Pose gp=placed(0,4.1f,11,0,2.35f); gp.m[1]=-.14f; gp.m[4]=.14f; model(bigguitar,&gp,SKIN_T(7),5,0); at(&gp); ground=0; cast(v3(0,-1.2f,0),v3(0,.6f,0),1); cast(v3(0,.5f,0),v3(0,4.6f,0),.25f);
	MARK(4); /* the strings, pulled out one after the other, and what they hold */ static const Part* const ki[7]={kitten0,kitten1,kitten2,kitten3,kitten4,kitten5,kitten6}; Pose w=placed(0,0,0,0,1); at(&w); skin=SKIN_T(7); clayhead(); fine=0; for (int i=0;i<7;i++) { P3 k=kitten(i,T); float s=i-3,t=fsin(T*5+i*.2f)*.12f,loose=T-1.2f*i-1; tube(v3(s*.13f,3.2f+i*.12f,10.4f),v3(s*2.2f+t,k.y+4.2f+t,6.4f),v3(k.x,k.y+1.4f,k.z),.035f,.035f,.035f,1,PLAIN,18,i==0?WOUNDG:WOUND,99,i==0?WOUNDG:WOUND,SIDE_X); if (loose<0) tube(v3(s*.13f,1.7f,10.35f),v3(s*.13f-.2f,7,10.35f),v3(s*.13f-.6f,12.6f,10.35f),.03f,.03f,.03f,1,PLAIN,6,i==0?WOUNDG:WOUND,99,i==0?WOUNDG:WOUND,SIDE_X); } fine=1;
	MARK(5); for (int i=0;i<7;i++) { P3 k=kitten(i,T); own_=1+i; hook(i,k.x,k.y,k.z); SKIP(i) Pose p=placed(k.x,k.y,k.z,(i-3)*.014f+g.s[i+7]*.05f,.55f),q; turned(&q,&p,0,1,0,fsin(T*.7f+i*.3f)*.05f,0,g.s[i]*.09f,1); turned(&q,&q,0,-1,0,0,0,0,1); model(ki[i],&q,SKIN_T(i),5,0); at(&q); ground=0; cast(v3(0,-.4f,0),v3(0,2,0),.8f); }
	MARK(20); /* the coffin and the band */ { Pose p=placed(0,0,5.4f,0,1); at(&p); skin=SKIN_T(7); clayhead(); box(-2.2f,0,-.8f,2.2f,.9f,.8f,WOOD); box(-2.0f,.9f,-.65f,2.0f,.95f,.65f,VELVET); Pose l; turned(&l,&p,0,1.0f+g.shake*.3f,.8f,.17f+g.shake*.02f,0,0,1); at(&l); box(-2.2f,0,-.1f,2.2f,.12f,1.6f,WOOD); at(&p); ground=0; cast(v3(-2,.6f,0),v3(2,.6f,0),.7f); }
	MARK(6); player(0,-7.4f,7.6f,.04f,T); player(1,-4.4f,5.4f,.02f,T); player(2,4.4f,5.4f,-.02f,T); player(3,7.4f,7.6f,-.04f,T);
	MARK(21); for (int i=0;i<7;i++) { Pose p=placed((i-3)*4.f,0,3.2f,0,1); at(&p); clayhead(); for (int k=0;k<3;k++) box(k*.3f-.4f,0,(k&1)*.2f,k*.3f-.2f,.5f+(k*5+i&3)*.13f,(k&1)*.2f+.2f,BONE); }
	MARK(7); /* the pit */ lights(.16f,.08f,.18f,.8f,.5f,.42f); static const Part* const h[2]={back1,back2}; for (int r=0;r<PIT_ROWS;r++) for (int i=-10;i<=10;i++) { int k=(i+10)*13+r*29,n=k%24; float x=(i+(r&1)*.5f)*1.7f+g.s[n]*.3f,z=-.2f-r*1.55f,j=fabsf_(fsin(T*2+n*.11f)); if (!seen(x,-1,z,1.6f)||z<-8.5f) continue; Pose p=placed(x,-1.5f+j*.55f*(.5f+hash(i+20,r))-r*.12f,z,.5f+g.s[(n+3)%24]*.06f,.72f),q; turned(&q,&p,0,0,0,.04f,0,g.s[n]*.03f,1); q.m[0]=-q.m[0]; q.m[4]=-q.m[4]; q.m[8]=-q.m[8]; model(h[r<2],&q,SKIN_T(k%5?0:1+k%6),5,0); } }

/* ---- see-through things ---- */
/* a see-through sheet of w by h points: mist, drool, smoke, ice. Every triangle of it has to be sorted by depth. Its waves are sums and products of one row and one column */
static struct { float x[48],a[48],fade[48],p[3][48]; } sc; static struct { float x[72],z[72],b[72],fade[72],q[3][72]; } sr;
static void sheet(int w,int h,u32 tint,float us,float vs,float u0,float v0) { Pose o=placed(0,0,0,0,1); at(&o); usexf(); hdr(SEETHROUGH,4,5,6,0,T4444(TX_SMOKE),4,4,0);
	for (int j=0;j<h;j++) { RP* q=field[j&1]; float q0=sr.q[0][j],q1=sr.q[1][j],q2=sr.q[2][j],sx=sr.x[j],sb=sr.b[j],sz=sr.z[j],f=sr.fade[j]*255; for (int i=0;i<w;i++) { int a=(int)(sc.fade[i]*f); q[i]=moved(sc.x[i]+sx,sc.a[i]+sb+sc.p[0][i]*q0+sc.p[1][i]*q1+sc.p[2][i]*q2,sz); q[i].uv=shorts(u0+i*us,v0+j*vs); q[i].c=(u32)(a<0?0:a>255?255:a)<<24|tint; } if (j) band(field[j&1^1],q,w,1); } }
static float rim(int i,int w) { float d=i<w-1-i?i:w-1-i; return d>5?1:d*.2f; }
static void flat(void) { memset(sc.p,0,sizeof sc.p); memset(sr.q,0,sizeof sr.q); memset(sr.x,0,sizeof sr.x); }
static APART void mist(float T,int k) { for (int i=0;i<37;i++) { float x=(i-18)*4.5f; sc.x[i]=x; sc.a[i]=2.2f+k*2.4f+fsin(i*.12f+T*.23f+k*.3f)*.8f; sc.fade[i]=rim(i,37)*.5f; sc.p[0][i]=2.6f*fsin(x*.0143f+.159f); sc.p[1][i]=1.2f*fsin(x*.0334f); sc.p[2][i]=1.2f*fcos(x*.0334f); } /* follows the hills */
	for (int j=0;j<26;j++) { float z=j*4.2f-6,w=z+travel; sr.x[j]=0; sr.z[j]=z; sr.b[j]=fsin(j*.13f-T*.17f)*.8f; sr.fade[j]=j<4?j*.25f:1; sr.q[0][j]=fcos(w*.0127f); sr.q[1][j]=fcos(w*.0207f); sr.q[2][j]=fsin(w*.0207f); } sheet(37,26,0xe88090,.146f,.1365f,T*.02f*(k?1:-1),travel*.0325f); }
static APART void drool(float T) { flat(); for (int i=0;i<17;i++) { float u=i/8.f-1; sc.x[i]=u*7.2f; sc.a[i]=1.47f-1.35f*u*u+fsin(i*.21f+T*.6f)*.06f; sc.fade[i]=rim(i,17)*.4f; } for (int j=0;j<64;j++) { float z=j*1.4f-11; sr.x[j]=cx_(z); sr.z[j]=z; sr.b[j]=cy_(z)+fsin(j*.17f-T*1.1f)*.08f; sr.fade[j]=1+.7f*fsin((j*1.4f+travel)*.05f); } sheet(17,64,0xffd8e0,.22f,.13f,0,travel*.0929f); }
static APART void smoke(float T,int k) { flat(); for (int i=0;i<27;i++) { sc.x[i]=(i-13)*.9f; sc.a[i]=3.0f+k*2.1f+fsin(i*.07f+T*.09f+k*.4f)*.5f; sc.fade[i]=rim(i,27)*.36f; } for (int j=0;j<13;j++) { sr.z[j]=j-5+k*.4f; sr.b[j]=fsin(j*.11f-T*.07f)*.5f; sr.fade[j]=rim(j,13); } sheet(27,13,0xa890b8,.1f,.12f,T*.012f*(k-1.5f),k*.3f+T*.004f); }
static APART void ice(float T,int k) { flat(); for (int i=0;i<31;i++) { sc.x[i]=(i-15)*1.05f; sc.a[i]=.35f+k*.45f+fsin(i*.13f+T*.21f+k*.3f)*.2f+g.shake*.1f*(i&1); sc.fade[i]=rim(i,31)*.6f; } for (int j=0;j<13;j++) { sr.z[j]=2.7f+j*.8f; sr.b[j]=fsin(j*.17f-T*.19f)*.2f; sr.fade[j]=j<2?j*.5f:1; } sheet(31,13,0xd890b0,.11f,.12f,T*.03f*(k?1:-1),k*.4f); }
static void add_(u32 tcw,int us,int vs) { hdr(SEETHROUGH,4,1,6,0,tcw,us,vs,0); }
static void glass(int part,float T) { u32 glow=T4444(TX_GLOW); MARK(11); screens_front(part,T); MARK(12);
	if (part==FLIGHT) { hdr(SEETHROUGH,4,5,6,0,glow,4,4,0); for (int i=0;i<CLOUDS;i++) { float z=100-hash(i,5)*4-i,x=(hash(i,1)-.5f)*180,y=6+hash(i,2)*30; x+=fsin(T*.03f+i*.1f)*6; card3(x,y,z,9+hash(i,3)*9,2.5f+hash(i,4)*2,0,0,1,1,0x38e8a088,0x30c06070); } MARK(13); { float tr=travel; if (LOOP) travel=8; mist(LOOP?5:T,1); mist(LOOP?5:T,0); travel=tr; } }
	if (part==RACE) { MARK(13); { float tr=travel; if (LOOP) travel=8; drool(LOOP?5:T); travel=tr; } MARK(14); hdr(SEETHROUGH,4,5,6,0,glow,4,4,0); for (int i=0;i<6;i++) for (int k=0;k<5;k++) { float a=T*1.7f+k*.2f+i*.1f; a-=(int)a; float cz=carz(i,T)-1.6f-a*3.4f; card3(cx_(cz)+(i&1?2.6f:-2.6f)+g.s[i]*.45f,1.5f+a*.9f+cy_(cz),cz,.3f+a*.9f,.3f+a*.7f,0,0,1,1,((u32)((1-a)*90)<<24)|0xe0b0b8,((u32)((1-a)*90)<<24)|0xa07080); } }
	if (part==CROWD) { MARK(15); if (T>7.9f) { hdr(SEETHROUGH,4,5,6,0,T4444(TX_LITTLE),4,4,0); float o=(T-7.9f)*4; if (o>1) o=1; for (int i=0;i<seats;i++) for (int k=-1;k<2;k+=2) card3(seat[i][0]+k*.17f,seat[i][1]+.05f,seat[i][2],.13f,.13f*o,0,0,1,1,0xffffffff,0xffffffff); } MARK(13); smoke(T,1); smoke(T,0); MARK(14); add_(glow,4,4); ray(v3(2,17,-1),v3(fsin(T*.21f)*.4f,1,7.6f),1,4.6f,0x50ffe8b0,0x30ffe8b0); ray(v3(-9,13,-3),v3(7,2,5),.6f,2.6f,0x38ff80a0,0x24ff80a0); ray(v3(0,14,9),v3(fsin(T*.1f)*6,0,-4),1,5,0x408070ff,0x148070ff); MARK(16); for (int i=0;i<FLYING_DUST;i++) { float t=T*.05f+hash(i,7); t-=(int)t; hook2(100+i,(hash(i,8)-.5f)*7+fsin(T*.1f+i*.1f),t*9,3+hash(i,9)*5,1); card3((hash(i,8)-.5f)*7+fsin(T*.1f+i*.1f),t*9,3+hash(i,9)*5,.05f,.05f,0,0,1,1,0x90ffe8c0,0x90ffe8c0); } if ((T>3.3f&&T<5)||T>9.2f) { hdr(SEETHROUGH,4,5,6,0,T4444(TX_LITTLE),4,4,0); for (int i=0;i<14;i++) { float t=T*.5f+i/14.f; t-=(int)t; float e=.12f+t*.16f; hook2(200+i,7.6f-t*9+fsin(i*.37f)*3,4.6f+t*5+fsin(i*.7f+T*.2f),5-t*4,1-t); card3(7.6f-t*9+fsin(i*.37f)*3,4.6f+t*5+fsin(i*.7f+T*.2f),5-t*4,e,e,0,0,1,1,((u32)((1-t)*255)<<24)|0xffffff,((u32)((1-t)*255)<<24)|0xffffff); } } }
	if (part==BATTLE) { MARK(13); ice(T,1); ice(T,0); MARK(12); add_(T4444(TX_FIRE+fireside*0x8000),3,4); static const float fx[4]={-9.6f,-3.4f,3.4f,9.6f}; for (int i=0;i<4;i++) for (int k=0;k<7;k++) { float s=1+g.shake*.25f+k*.05f; card3(fx[i]+(hash(i,k)-.5f)*2.2f,3.0f*s,13.4f-k*.12f,1.2f,3.2f*s,k&1,.02f,k&1^1,.98f,0xa0ffffff,0xffffffff); } MARK(17); for (int i=0;i<21;i++) { int c=i/3,k=i%3; card3((c-3)*4.f+k*.3f-.3f,.75f+(k*5+c&3)*.13f,3.2f+(k&1)*.2f,.14f,.3f,0,.3f,1,.98f,0xffffffff,0xffffffff); }
		add_(glow,4,4); MARK(14); static const u32 bc[6]={0xff3050,0xc8d048,0x9050ff,0xff3050,0x40a0ff,0xffc060}; for (int i=0;i<LIGHTS;i++) { float x=i*2.6f-14.3f,s=fsin(T*(.17f+i*.013f)+i*.3f); u32 c=bc[i%6]; ray(v3(x,13.4f,7),v3(-x*.4f+s*8,-1,6-(i&1)*7),.25f,2.6f,0x70000000|c,0x28000000|c); card3(x,13.4f,6.8f,.7f,.7f,0,0,1,1,0xd0ffffff,0xd0ffffff); } MARK(18); card3(0,5,10.8f,7,7,0,0,1,1,0x58ff3070,0x58ff3070); }
	MARK(16); static const u32 dust[4]={0xffd0a0,0xff90a8,0xffe0c0,0xffa040}; add_(glow,4,4); for (int i=0;i<96;i++) { Bit* p=&g.bits[i]; if (p->life<=0) { hk2[i][2]=0; continue; } hook2(i,p->x,p->y,p->z,p->life); float s=part==BATTLE?.22f:part==FLIGHT?.35f:.1f; u32 c=((u32)(p->life*230)<<24)|dust[part]; card3(p->x,p->y,p->z,s,s,0,0,1,1,c,c); } }
#define STEPS 600 /* steps of the game a scene, one for every picture */
#define SLOT 630 /* time of a scene at full speed, in display pictures */
#define INTRO 240
#define WANTED 60 /* pictures a second */
#ifndef PART
#define PART -1 /* 0 to 3 repeats one scene without an end, for measuring */
#endif
typedef struct { u32 magic,version,runs,score,best,check,sum; } Kept; static Kept kept; static u32 lastscore; static u32 mixin(u32 h,const void* p,u32 n) { const u8* b=p; while (n--) h=(h^*b++)*16777619u; return h; }
typedef struct { u32 ticks,pics,secs,sticks,low,check; } Result; static Result res[4]; static u32 total; /* length of the run in display pictures */
static void finish(void) { float l=0; u32 h=2166136261u; int ok=1; for (int i=0;i<4;i++) { h=mixin(h,&res[i].check,4); if (res[i].secs) l+=power((float)(int)res[i].pics/(int)res[i].secs/WANTED,0); else ok=0; } kept.magic=0x42454E43; kept.version=VERSION; kept.check=h; kept.runs++; kept.score=ok?(u32)(power(l*.25f,1)*1000+.5f):0; if (kept.score>kept.best) kept.best=kept.score; kept.sum=mixin(2166136261u,&kept,sizeof kept-4); }
static int late; /* the console fell behind: the music waits for the next scene in silence instead of running ahead */

#define GREY 0xffb8a8b0
#define BONE_ 0xfff0e4c8
#define GOLD_ 0xffffd040
#define ROSE 0xffe0708c
static void middle(float y,float s,u32 c,const char* t) { int n=0; while (t[n]) n++; text(320-n*3.5f*s+2,y+2,s,0xa0000000,t); text(320-n*3.5f*s,y,s,c,t); }
static void fontlist(void) { hdr(SEETHROUGH,4,5,6,0,T4444(TX_FONT),4,4,0); }
static APART void show(int part) { float T=(int)step/60.f; fogged=2u<<22; ambient=24; nshadow=0; sq=(vu32*)0xE0000000; step_=step; if (!(step&1)) liveside^=1; if (part==FLIGHT) flight(T); else if (part==RACE) race(T); else if (part==CROWD) crowd(T); else battle(T); eol(); MARK(8); if (nshadow) { shadows(); eol(); } MARK(9); glass(part,T); MARK(10);
	hdr(SEETHROUGH,4,5,6,0,0,0,0,0); quad(500,26,116,10,80,0,0,0,0,0xc0140810,0xc0140810); quad(502,28,(int)step*112/600.f,6,81,0,0,0,0,GOLD_,GOLD_);
#ifdef COUNT
	fontlist(); { char t[8]; num(t,npts,6); text(240,2,1.5f,0xffffffff,t); num(t,npoly,6); text(340,2,1.5f,0xffffffff,t); }
#endif
	eol(); }
/* the name in big letters, gold on top and orange below. The M has ears */
static APART void logo(float x,float y,float s) { static const char t[]="PurMark"; for (int pass=0;pass<2;pass++) { for (int i=0;i<7;i++) for (int fat=0;fat<2;fat++) { int g=t[i]-32; if (fat&&(g<16||t[i]=='P'||t[i]=='u'||t[i]=='r')) continue; float u=(g&7)/16.f+(g>>6)*.5f,v=(g>>3&7)/8.f,X=x+i*7*s+fat*s*.8f+(pass?0:4),Y=y+(pass?0:4); quad(X,Y,7*s,12*s,90+pass,u,v,u+7/128.f,v+12/128.f,pass?0xffffd850:0xc0000000,pass?0xffff6a18:0xc0000000); } }
	hdr(SEETHROUGH,4,5,6,0,0,0,0,0); for (int k=0;k<2;k++) for (int in=0;in<2;in++) { float a=x+(21+(k?3.6f:-.2f))*s+in*s*.55f,w=(in?1.7f:2.8f)*s,Y=y+2.5f*s,h=(in?1.7f:2.9f)*s; u32 c=in?0xffe0708c:0xffffc848; vtx(a,Y,92+in,0,0,c,0); vtx(a+w*(k?.75f:.25f),Y-h,92+in,0,0,c,0); vtx(a+w,Y,92+in,0,0,c,1); } fontlist(); }
/* the title: a cat is being measured */
static APART void intro(u32 t) { float T=(int)t/60.f; fogged=2u<<22; ambient=22; zoom=697; LX=.34f; LY=.45f; LZ=-.82f; view(0,.28f,-7.7f,0,0,0); lights(.30f,.14f,.30f,1,.86f,.68f); hdr(OPAQUE,1,0,6,1,0,0,0,0); quad(0,0,640,480,.0002f,0,0,0,0,0xff0a0410,0xff4a1830);
	Pose p=placed(0,-.35f,0,fsin(T*.07f)*.02f,1.25f),q; turned(&q,&p,0,0,0,fsin(T*.11f)*.008f,0,fsin(T*.09f)*.006f,1); model(head_title,&q,SKIN_T(0),5,0); at(&q); usexf(); solid(SKIN_T(7),5,5,0); { RP a[2][33]; for (int i=0;i<33;i++) { float w=.5f+i/64.f,x=fcos(w)*1.2f,z=fsin(w)*1.12f,y=.58f+fcos(w)*.05f; a[0][i]=moved(x,y+.09f,z); a[1][i]=moved(x,y-.09f,z); for (int k=0;k<2;k++) { a[k][i].uv=cell(GOLD,.5f,k); a[k][i].c=grey(.5f-fsin(w)*.5f); } } band(a[0],a[1],33,1); for (int i=0;i<64;i++) { float w=.503f+i/128.f,x=fcos(w)*1.21f,z=fsin(w)*1.13f,y=.67f+fcos(w)*.05f,h=i&7?i&3?.05f:.08f:.13f,d=.0016f; RP r[4]={moved(x,y,z),moved(x,y-h,z),moved(fcos(w+d)*1.21f,y,fsin(w+d)*1.13f),moved(fcos(w+d)*1.21f,y-h,fsin(w+d)*1.13f)}; for (int k=0;k<4;k++) { r[k].uv=cell(MOUTH,.5f,.5f); r[k].c=0xffffffff; give(r+k,k==3); } } }
	eol(); fontlist(); logo(320-24.5f*5.4f,14,5.4f); middle(78,1.6f,BONE_,"EMULATION BENCHMARKS"); middle(404,2.2f,BONE_,CONSOLE); middle(434,1.6f,ROSE,"YOU ARE BEING MEASURED");
	char s[16]; text(24,452,1.2f,GREY,VERSION_TEXT); if (kept.runs) { text(500,440,1.2f,GREY,"LAST"); num(s,kept.score,5); text(560,440,1.2f,GREY,s); text(500,456,1.2f,GREY,"BEST"); num(s,kept.best,5); text(560,456,1.2f,GREY,s); } eol(); }
static void tenth(char* s,u32 v) { num(s,v/10,4); s[4]='.'; s[5]='0'+v%10; s[6]=0; }
/* the numbers, seen from inside the mouth */
static P3 bowl(int i,int j) { float a=(i-12)*.0305f+.25f,b=(j-6)*.034f,r=10.f+hash(i,j)*.3f; return v3(fcos(a)*fcos(b)*r,fsin(b)*r,fsin(a)*fcos(b)*r-1); }
static u32 bowlc(int i,int j) { return grey(.45f+.02f*j-.012f*fabsf_(i-12)); }
static APART void results(u32 t) { float T=(int)t/60.f,shut=T<3?T/3:1; char s[40]; fogged=2u<<22; ambient=30; zoom=416; LX=0; LY=.3f; LZ=-.9f; lights(.24f,.08f,.14f,1,.82f,.72f); view(0,.6f,-8,0,.01f,0); hdr(OPAQUE,1,0,6,1,0,0,0,0); quad(0,0,640,480,.0002f,0,0,0,0,0xffffe0a0,0xffffe0a0);
	ground_of(25,13,bowl,bowlc,.25f,.25f,T565(TX_TONGUE)); static const Part* const w[4]={wide0,wide1,wide2,wide3}; for (int k=-1;k<2;k+=2) for (int i=0;i<14;i++) { float a=(i-6.5f)/14*.398f; Pose p=placed(fsin(a)*8.2f,k*(2.35f+1.6f*(1-shut)+.22f*fcos(a*2))+.2f,fcos(a)*8-.5f,a,1); p.m[5]=k; model(w[i&3],&p,SKIN_T(7),5,0); } { Pose p=placed(0,-7.6f+fsin(T*.2f)*.15f,1,0,1); at(&p); clayhead(); tube(v3(0,0,-8),v3(0,.6f,0),v3(0,-.5f,7),4.8f,5.6f,3,.6f,BALL,9,TONGUE,99,TONGUE,SIDE_X); }
	eol(); hdr(SEETHROUGH,4,5,6,0,0,0,0,0); if (NOTEXT) { quad(50,60,540,384,70,0,0,0,0,ROSE,ROSE); quad(50,63,540,378,71,0,0,0,0,0xff1a0a12,0xff1a0a12); } else quad(110,66,420,346,70,0,0,0,0,ROSE,ROSE); if (!NOTEXT) quad(110,69,420,340,71,0,0,0,0,0xff1a0a12,0xff1a0a12); fontlist(); middle(80,1.9f,GOLD_,"YOU HAVE BEEN MEASURED"); text(136,116,1.2f,GREY,"SCENE"); 
#ifdef BOARD
	text(280,116,1.2f,GREY,"GAME FPS   LOWEST"); for (int i=0;i<4;i++) { Result* q=&res[i]; float y=136+i*22; text(136,y,1.5f,BONE_,name[i]); tenth(s,q->ticks?STEPS*600/q->ticks:0); text(270,y,1.5f,GOLD_,s); num(s,q->low,4); text(376,y,1.5f,BONE_,s); }
	middle(236,2,GOLD_,"THAT IS ALL OF YOU."); text(136,284,1.3f,GREY,"FULL SPEED"); tenth(s,(total+3)/6); text(300,284,1.3f,BONE_,s); text(360,284,1.3f,GREY,"SECONDS"); text(136,310,1.3f,GREY,"YOUR SPEED"); num(s,(total*100+30)/60,5); text(300,310,1.3f,GOLD_,s); text(360,310,1.3f,GOLD_,"/ SECONDS");
#else
	text(240,116,1.2f,GREY,"REAL FPS LOWEST SPEED GAME FPS");
	for (int i=0;i<4;i++) { Result* q=&res[i]; float y=136+i*22; text(136,y,1.5f,BONE_,name[i]); if (q->secs) { tenth(s,q->pics*10/q->secs); text(238,y,1.5f,GOLD_,s); num(s,q->low,4); text(312,y,1.5f,BONE_,s); num(s,q->sticks*10000/(q->secs*5994),4); s[4]='%'; s[5]=0; text(366,y,1.5f,BONE_,s); } else { text(260,y,1.5f,BONE_,"--"); } tenth(s,q->ticks?STEPS*600/q->ticks:0); text(440,y,1.5f,BONE_,s); }
	int n=kept.score; if (n) { num(s,n,4); memcpy(s+4," OF 1000",9); middle(236,2.6f,GOLD_,n>999?s:s+1); if (n>=1000) memcpy(s,"NOBODY IS LEFT TO FORGIVE YOU.",31); else { memcpy(s,"THE OTHER ",10); int d=1000-n,k=d>99?3:d>9?2:1; num(s+10,d,k); memcpy(s+10+k," FORGIVE YOU.",14); } middle(278,1.6f,ROSE,s); } else { middle(240,2,GOLD_,"THAT IS ALL OF YOU."); middle(278,1.2f,GREY,"NO CLOCK: NO MEMORY CARD"); }
	text(136,312,1.3f,GREY,"LAST TIME"); num(s,lastscore,5); text(260,312,1.3f,BONE_,lastscore?s:"   --"); text(136,334,1.3f,GREY,"BEST SCORE"); num(s,kept.best,5); text(260,334,1.3f,BONE_,kept.best?s:"   --"); 
#endif
	text(136,362,1.3f,GREY,"SAME RUN CHECK"); for (int i=0;i<8;i++) { int d=kept.check>>(28-i*4)&15; s[i]=d<10?'0'+d:'A'+d-10; } s[8]=0; text(290,362,1.3f,BONE_,s); text(136,386,FOOT,GREY,"PurMark Emulation Benchmarks: " CONSOLE ", " VERSION_TEXT); eol(); }

