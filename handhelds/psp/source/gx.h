/* gx.h : the PSP behind the Dreamcast version's scenes. Same names, same numbers: the places of corners go to the graphics unit as they are, and it turns, lights, cuts and mists them by itself */
#define A16 __attribute__((aligned(16)))
#define A64 __attribute__((aligned(64)))
#define APART __attribute__((noinline))
#ifndef LOUD
#define LOUD 4096 /* 4096 is all */
#endif
#define CORNERS 30000
#define COOL ((x&3)!=2)
#define PAGE 0x88000 /* a picture: 512 by 272 points of 4 bytes, the fourth says what may lie in shadow */
extern const u8 data[];

/* ---- numbers ---- */
static float fsin(float x) { /* period 1 */
	x-=(int)x; if (x<0) x+=1; float s=1; if (x>=.5f) { x-=.5f; s=-1; } if (x>.25f) x=.5f-x; x*=6.2831853f; float y=x*x;
	return s*x*(1-y*(1/6.f-y*(1/120.f-y/5040.f))); }
static float fcos(float x) { return fsin(x+.25f); }
static float fabsf_(float x) { float r; __asm__("abs.s %0,%1":"=f"(r):"f"(x)); return r; }
static float fsqrt_(float x) { float r; __asm__("sqrt.s %0,%1":"=f"(r):"f"(x)); return r; }
static u32 rs=1; static u32 rnd(void) { rs=rs*1103515245u+12345u; return rs>>8; }
static float rn(void) { return (rnd()&0xffff)*(1/65536.f); }
static float hash(int x,int y) { u32 h=x*374761393u+y*668265263u; h=(h^(h>>13))*1274126177u; return ((h^(h>>16))&0xffff)*(1/65536.f); }
static float power(float x,int up) { float l=0,y; if (up) { int n=(int)x; if (x<n) n--; float f=x-n,s=1,b=1.41421356f; for (int i=0;i<20;i++) { f*=2; if (f>=1) { s*=b; f-=1; } b=fsqrt_(b); } while (n>0) { s*=2; n--; } while (n<0) { s*=.5f; n++; } return s; } while (x>=2) { x*=.5f; l+=1; } while (x<1) { x*=2; l-=1; } y=.5f; for (int i=0;i<20;i++) { x*=x; if (x>=2) { x*=.5f; l+=y; } y*=.5f; } return l; }

/* ---- lists for the graphics unit ---- */
static u32 list[2][60000] A64; static u32* gl; static u8 pool[2][2000000] A64; static u8* pp; static u32 calls,npoly; static int page_;
static u32 fbits(float f) { union { float f; u32 u; } v; v.f=f; return v.u>>8; }
#define C(op,v) (*gl++=(u32)(op)<<24|((u32)(v)&0xffffff))
#define F(op,f) (*gl++=(u32)(op)<<24|fbits(f))
static void* take(u32 n) { void* r=pp; pp+=(n+15)&~15; return r; }
enum { TRI=3, STRIP=4, SPR=6 };
#define T16 2u
#define TF 3u
#define COL 0x1Cu
#define N8 0x20u
#define P16 0x100u
#define PF 0x180u
#define IX 0x1000u
#define THR 0x800000u
static void draw(int prim,u32 type,int n,const void* idx,const void* v) { C(0x12,type); if (idx) { C(0x10,((u32)idx>>8)&0xff0000); C(0x02,(u32)idx); } C(0x10,((u32)v>>8)&0xff0000); C(0x01,(u32)v); C(0x04,prim<<16|n); calls++; }
static void mat43(int num,int dat,const float* m) { C(num,0); for (int i=0;i<12;i++) F(dat,m[i]); }
/* corners: on the screen or beside the camera, in a pose, in a model */
typedef struct { float u,v; u32 c; float x,y,z; } VF; typedef struct { u32 uv,c; float x,y,z; } RP;
/* the vector unit: load and store four numbers */
#define LVQ(vt,rs,off) (0xD8000000u|(rs)<<21|((vt)&31)<<16|(off)|((vt)>>5))
#define SVQ(vt,rs,off) (0xF8000000u|(rs)<<21|((vt)&31)<<16|(off)|((vt)>>5))
#define SVS(vt,rs,off) (0xE8000000u|(rs)<<21|((vt)&31)<<16|(off)|((vt)>>5))
#define CLAY (T16|COL|PF)
/* the numbers of corners in a net w wide, row after row in one strip, and those of loose squares */
static u16 netroom[102000] A64, sq4[4096*6] A64; static u16* net[100];
static void nets(void) { static const u8 w[][2]={{3,3},{5,5},{9,40},{10,6},{57,ROAD_ROWS},{17,40},{25,4},{29,ROAD_ROWS},{33,127},{40,13},{53,25},{61,25},{73,51},{79,79},{13,13}}; u16* o=netroom; for (int k=0;k<15;k++) { int n=w[k][0]; net[n]=o; for (int r=0;r+1<w[k][1];r++) for (int x=0;x<n;x++) { int i=r*n+x; if (!x&&r) *o++=i; *o++=i; *o++=i+n; if (x==n-1) *o++=i+n; } } static const u8 q[6]={0,1,2,2,1,3}; for (int i=0;i<4096*6;i++) sq4[i]=i/6*4+q[i%6]; }
static void mesh(int w,int h,const RP* v) { int n=(h-1)*(2*w+2)-2; draw(STRIP,CLAY|IX,n,net[w],v); npoly+=(h-1)*(w-1)*2; }
/* room for n squares; those that follow each other become one draw */
static u32* qend; static u8* qv; static int qn; static u32 qtype;
static void* squares(u32 type,int size,int n) { npoly+=n*2; if (gl==qend&&type==qtype&&pp==qv&&qn+n<=4096) { void* r=take(n*4*size); qn+=n; gl[-1]=0x04000000u|TRI<<16|qn*6; qv=pp; return r; } void* r=take(n*4*size); draw(TRI,type|IX,n*6,sq4,r); qend=gl; qv=pp; qn=n; qtype=type; return r; }

/* ---- pictures: made on the PC with the Dreamcast version's own painters ---- */
enum { TX_SKY0=1, TX_SKIN0=8, TX_AMP=16, TX_TONGUE, TX_FLOOR, TX_MAP, TX_GLOW, TX_SMOKE, TX_LID, TX_LITTLE, TX_FONT, TX_LIVE, TX_FIRE=32 };
#define TX_SKY(i) (TX_SKY0+(i))
#define TX_SKIN(i) (TX_SKIN0+(i))
#define T565(a) (a)
#define T4444(a) (a)
#include "data.h"
static u8 fontpic[128*128] A64, burning[2][128*256] A64; static u16 livepic[2][256*256] A64; static u32 pfont[256] A64, pwhite[256] A64, pfire[256] A64; static int fireside,liveside;
static u32 bound; static u32 fogged=2u<<22;
static void pic(const void* p,int fmt,int lw,int lh,int stride,int swz,int n,int bits,const void* pal,int clamp) { const u8* q=p; for (int l=0;l<n;l++) { C(0xA0+l,(u32)q); C(0xA8+l,((u32)q>>8)&0xff0000|stride>>l); C(0xB8+l,(lh-l)<<8|(lw-l)); q+=(1<<(lw+lh-2*l))*bits/8; } C(0xC3,fmt); C(0xC2,(n-1)<<16|swz); C(0xC6,n>1?0x107:0x101); C(0xC8,n>4?0xe80000:0xf80000); /* sharper than usual: the Dreamcast version has no smaller copies at all */ C(0xC7,clamp?0x101:0); if (pal) { C(0xB0,(u32)pal); C(0xB1,((u32)pal>>8)&0xff0000); C(0xC5,0xff03); C(0xC4,32); } C(0xCB,0); }
static void bind(u32 id) { if (id==bound) return; if (!id) { C(0x1E,0); bound=0; return; } if (!bound) C(0x1E,1); bound=id; int k=id-TX_SKIN0;
	if (id>=TX_FIRE) { pic(burning[fireside],5,7,8,128,0,1,8,pfire,1); return; } if (k>=0&&k<8) { static const u32 at[8]={T_SKIN0,T_SKIN1,T_SKIN2,T_SKIN3,T_SKIN4,T_SKIN5,T_SKIN6,T_SKIN7},pa[8]={P_SKIN0,P_SKIN1,P_SKIN2,P_SKIN3,P_SKIN4,P_SKIN5,P_SKIN6,P_SKIN7}; pic(data+at[k],5,8,8,256,1,4,8,data+pa[k],0); return; }
	switch (id) { case TX_SKY0+1: pic(data+T_SKY1,5,8,8,256,1,1,8,data+P_SKY1,0); break; case TX_SKY0+3: pic(data+T_SKY3,5,8,8,256,1,1,8,data+P_SKY3,0); break; case TX_AMP: pic(data+T_AMP,5,8,8,256,1,5,8,data+P_AMP,0); break; case TX_TONGUE: pic(data+T_TONGUE,5,8,8,256,1,5,8,data+P_TONGUE,0); break; case TX_FLOOR: pic(data+T_FLOOR,5,8,8,256,1,5,8,data+P_FLOOR,0); break; case TX_MAP: pic(data+T_MAP,5,8,8,256,1,1,8,data+P_MAP,0); break;
		case TX_GLOW: pic(data+T_GLOW,5,7,7,128,1,1,8,pwhite,1); break; case TX_SMOKE: pic(data+T_SMOKE,5,7,7,128,1,1,8,pwhite,0); break; case TX_LID: pic(data+T_LID,5,7,7,128,1,1,8,data+P_LID,1); break; case TX_LITTLE: pic(data+T_LITTLE,5,7,7,128,1,1,8,data+P_LITTLE,1); break; case TX_FONT: pic(fontpic,5,7,7,128,0,1,8,pfont,1); break; case TX_LIVE: pic(livepic[liveside],0,8,8,256,0,1,16,0,0); break; } }
static void pictures(void) { nets(); for (int y=0;y<128;y++) for (int x=0;x<128;x++) { int g=(y>>4)*8+(x>63?64:0),gy=y&15; fontpic[y*128+x]=g<96&&gy<12?(font[g+(x>>3&7)][gy]>>(x&7)&1)*255:0; }
	for (int i=0;i<256;i++) { pwhite[i]=pfont[i]=(u32)i<<24|0xffffff; int A=i>>3,R=i*3>>4,G=i>70?(i-70)*3>>5:0,B=i>170?(i-170)>>3:0; if (A>15) A=15; if (R>15) R=15; if (G>15) G=15; if (B>15) B=15; pfire[i]=(u32)A*17<<24|B*17<<16|G*17<<8|R*17; } }
/* fire, new in every step: heat rises, cools and spreads. 128 wide, 256 high */
static u8 heat[258][128]; static u32 firers=5;
static APART void fire(int show_) { u32 r=firers; for (int x=0;x<64;x++) { r=r*69069+1; int e=x<32?x:63-x,v=e<6?0:(r>>24)>90?255:(r>>24); heat[256][x*2]=heat[256][x*2+1]=heat[257][x*2]=heat[257][x*2+1]=v; } firers=r;
	for (int y=0;y<256;y++) { const u8* a=heat[y+1],*b=heat[y+2>257?257:y+2]; u8* o=heat[y]; int l=a[0],m=a[1]; for (int x=1;x<127;x++) { int n=a[x+1],v=((l+m+n+b[x])*255>>10)-COOL; o[x]=v<0?0:v; l=m; m=n; } } fireside^=1; memcpy(burning[fireside],heat,256*128); }
/* nothing stands still: a picture of 256x256 is bent and laid over itself, all of it in every step */
static u32 step_;
static APART void living(int slot,int from,float T,float drift,float bend) { static int by[256]; const u16* s=(const u16*)(data+(from==0?RAW_SKY0:from==4?RAW_WALL:RAW_TONGUE)); for (int i=0;i<256;i++) by[i]=(int)((fsin(i/128.f+T*.09f)+fsin(i/256.f*5+T*.05f)*.5f)*bend*256)&0xff00;
	int d1=(int)(T*drift),d2=-(int)(T*drift*.6f); liveside^=1; u16* q=livepic[liveside]; for (int y=0;y<256;y++) { int sx=(int)((fsin(y/64.f+T*.11f)+fsin(y/128.f*3-T*.07f)*.6f)*bend),u=sx+d1&255,w=d2-sx&255,sy=y*256; const int* p=by,*e=by+256;
		while (p<e) { int m=*p++; q[0]=((s[(sy+m&0xff00)|u]&0xF7DE)>>1)+((s[(sy-m&0xff00)|w]&0xF7DE)>>1); q++; u=u+1&255; w=w+1&255; } } }
static u32 live(int slot) { return TX_LIVE; }

/* ---- the view ---- */
#define SMALL (272/480.f) /* the Dreamcast's picture is 480 high; to the sides more can be seen */
#define NEAR_ 1.5f
#define FAR_ 200.f
static float M[12],zoom=560,edge[4]; static u32 viewlist[13],flatlist[13]; static int space;
static void words(u32* o,int num,int dat,const float* m) { *o++=(u32)num<<24; for (int i=0;i<12;i++) *o++=(u32)dat<<24|fbits(m[i]); }
static void use(const u32* w) { for (int i=0;i<13;i++) *gl++=*w++; }
static APART void view(float cx,float cy,float cz,float yaw,float pitch,float roll) { float s=fsin(yaw),c=fcos(yaw),sp=fsin(pitch),cp=fcos(pitch),R=fsin(roll),K=fcos(roll);
	float a[3]={c,0,-s},b[3]={s*sp,cp,c*sp}; for (int i=0;i<3;i++) { M[i]=a[i]*K+b[i]*R; M[4+i]=b[i]*K-a[i]*R; } M[8]=s*cp; M[9]=-sp; M[10]=c*cp;
	for (int i=0;i<12;i+=4) M[i+3]=-(M[i]*cx+M[i+1]*cy+M[i+2]*cz);
	float h=240/SMALL,a1=1/fsqrt_(zoom*zoom+h*h),b1=1/fsqrt_(zoom*zoom+240*240); edge[0]=zoom*a1; edge[1]=h*a1; edge[2]=zoom*b1; edge[3]=240*b1;
	float v[12]; for (int i=0;i<4;i++) { v[i*3]=M[i]; v[i*3+1]=M[4+i]; v[i*3+2]=-M[8+i]; } words(viewlist,0x3C,0x3D,v); use(viewlist); static const float one[12]={1,0,0,0,1,0,0,0,1,0,0,0}; words(flatlist,0x3C,0x3D,one); space=0;
	float p[16]={zoom/h,0,0,0, 0,zoom/240,0,0, 0,0,-(FAR_+NEAR_)/(FAR_-NEAR_),-1, 0,0,-2*FAR_*NEAR_/(FAR_-NEAR_),0}; C(0x3E,0); for (int i=0;i<16;i++) F(0x3F,p[i]); }
static u32 shorts(float u,float v) { return (u32)((int)(u*1024)&0xffff)|(u32)(int)(v*1024)<<16; }

/* ---- light: a color for each of 64 steps from shade to sun, every scene has its own ---- */
static float LX=.48f,LY=.72f,LZ=-.5f; static u32 lit[64]; static float ambient=24; static int lightset;
static void lights(float r0,float g0,float b0,float r1,float g1,float b1) { for (int i=0;i<64;i++) { float l=i/63.f; int r=(r0+(r1-r0)*l)*255,g=(g0+(g1-g0)*l)*255,b=(b0+(b1-b0)*l)*255; lit[i]=0xff000000|b<<16|g<<8|r; } lightset=0; }
/* the same light for the models, calculated by the graphics unit: the side away from it gets a little, the side towards it all */
#define SHADE 14
#define SUN 60
static u32 less(u32 a,u32 b) { int r=(a&255)-(b&255),g=(a>>8&255)-(b>>8&255),c=(a>>16&255)-(b>>16&255); return (c<0?0:c)<<16|(g<0?0:g)<<8|(r<0?0:r); }
static void sunlight(void) { if (lightset) return; lightset=1; int lo=SHADE+(int)ambient-24; F(0x63,LX); F(0x64,LY); F(0x65,-LZ*0+LZ); C(0x8F,0); C(0x90,less(lit[SUN],lit[lo])); C(0x5C,lit[lo]); }

/* ---- poses: three rows of turned x, y, z and the place ---- */
typedef struct { float m[12]; } Pose;
typedef struct { float x,y,z; } P3;
static Pose placed(float x,float y,float z,float turn,float size) { float s=fsin(turn)*size,c=fcos(turn)*size; Pose p={{c,0,s,x, 0,size,0,y, -s,0,c,z}}; return p; }
/* a part that turns around its own point: around z, then x, then y */
static APART void turned(Pose* o,const Pose* p,float x,float y,float z,float rx,float ry,float rz,float size) { float s=fsin(rx),c=fcos(rx),S=fsin(ry),K=fcos(ry),t=fsin(rz),k=fcos(rz); float a[9]={K,S*s,S*c, 0,c,-s, -S,K*s,K*c},q[9]; for (int i=0;i<9;i+=3) { q[i]=(a[i]*k+a[i+1]*t)*size; q[i+1]=(a[i+1]*k-a[i]*t)*size; q[i+2]=a[i+2]*size; }
	Pose r; for (int i=0;i<12;i+=4) { const float* m=p->m+i; for (int e=0;e<3;e++) r.m[i+e]=m[0]*q[e]+m[1]*q[3+e]+m[2]*q[6+e]; r.m[i+3]=m[0]*x+m[1]*y+m[2]*z+m[3]; } *o=r; }
static float LL[3]; static const Pose* now_at; static Pose here; static float scaled=1;
static void world_(const float* q,float s) { C(0x3A,0); for (int k=0;k<4;k++) { float e=k<3?s:1; F(0x3B,q[k]*e); F(0x3B,q[4+k]*e); F(0x3B,q[8+k]*e); } scaled=s; }
static APART void at(const Pose* p) { here=*p; now_at=&here; const float* q=p->m; if (space) { use(viewlist); space=0; } world_(q,1); float l=36/fsqrt_(q[0]*q[0]+q[4]*q[4]+q[8]*q[8]); for (int k=0;k<3;k++) LL[k]=(q[k]*LX+q[4+k]*LY+q[8+k]*LZ)*l; }
static P3 world(P3 a) { const float* m=now_at->m; P3 r={m[0]*a.x+m[1]*a.y+m[2]*a.z+m[3],m[4]*a.x+m[5]*a.y+m[6]*a.z+m[7],m[8]*a.x+m[9]*a.y+m[10]*a.z+m[11]}; return r; }
/* can a ball at this place be seen */
static int seen(float x,float y,float z,float r) { float d=M[8]*x+M[9]*y+M[10]*z+M[11],s=fabsf_(M[0]*x+M[1]*y+M[2]*z+M[3]),h=fabsf_(M[4]*x+M[5]*y+M[6]*z+M[7]); return d>-r+.3f&&s*edge[0]-d*edge[1]<r&&h*edge[2]-d*edge[3]<r; }

/* haze from near to far in one color */
static void haze(float from,float to,u32 c) { F(0xCD,to); F(0xCE,1/(to-from)); C(0xCF,(c&255)<<16|c&0xff00|c>>16&255); fogged=0; }
/* how the next things are drawn: 1: solid and lit by its corners, 2: solid and lit by the graphics unit, 3: laid over, 4: added as light, 5: on the flat screen */
static int how,inshade,misty;
static void mode(int m,int shade_) { if (how!=m) { int o=how; how=m; int s=m<3; if (!o||(o<3)!=s||m==5||o==5) { C(0x23,m!=5); C(0xE7,m>2); C(0x21,m>2); C(0x24,s); C(0xDE,5); inshade=-1; misty=-1; } if (m>2) C(0xDF,m==4?0xA2:0x32); C(0x17,m==2); }
	if (how<3&&inshade!=shade_) { inshade=shade_; C(0xDC,shade_?0xff8001:0xff0001); } int f=how<3&&!fogged; if (f!=misty) { misty=f; C(0x1F,f); } }
static void solid(u32 tcw,int us,int vs,int shadowed) { mode(1,shadowed); bind(tcw); }
enum { OPAQUE=0, SEETHROUGH=2 };
static void hdr(int l,int src,int dst,int depth,int write,u32 tcw,int us,int vs,int cull) { if (l==OPAQUE) mode(5,0); else mode(dst==1?4:3,0); bind(tcw); }

/* ---- clay: bent tubes and balls, a bit lumpy as if made by hand ---- */
enum { EYE,PINK,TOOTH,DARK,MOUTH,LIP,TONGUE,GOLD,STRING,FLESH,WINE,NECK,METAL,BLACK,GUM,BONE,WOOD,VELVET,NIGHT,BILE,BRUISE,WHITE,RED,SKIN,WOUND,WOUNDG,COLORS,FUR=64 };
#define MARK(k)
static u32 skin; /* which of the pictures */
static u32 cell(int c,float u,float v) { if (c==FUR) return shorts(.008f+.484f*u,.008f+.484f*v); return shorts(((c&7)+.06f+.88f*u)*.125f,.5f+((c>>3)+.06f+.88f*v)*.125f); }
#define THICK (zoom<400?1.8f:1.4f) /* strings would be thinner than a point of this small screen */
#define RING 17 /* twice as many points around as on the Dreamcast, and twice as many rings */
static float ring_c[8][RING],ring_s[8][RING]; static u32 celluv[65][3][9];
static void clay_start(void) { for (int k=0;k<8;k++) for (int i=0;i<RING;i++) { float r=1+((hash(i>>1&7,k+40)+hash(i+1>>1&7,k+40))*.5f-.5f)*.13f; ring_c[k][i]=fcos(i/16.f)*r; ring_s[k][i]=fsin(i/16.f)*r; } for (int c=0;c<65;c++) if (c<COLORS||c==FUR) for (int k=0;k<3;k++) for (int i=0;i<9;i++) celluv[c][k][i]=cell(c,i*.125f,.1f+k*.4f); }
static P3 lo; static float ls=1; /* place and size inside the pose */
static int fine=1; /* every point of a ring, or every second */
enum { PLAIN,BALL }; enum { SIDE_X,SIDE_Z,SIDE_Y };
/* a tube from a over b to c. The color changes at ring "change" */
static APART void tube(P3 a,P3 b,P3 c,float ra,float rb,float rc,float flat,int kind,int rings,int c0,int change,int c1,int side) { int step=fine?1:2,half=fine; if (scaled!=1) world_(now_at->m,1); float inv; float sx=side==SIDE_X,sy=side==SIDE_Y,sz=side==SIDE_Z; int lump=rings+c0; if (fine) rings=rings*2-1,change*=2; else if (rings>4) rings=(rings+1)/2,change=(change+1)/2; inv=1.f/(rings-1);
	a.x=a.x*ls+lo.x; a.y=a.y*ls+lo.y; a.z=a.z*ls+lo.z; b.x=b.x*ls+lo.x; b.y=b.y*ls+lo.y; b.z=b.z*ls+lo.z; c.x=c.x*ls+lo.x; c.y=c.y*ls+lo.y; c.z=c.z*ls+lo.z; ra*=ls; rb*=ls; rc*=ls; if (c0>=WOUND&&c0<COLORS) { ra*=THICK; rb*=THICK; rc*=THICK; } int w=fine?17:9,rows=rings,was=c0; RP* o=(RP*)pp,*v=o;
	for (int k=0;k<rings;k++) { float t=k*inv,O=1-t,A=O*O,B=2*O*t,D=t*t; float ex=2*(O*(b.x-a.x)+t*(c.x-b.x)),ey=2*(O*(b.y-a.y)+t*(c.y-b.y)),ez=2*(O*(b.z-a.z)+t*(c.z-b.z));
		float e=1/(ex*ex+ey*ey+ez*ez+1e-9f),d=(sx*ex+sy*ey+sz*ez)*e,wx=sx-ex*d,wy=sy-ey*d,wz=sz-ez*d,l=1/fsqrt_(wx*wx+wy*wy+wz*wz+1e-9f); wx*=l; wy*=l; wz*=l; l=fsqrt_(e); float ux=(ey*wz-ez*wy)*l,uy=(ez*wx-ex*wz)*l,uz=(ex*wy-ey*wx)*l;
		float r=kind==BALL?rb*fsqrt_(1.002f-(t*2-1)*(t*2-1)):t<.5f?ra+(rb-ra)*t*2:rb+(rc-rb)*(t*2-1),r2=r*flat,px=a.x*A+b.x*B+c.x*D,py=a.y*A+b.y*B+c.y*D,pz=a.z*A+b.z*B+c.z*D; int f=((k>>half)*3+lump)&7,band=half?(k&3)==3?1:k&3:(k&1)*2; const float* cc=ring_c[f],*ss=ring_s[f]; int col=k<=change?c0:c1;
		if (col!=was) { was=col; const u32* uv=celluv[col][half?((k-1)&3)==3?1:(k-1)&3:(k&1^1)*2]; for (int i=0;i<w;i++,o++) { *o=o[-w]; int g=i*step-8; o->uv=uv[g<0?-g:g]; } rows++; }
		float Lw=wx*LL[0]+wy*LL[1]+wz*LL[2],Lu=ux*LL[0]+uy*LL[1]+uz*LL[2]; wx*=r; wy*=r; wz*=r; ux*=r2; uy*=r2; uz*=r2; const u32* uv=celluv[col][band];
		for (int i=0;i<RING;i+=step,o++) { float x=cc[i],y=ss[i]; int s=(int)(x*Lw+y*Lu+ambient),g=i-8; o->uv=uv[g<0?-g:g]; o->c=lit[s<0?0:s>63?63:s]; o->x=wx*x+ux*y+px; o->y=wy*x+uy*y+py; o->z=wz*x+uz*y+pz; } }
	take((u8*)o-(u8*)v); mesh(w,rows,v); }
static P3 v3(float x,float y,float z) { P3 p={x,y,z}; return p; }
static void ball(float x,float y,float z,float rx,float ry,int rings,int c) { tube(v3(x,y-ry,z),v3(x,y,z),v3(x,y+ry,z),0,rx,0,1,BALL,rings,c,99,c,SIDE_X); }
static void clayhead(void) { solid(skin,5,5,0); }
static u32 litby(float l) { int i=(int)l; return lit[i<0?0:i>63?63:i]; }
/* a box with flat sides in one color */
static void box(float x0,float y0,float z0,float x1,float y1,float z1,int col) { static const u8 s[5][4]={{0,2,1,3},{5,7,4,6},{4,6,0,2},{1,3,5,7},{2,6,3,7}}; RP* o=squares(CLAY,sizeof(RP),5); for (int k=0;k<5;k++) { u32 c=litby(ambient+(k==0?-LL[2]:k==1?LL[2]:k==2?-LL[0]:k==3?LL[0]:LL[1])); for (int i=0;i<4;i++,o++) { int e=s[k][i]; o->uv=celluv[col][(i&1)*2][i>>1<<3]; o->c=c; o->x=e&1?x1:x0; o->y=e&2?y1:y0; o->z=e&4?z1:z0; } } }

/* ---- what throws a shadow: from a to b, r wide. Drawn when everything solid is there ---- */
typedef struct { P3 a,b; float r,ground; } Shadow; static Shadow shadows_[160]; static int nshadow; static float ground;
static void cast(P3 a,P3 b,float r) { if (nshadow<160) shadows_[nshadow++]=(Shadow){world(a),world(b),r,ground-.05f}; }
static VF* flatquad(int n);
/* each shadow is a closed solid from the limb down to the ground, along the light: 12 triangles. The fourth byte of every point counts how many of them it lies in: its front sides count up, its back sides down */
static APART void shadows(void) { static const u8 t[36]={0,1,2,1,3,2, 4,6,5,5,6,7, 0,4,1,1,4,5, 2,3,6,3,7,6, 0,2,4,2,6,4, 1,5,3,3,5,7}; static u16 ix[160*36] A64; if (!ix[1]) for (int i=0;i<160*36;i++) ix[i]=i/36*8+t[i%36]; Pose w=placed(0,0,0,0,1); at(&w); float* p=take(nshadow*8*12),*o=p;
	for (int n=0;n<nshadow;n++) { const Shadow* s=shadows_+n; const P3 e[2]={s->a,s->b}; float dx=e[1].x-e[0].x+(e[1].y-e[0].y)*(-LX/LY),dz=e[1].z-e[0].z+(e[1].y-e[0].y)*(-LZ/LY),l=s->r/fsqrt_(dx*dx+dz*dz+1e-4f),wx=-dz*l,wz=dx*l,gx=dx*l,gz=dz*l;
		for (int i=0;i<2;i++) for (int j=0;j<2;j++) { float S=j?1:-1,E=i?1:-1,X=e[i].x+wx*S+gx*E,Z=e[i].z+wz*S+gz*E,h=e[i].y-s->ground; float* q=o+(i*2+j)*3; q[0]=X; q[1]=e[i].y; q[2]=Z; q+=12; q[0]=X-h*(LX/LY); q[1]=s->ground; q[2]=Z-h*(LZ/LY); } o+=24; }
	mode(1,0); bind(0); if (misty) { misty=-1; C(0x1F,0); } C(0xE7,1); C(0xE8,0xffffff); C(0xDC,0xff0001); C(0x1D,1); for (int k=1;k>=0;k--) { C(0x9B,k); C(0xDD,(k?4:5)<<16); draw(TRI,PF|IX,nshadow*36,ix,p); npoly+=nshadow*12; } C(0x1D,0); C(0xE8,0); C(0xDD,2<<16);
	/* what lies in one keeps 120/256 of its light */
	how=0; mode(5,0); C(0x24,1); C(0xDC,0xff8004); C(0xDD,0); C(0xDF,0xAA); C(0xE0,0); C(0xE1,0x787878); VF* v=take(2*sizeof(VF)); v[0]=(VF){0,0,-1,0,0,0}; v[1]=(VF){0,0,-1,480,272,0}; draw(SPR,TF|COL|PF|THR,2,0,v); C(0xE1,0xffffff); C(0xDD,2<<16); C(0x24,0); how=0; }

/* ---- models ---- */
typedef struct { u32 v,i; int n,size; float at[3]; } Part;
static APART void model(const Part* p,const Pose* o,u32 tcw,int size,int shadowed) { const float* q=o->m; float far=M[8]*q[3]+M[9]*q[7]+M[10]*q[11]+M[11]; if (far<-3) return; at(o); if (p->size) world_(q,1<<p->size); mode(2,shadowed); sunlight(); bind(tcw); draw(STRIP,T16|N8|P16|IX,p->n,data+p->i,data+p->v); npoly+=p->n-2; }

/* the same for what moves together in crowds: cats and cars. Here the processor's vector unit turns every corner and lights it, as the Dreamcast version does */
typedef struct { float x,y,z,one,nx,ny,nz; u32 uv; } CV; static CV soft_[CORNERS] A16; static int nsoft;
static struct { u32 v; CV* c; int n; } made[64]; static int nmade;
static void soften(const Part* p) { for (int i=0;i<nmade;i++) if (made[i].v==p->v) return; int n=(p->i-p->v)/14; const u8* s=data+p->v; const u16* ix=(const u16*)(data+p->i); int top=0; for (int i=0;i<p->n;i++) if (ix[i]>top) top=ix[i]; n=top+1; if (nsoft+n>CORNERS||nmade>63) return; CV* o=soft_+nsoft; nsoft+=n; made[nmade].v=p->v; made[nmade].n=n; made[nmade++].c=o; for (int i=0;i<n;i++,s+=14,o++) { const s16* t=(const s16*)s; const s8* a=(const s8*)s+4; const s16* q=(const s16*)(s+8); float e=(1<<p->size)/32768.f; o->x=q[0]*e; o->y=q[1]*e; o->z=q[2]*e; o->one=1; o->nx=a[0]/127.f; o->ny=a[1]/127.f; o->nz=a[2]/127.f; o->uv=*(const u32*)t; } }
static APART void crowdmodel(const Part* p,const Pose* o,u32 tcw,int size,int shadowed) { const float* m=o->m; if (M[8]*m[3]+M[9]*m[7]+M[10]*m[11]+M[11]<-3) return; int k=0; while (k<nmade&&made[k].v!=p->v) k++; if (k==nmade) { model(p,o,tcw,size,shadowed); return; }
	at(o); static const Pose I={{1,0,0,0,0,1,0,0,0,0,1,0}}; static float t[5][4] A16; for (int i=0;i<4;i++) { t[i][0]=m[i]; t[i][1]=m[4+i]; t[i][2]=m[8+i]; t[i][3]=i==3; } for (int i=0;i<3;i++) t[4][i]=LL[i]; t[4][3]=ambient; at(&I); solid(tcw,5,5,shadowed); int n=made[k].n; const CV* c=made[k].c; RP* v=take(n*sizeof(RP)); const u32* L=lit;
	{ register const float* q __asm__("$4")=t[0]; __asm__ volatile(".word %0,%1,%2,%3,%4\n"::"i"(LVQ(0,4,0)),"i"(LVQ(1,4,16)),"i"(LVQ(2,4,32)),"i"(LVQ(3,4,48)),"i"(LVQ(7,4,64)),"r"(q):"memory"); }
	register const CV* a __asm__("$5")=c; register RP* d __asm__("$6")=v; for (int i=0;i<n;i++) { register int l __asm__("$7"); __asm__ volatile(".word %3,%4,%5,%6,%7,%8,%9,%10,%11,%12\n":"=r"(l):"r"(a),"r"(d),"i"(LVQ(4,5,0)),"i"(LVQ(6,5,16)),"i"(0xF1808080u|4u<<16|0x20u<<8|5u),"i"(0x64808000u|7u<<16|6u<<8|8u),"i"(0x60000000u|103u<<16|8u<<8|8u),"i"(0xD2200000u|8u<<8|8u),"i"(SVS(5,6,8)),"i"(SVS(37,6,12)),"i"(SVS(69,6,16)),"i"(0x48600000u|7u<<16|8u):"memory"); d->uv=a->uv; d->c=L[l<0?0:l>63?63:l]; a++; d++; }
	draw(STRIP,CLAY|IX,p->n,data+p->i,v); npoly+=p->n-2; }

/* ---- pictures that always look at the camera ---- */
static u32 swapped(u32 c) { return c&0xff00ff00u|(c&255)<<16|c>>16&255; }
static int spot(float x,float y,float z,float* X,float* Y,float* Z) { float d=M[8]*x+M[9]*y+M[10]*z+M[11]; if (d<.6f) return 0; *Z=-d; *X=M[0]*x+M[1]*y+M[2]*z+M[3]; *Y=M[4]*x+M[5]*y+M[6]*z+M[7]; return 1; }
static void facing(void) { if (space==1) return; space=1; use(flatlist); u32 w[13]; words(w,0x3A,0x3B,(const float[12]){1,0,0,0,1,0,0,0,1,0,0,0}); use(w); }
static void card3(float x,float y,float z,float w,float h,float u0,float v0,float u1,float v1,u32 a,u32 b) { float X,Y,Z; if (!spot(x,y,z,&X,&Y,&Z)) return; if ((fabsf_(X)-w)*edge[0]>-Z*edge[1]||(fabsf_(Y)-h)*edge[2]>-Z*edge[3]) return; facing(); a=swapped(a); b=swapped(b); RP* o=squares(CLAY,sizeof(RP),1); o[0]=(RP){shorts(u0,v0),a,X-w,Y+h,Z}; o[1]=(RP){shorts(u0,v1),b,X-w,Y-h,Z}; o[2]=(RP){shorts(u1,v0),a,X+w,Y+h,Z}; o[3]=(RP){shorts(u1,v1),b,X+w,Y-h,Z}; }
/* a ray of light from one place to another */
static void ray(P3 a,P3 b,float ra,float rb,u32 c0,u32 c1) { float X,Y,Z,U,V,W; if (!spot(a.x,a.y,a.z,&X,&Y,&Z)||!spot(b.x,b.y,b.z,&U,&V,&W)) return; facing(); float dx=U/W-X/Z,dy=V/W-Y/Z,l=1/fsqrt_(dx*dx+dy*dy+1e-6f); dx*=l; dy*=l; c0=swapped(c0); c1=swapped(c1); RP* o=squares(CLAY,sizeof(RP),1); o[0]=(RP){shorts(0,.5f),c0,X-dy*ra,Y+dx*ra,Z}; o[1]=(RP){shorts(1,.5f),c0,X+dy*ra,Y-dx*ra,Z}; o[2]=(RP){shorts(0,.5f),c1,U-dy*rb,V+dx*rb,W}; o[3]=(RP){shorts(1,.5f),c1,U+dy*rb,V-dx*rb,W}; }

/* ---- the flat screen, in its own points ---- */
static VF* flatquad(int n) { return squares(TF|COL|PF|THR,sizeof(VF),n); }
static void plate(float x,float y,float w,float h,float u0,float v0,float u1,float v1,u32 a,u32 b) { VF* o=flatquad(1); o[0]=(VF){u0,v0,a,x,y,0}; o[1]=(VF){u0,v1,b,x,y+h,0}; o[2]=(VF){u1,v0,a,x+w,y,0}; o[3]=(VF){u1,v1,b,x+w,y+h,0}; }
/* only whole screens are asked for in the Dreamcast's own numbers */
static void quad(float x,float y,float w,float h,float z,float u0,float v0,float u1,float v1,u32 a,u32 b) { plate(0,0,480,272,0,0,0,0,swapped(a),swapped(b)); }
static void text(float x,float y,float s,u32 c,const char* t) { for (;*t;t++,x+=7*s) { int g=*t-32; if (g<=0||g>95) continue; int u=(g&7)*8+(g>>6)*64,v=(g>>3&7)*16; plate(x,y,7*s,12*s,u,v,u+7,v+12,c,c); } }
static char* num(char* p,int v,int w) { p+=w; char* e=p; *p=0; do { *--p='0'+v%10; v/=10; w--; } while (v&&w>0); while (w-->0) *--p=' '; return e; }
static u32 grey(float k) { int i=k*63; return lit[i<0?0:i>63?63:i]; }

/* ---- the scenes' own things ---- */
/* a loudspeaker that breathes: a box whose front is a picture of cones and bends in and out */
static APART void amp(const Pose* p,float breath,int close) { at(p); int n=close>1?17:close?9:5; float s=1.f/(n-1); u32 c=litby(ambient-LL[2]); solid(TX_AMP,5,5,1); RP* o=take(n*n*sizeof(RP)),*v=o; for (int j=0;j<n;j++) for (int i=0;i<n;i++,o++) { float u=i*s,w=j*s,b=(u*(1-u)+w*(1-w)*.8f)*breath; o->uv=(u32)(i*1024/(n-1))|(u32)(j*1024/(n-1))<<16; o->c=c; o->x=u-.5f+(u-.5f)*b*.3f; o->y=1-w+(.5f-w)*b*.2f; o->z=-.32f-b; } mesh(n,n,v);
	static const float side[3][4][3]={{{-.5f,0,.32f},{-.5f,1,.32f},{-.5f,0,-.32f},{-.5f,1,-.32f}},{{.5f,0,-.32f},{.5f,1,-.32f},{.5f,0,.32f},{.5f,1,.32f}},{{-.5f,1,-.32f},{-.5f,1,.32f},{.5f,1,-.32f},{.5f,1,.32f}}}; o=squares(CLAY,sizeof(RP),3); for (int k=0;k<3;k++) { c=litby(ambient+(k==0?-LL[0]:k==1?LL[0]:LL[1])); for (int i=0;i<4;i++,o++) { o->uv=(u32)(205+(i>>1)*20)|(u32)(31+(i&1)*20)<<16; o->c=c; o->x=side[k][i][0]; o->y=side[k][i][1]; o->z=side[k][i][2]; } } }
static void sky(u32 tcw,float turn) { hdr(OPAQUE,1,0,6,1,tcw,5,5,0); float w=1/(640*SMALL); turn-=(int)turn; float u=turn+1.5f-240*w; for (int i=0;i<4;i++) plate(i*120,0,120,272,(u+i*120*w)*256,.08f*256,(u+(i+1)*120*w)*256,.92f*256,-1,-1); }
/* a field of w by h points that a small function places */
static inline __attribute__((always_inline)) void ground_of(int w,int h,P3 (*f)(int,int),u32 (*c)(int,int),float us,float vs,u32 tcw) { static const Pose o={{1,0,0,0,0,1,0,0,0,0,1,0}}; at(&o); solid(tcw,5,5,1); RP* q=take(w*h*sizeof(RP)),*v=q; int U=(int)(us*1024),V=(int)(vs*1024); for (int j=0;j<h;j++) for (int i=0;i<w;i++,q++) { P3 p=f(i,j); q->uv=(u32)(i*U&0xffff)|(u32)(j*V)<<16; q->c=c(i,j); q->x=p.x; q->y=p.y; q->z=p.z; } mesh(w,h,v); }
static int screens(int part,float T,Pose* p);
static APART void screens_back(int part,float T) { Pose p[4]; int n=screens(part,T,p); skin=TX_SKIN(0); for (int i=0;i<n;i++) { at(p+i); clayhead(); box(-.54f,-.54f,.02f,.54f,.54f,.12f,DARK); RP* q=squares(CLAY,sizeof(RP),1); for (int k=0;k<4;k++) q[k]=(RP){cell(EYE,k>>1,k&1),-1,k>>1?.5f:-.5f,k&1?-.5f:.5f,-.01f};
	float look=fsin(T*.19f+i*.02f)*.13f; q=take(26*sizeof(RP)); for (int k=0;k<13;k++) { float a=k/12.f,c=fcos(a),e=fsin(a); q[k*2]=(RP){shorts(.625f,.125f),-1,look,-.04f,-.05f}; q[k*2+1]=(RP){shorts(.625f+c*.114f,.125f-e*.114f),-1,look+c*.2f,-.04f+e*.2f,-.05f}; } draw(STRIP,CLAY,26,0,q); npoly+=12; } }
static void screens_front(int part,float T) { Pose p[4]; int n=screens(part,T,p); if (n) hdr(SEETHROUGH,4,5,6,0,TX_LID,4,4,0); for (int i=0;i<n;i++) { float b=fsin(T*.23f+i*.31f),shut=1.55f+(b>.96f?(b-.96f)*200:0); at(p+i); VF* q=squares(TF|COL|PF,sizeof(VF),1); for (int k=0;k<4;k++) q[k]=(VF){(k>>1)*(1/32.f),(.5f+((k&1)-.5f)*shut)*(1/32.f),-1,k>>1?.5f:-.5f,k&1?-.5f:.5f,-.09f}; } }
static void add_(u32 tcw,int us,int vs) { hdr(SEETHROUGH,4,1,6,0,tcw,us,vs,0); }
/* a see-through sheet of w by h points: mist, drool, smoke, ice. Its waves are sums and products of one row and one column */
static struct { float x[48],a[48],fade[48],p[3][48]; } sc; static struct { float x[72],z[72],b[72],fade[72],q[3][72]; } sr;
static APART void sheet(int w,int h,u32 tint,float us,float vs,float u0,float v0) { static const Pose I={{1,0,0,0,0,1,0,0,0,0,1,0}}; at(&I); hdr(SEETHROUGH,4,5,6,0,TX_SMOKE,4,4,0); tint=swapped(tint); u0-=(int)u0-1; v0-=(int)v0-1; int U=(int)(us*512),V=(int)(vs*512),A=(int)(u0*1024),B=(int)(v0*1024);
	/* twice as fine as on the Dreamcast: a point more between every two. The vector unit puts them together */
	static float col[80][8] A16,row[3][4] A16; static float fade[80]; int W=w*2-1,H=h*2-1; for (int i=0;i<W;i++) { int a=i>>1,b=i+1>>1; float* c=col[i]; for (int k=0;k<3;k++) c[k]=(sc.p[k][a]+sc.p[k][b])*.5f; c[3]=(sc.a[a]+sc.a[b])*.5f; c[4]=(sc.x[a]+sc.x[b])*.5f; c[5]=c[6]=c[7]=0; fade[i]=(sc.fade[a]+sc.fade[b])*127.5f; } RP* o=take(W*H*sizeof(RP)),*v=o;
	for (int j=0;j<H;j++) { int a=j>>1,b=j+1>>1; for (int k=0;k<3;k++) row[0][k]=(sr.q[k][a]+sr.q[k][b])*.5f; row[0][3]=1; row[1][0]=(sr.x[a]+sr.x[b])*.5f; row[1][1]=(sr.b[a]+sr.b[b])*.5f; row[1][2]=(sr.z[a]+sr.z[b])*.5f; row[1][3]=0; float f=(sr.fade[a]+sr.fade[b])*.5f; u32 vv=(u32)(B+j*V)<<16;
		register const float* q __asm__("$4")=row[0]; register const float* c __asm__("$5")=col[0]; register RP* d __asm__("$6")=o; __asm__ volatile(".word %0,%1\n"::"i"(LVQ(2,4,0)),"i"(LVQ(3,4,16)),"r"(q):"memory");
		for (int i=0;i<W;i++) { __asm__ volatile(".word %2,%3,%4,%5,%6,%7,%8\n"::"r"(c),"r"(d),"i"(LVQ(0,5,0)),"i"(LVQ(1,5,16)),"i"(0x64808080u|2u<<16|0u<<8|33u),"i"(0x60008080u|3u<<16|1u<<8|1u),"i"(SVS(1,6,8)),"i"(SVS(33,6,12)),"i"(SVS(65,6,16)):"memory"); int e=(int)(fade[i]*f); d->uv=(u32)(A+i*U&0xffff)|vv; d->c=(u32)(e<0?0:e>255?255:e)<<24|tint; d++; c+=8; } o+=W; } mesh(W,H,v); }
