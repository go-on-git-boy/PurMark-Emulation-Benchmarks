/* engine.h : lists for the picture chip, pictures, meshes, the eye */
#include <kernel.h>
#include <sifrpc.h>
#include <loadfile.h>
#include <sbv_patches.h>
#include <graph.h>
#include <math.h>
#include <string.h>
#include <stdlib.h>
#include "data.h"
#include "font.h"
typedef signed char i8; typedef short i16; typedef int i32; typedef unsigned char U8; typedef unsigned short U16; typedef unsigned U32; typedef unsigned long long U64;
#define REG(a) (*(volatile U32*)(a))
#define REG64(a) (*(volatile u64*)(a))
#define W 512
#define H 448
#define FB(n) ((n)*112) /* pages of 8 KB: two pictures, the depths, two small pictures for the glow, then textures */
#define ZB 224
#define GLOW1 336
#define GLOW2 364
#define TEXPAGE 372
#define UNC(p) ((void*)((U32)(p)|0x20000000))
static i32 isin(i32 a) { return sint[a&1023]; } static i32 icos(i32 a) { return sint[(a&1023)+256]; }
static U32 rs; static U32 rnd(void) { rs=rs*1103515245u+12345u; return rs>>16; }
static volatile U32 vb; static int onvb(int c) { vb++; ExitHandler(); return 0; }

/* ---- the list that the DMA unit sends to vector unit 1 and the picture chip ---- */
#define LISTQ 60000
static U32 lists[2][LISTQ*4] __attribute__((aligned(64))); static U32 *L,*tagp,*gifp; static int cur; static int peakq;
static inline void put64(U64 v) { L[0]=v; L[1]=v>>32; L+=2; }
static void topen(U32 c0,U32 c1) { tagp=L; L[1]=0; L[2]=c0; L[3]=c1; L+=4; }
static void tclose(int direct) { U32 q=(L-tagp)/4-1; tagp[0]=q|0x10000000; if (direct) tagp[3]=0x50000000|q; }
/* registers of the picture chip, after everything before them is drawn */
static void ropen(void) { topen(0x11000000,0); gifp=L; L+=4; }
static void r(int reg,U64 v) { put64(v); put64(reg); }
static void rclose(void) { gifp[0]=((L-gifp)/4-1)|0x8000; gifp[1]=0x10000000; gifp[2]=0xE; gifp[3]=0; tclose(1); }
#define TEXA_ 0x3B
enum { rPRIM=0,rRGBAQ=1,rST=2,rUV=3,rXYZF=4,rXYZ=5,rTEX0=6,rCLAMP=8,rTEX1=0x14,rXYOFF=0x18,rCONT=0x1A,rTEXA=0x3B,rFOG=0x3D,rTFLUSH=0x3F,rSCI=0x40,rALPHA=0x42,rDTHE=0x45,rCLIP=0x46,rTEST=0x47,rPABE=0x49,rFBA=0x4A,rFRAME=0x4C,rZBUF=0x4E,rBLT=0x50,rTPOS=0x51,rTREG=0x52,rTDIR=0x53,rFINISH=0x61 };
#define BLEND 0x44ull  /* see-through */
#define ADD 0x48ull    /* light on top */
#define SUB ((0x42ull)|(2ull<<4)|(128ull<<32)) /* takes light away */
#define ADDK(k) (0x68ull|((U64)(k)<<32))
#define TESTS(ate,aref,zt) ((U64)(ate)|(6ull<<1)|((U64)(aref)<<4)|(1ull<<16)|((U64)(zt)<<17)) /* alpha above aref; zt 1 always, 2 nearer */
static void frame(int page,int w,int h) { r(rFRAME,page|(U64)(w/64)<<16); r(rSCI,(U64)(w-1)<<16|(U64)(h-1)<<48); r(rXYOFF,(U64)((2048-w/2)*16)|(U64)((2048-h/2)*16)<<32); }
#define PX(x,w) ((U32)((2048-(w)/2)*16+(int)((x)*16)))
static void rect(float x,float y,float w,float h,int fw,int fh,U32 z,U32 c0) { r(rPRIM,6|1<<6); r(rRGBAQ,c0); r(rXYZ,PX(x,fw)|(U64)PX(y,fh)<<16|(U64)z<<32); r(rXYZ,PX(x+w,fw)|(U64)PX(y+h,fh)<<16|(U64)z<<32); }
static void image(float x,float y,float w,float h,int fw,int fh,float u,float v,float uw,float vh,U32 col) { r(rPRIM,6|1<<4|1<<6|1<<8); r(rRGBAQ,col); r(rUV,(U32)(u*16)|(U32)(v*16)<<16); r(rXYZ,PX(x,fw)|(U64)PX(y,fh)<<16); r(rUV,(U32)((u+uw)*16)|(U32)((v+vh)*16)<<16); r(rXYZ,PX(x+w,fw)|(U64)PX(y+h,fh)<<16); }

/* ---- pictures on the surfaces: 128 by 128, 256 colours each, all made here by formula ---- */
enum { T_FONT,T_GRASS,T_ROCK,T_SNOW,T_WATER,T_SKY,T_SKY2,T_HULL,T_CHROME,T_DOT,T_PUFF,T_ROAD,T_WALL,T_WALL2,T_TREE,T_CLOTH,T_SKIN,T_FLOOR,T_METAL,T_FIRE,T_RAIL,T_BEAM,T_SCREEN,T_PAINT,TEXN, PALN=TEXN+12 };
static U8 px[TEXN][16384] __attribute__((aligned(64))); static U32 pal[PALN][256] __attribute__((aligned(64)));
#define TBP(n) ((TEXPAGE+(n)*2)*32)
#define CBP(n) ((TEXPAGE+TEXN*2)*32+(n)*4)
static U64 tex0(int t,int p) { return TBP(t)|2ull<<14|0x13ull<<20|7ull<<26|7ull<<30|1ull<<34|(U64)CBP(p)<<37|1ull<<61; }
static void upload(int bp,int bw,int psm,int w,int h,const void* d,int bytes) { ropen(); r(rBLT,(U64)bp<<32|(U64)bw<<48|(U64)psm<<56); r(rTPOS,0); r(rTREG,w|(U64)h<<32); r(rTDIR,0); rclose(); int q=bytes/16; 
	topen(0,0x50000001); L[0]=q|0x8000; L[1]=0x08000000; L[2]=L[3]=0; L+=4; tclose(0); L[0]=q|0x30000000; L[1]=(U32)d&0x1FFFFFFF; L[2]=0; L[3]=0x50000000|q; L+=4; ropen(); r(rTFLUSH,0); rclose(); }
static U32 hash2(int x,int y,int s) { U32 h=x*374761393u+y*668265263u+s*2147483647u; h=(h^h>>13)*1274126177u; return h^h>>16; }
/* smooth chance, repeats after p cells, 0 to 1 */
static float noise(float x,float y,int p,int s) { int a=(int)floorf(x),b=(int)floorf(y); float u=x-a,v=y-b; u=u*u*(3-2*u); v=v*v*(3-2*v);
	#define N_(i,j) ((hash2(((a+i)%p+p)%p,((b+j)%p+p)%p,s)&0xFFFF)/65535.f)
	return (N_(0,0)*(1-u)+N_(1,0)*u)*(1-v)+(N_(0,1)*(1-u)+N_(1,1)*u)*v; }
static float fbm(float x,float y,int p,int s,int o) { float r=0,a=.5f,t=0; for (;o--;) { r+=a*noise(x,y,p,s); t+=a; a*=.55f; x*=2; y*=2; p*=2; s+=7; } return r/t; }
static int clampi(int v,int a,int b) { return v<a?a:v>b?b:v; } static float clampf(float v,float a,float b) { return v<a?a:v>b?b:v; }
/* colours from a few stops: position, 0xAABBGGRR (AA up to 80) */
static void ramp(int p,int n,const U32* s) { for (int i=0;i<256;i++) { int k=0; while (k<n-2&&(U32)i>s[k*2+2]) k++; int a=s[k*2],b=s[k*2+2],t=i<a?0:i>b?256:(i-a)*256/(b-a); U32 c=0; for (int j=0;j<32;j+=8) c|=((((s[k*2+1]>>j&255)*(256-t)+(s[k*2+3]>>j&255)*t)>>8)&255)<<j; pal[p][(i&~24)|(i&8)<<1|(i&16)>>1]=c; } }
#define RAMP(p,...) do { static const U32 s_[]={__VA_ARGS__}; ramp(p,sizeof s_/8,s_); } while (0)
static float seg(float x,float y,float ax,float ay,float bx,float by) { float dx=bx-ax,dy=by-ay,t=clampf(((x-ax)*dx+(y-ay)*dy)/(dx*dx+dy*dy),0,1); dx=ax+t*dx-x; dy=ay+t*dy-y; return sqrtf(dx*dx+dy*dy); }
static void textures(void) {
	for (int g=0;g<64;g++) for (int y=0;y<12;y++) for (int x=0;x<8;x++) px[T_FONT][((g>>4)*12+y)*128+(g&15)*8+x]=font[g][y]>>x&1?255:0;
	for (int y=0;y<128;y++) for (int x=0;x<128;x++) { int i=y*128+x; float u=x/128.f,v=y/128.f,n=fbm(u*8,v*8,8,1,4),m=fbm(u*4,v*4,4,31,5),cx=(x-63.5f)/63.5f,cy=(y-63.5f)/63.5f,d=sqrtf(cx*cx+cy*cy);
		#define P(t,e) px[t][i]=clampi((int)(e),0,255)
		P(T_GRASS,(n*.6f+(hash2(x,y,3)&255)/255.f*.4f)*255); { float k=fbm(u*4,v*8+m*2,8,11,5); P(T_ROCK,(k-.2f)*420); } P(T_SNOW,150+n*150);
		{ float c=fbm(u*6,v*6,6,77,5); c=clampf((c-.48f)*4,0,1)*clampf(v*5-.4f,0,1)*clampf((1-v)*6,0,1); int g=v*127; P(T_SKY,c>.02f?128+c*127:g); P(T_SKY2,(hash2(x,y,9)&1023)<5?200+(hash2(x,y,10)&55):g); }
		{ int a=x&31,b=(y+((x>>5)&1)*16)&31; int e=a==0||b==0,l=a==1||b==1; P(T_HULL,(e?60:l?230:150)+((hash2(x>>5,(y+((x>>5)&1)*16)>>5,5)&63)-32)*!e+n*30+((a==5||a==27)&&(b==5||b==27)?-70:0)); }
		{ float k=cy<0?.55f+.45f*powf(clampf(-cy,0,1),.7f):.12f+.35f*cy; k+=.25f*(noise(u*8,1,8,4)-.5f)*(fabsf(cy)<.12f); if (d<1&&cy<-.45f&&cy>-.62f&&fabsf(cx)<.4f) k=1; P(T_CHROME,k*255); }
		P(T_DOT,powf(clampf(1-d,0,1),2)*255); P(T_PUFF,clampf((1-d)*1.6f-(1-fbm(u*5,v*5,5,5,4))*.8f,0,1)*255); P(T_FIRE,clampf((1-d)*2-(1-fbm(u*6,v*6,6,8,4))*1.1f,0,1)*255);
		P(T_ROAD,(x<5||x>122)?235:(abs(x-64)<2&&(y&63)<36)?235:70+n*70+(hash2(x,y,4)&31)-((x>26&&x<42)||(x>86&&x<102))*18);
		{ int a=x&15,b=y&15,w=a>3&&a<13&&b>3&&b<13; U32 q=hash2(x>>4,y>>4,6); P(T_WALL,w?(q&7)<3?200+(q>>8&40)+(b-4)*1:130+(b-3)*5:30+n*70); w=b>2&&b<11&&a!=0; q=hash2(x>>3,y>>4,12); P(T_WALL2,w?(q&3)==0?205+(q>>8&40):128+a*3:20+n*60); }
		{ float t=cy*.5f+.5f,k=.92f-1.5f*fabsf(cx)*(1.05f-t*.35f)*1.f; float e=t*.62f-fabsf(cx)+(fbm(u*10,v*10,10,14,3)-.5f)*.5f+.06f*sinf(t*40); (void)k; int trunk=fabsf(cx)<.07f&&t>.85f; P(T_TREE,trunk?20:t<.9f&&e>0&&t>.03f?70+fbm(u*16,v*16,16,15,2)*180:0); }
		P(T_CLOTH,120+50*sinf(u*6.2832f*8)*sinf(v*6.2832f*8)+(n-.5f)*160); P(T_SKIN,150+n*80);
		{ int a=x&63,b=y&63,e=a<2||b<2; P(T_FLOOR,e?20:((x>>6^y>>6)&1?170:90)+m*60); } { int a=x&63,b=y&31,e=a<2||b<2; P(T_METAL,e?40:120+n*90+(a==2||b==2)*60+((x*5+y*3)%37==0)*30); }
		P(T_RAIL,y<12||y>116?30:(x+y)%64<32?250:60); P(T_BEAM,powf(clampf(1-fabsf(cx),0,1),1.5f)*(1-v)*255); { int a=(x>>3),b=y; float l=.5f+.5f*sinf(a*1.7f)*sinf(a*.6f+2); P(T_SCREEN,(127-b)/128.f<l&&(x&7)<6&&(y&7)<6?90+(127-b):10); }
		{ int a=y&63; P(T_PAINT,a<8?250:a<12?30:140+n*40); } }
	RAMP(T_FONT,0,0,255,0x80FFFFFF); RAMP(T_GRASS,0,0x80123818,140,0x80307A38,255,0x8068B060); RAMP(T_ROCK,0,0x80283038,130,0x80607080,255,0x80A0B4C4); RAMP(T_SNOW,0,0x80C0A090,255,0x80FFFFFF);
	RAMP(T_WATER,0,0x5060300C,150,0x60A0682C,220,0x68D0A860,255,0x78FFFFFF); RAMP(T_SKY,0,0x80903818,90,0x80E09858,127,0x80F8E0C8,128,0x80F0C8A0,255,0x80FFFFFF); RAMP(T_SKY2,0,0x80200804,80,0x80502018,127,0x80703890,128,0x80402020,255,0x80FFFFFF);
	RAMP(T_HULL,0,0x80302820,255,0x80F0F0F0); RAMP(T_CHROME,0,0x80100C08,60,0x80404850,130,0x80B08050,200,0x80F0C090,255,0x80FFFFFF); RAMP(T_DOT,0,0,255,0x80FFFFFF); RAMP(T_PUFF,0,0x00FFFFFF,255,0x60FFFFFF); RAMP(T_FIRE,0,0x00000000,60,0x40000860,130,0x802060F0,200,0x8060D0FF,255,0x80FFFFFF);
	RAMP(T_ROAD,0,0x80181818,200,0x80686464,235,0x80E0E0E0,255,0x80FFFFFF); RAMP(T_WALL,0,0x80404858,110,0x80788898,128,0x80402818,195,0x80906840,200,0x8060C8FF,255,0x80C0F0FF); RAMP(T_WALL2,0,0x80282420,100,0x80585048,128,0x80504020,195,0x80B09060,205,0x80FFE090,255,0x80FFFFD0);
	RAMP(T_TREE,0,0,1,0,20,0x80204060,40,0x80204060,60,0x80103010,255,0x8060C050); RAMP(T_CLOTH,0,0x80201060,255,0x806050FF); RAMP(T_SKIN,0,0x80203050,255,0x80A0C8F8); RAMP(T_FLOOR,0,0x60181410,255,0x60C0B0A0); RAMP(T_METAL,0,0x80201C18,255,0x80C8C0B0); RAMP(T_RAIL,0,0x80202020,60,0x802020D0,250,0x80F0F0F0,255,0x80FFFFFF);
	RAMP(T_BEAM,0,0,255,0x80FFFFFF); RAMP(T_SCREEN,0,0x80100804,60,0x80100804,90,0x8000FF40,150,0x8000E0FF,217,0x804020FF,255,0x80FFFFFF); RAMP(T_PAINT,0,0x80202020,255,0x80F0F0F0);
	static const U32 dye[12]={0x804040FF,0x80FF8040,0x8040E060,0x8020C0FF,0x80FF40C0,0x80E0E0E0,0x8080FFFF,0x80FFC040,0x806020A0,0x80404040,0x8060FF20,0x80A060FF};
	for (int i=0;i<12;i++) { U32 s[4]={0,0,255,dye[i]}; s[1]=0x80000000|((dye[i]>>2)&0x3F3F3F); ramp(TEXN+i,2,s); } }
static void water(int t) { static i16 w[2][128]; for (int i=0;i<128;i++) { w[0][i]=(isin(i*8+t*3)+isin(i*24-t*5)/2)>>6; w[1][i]=(isin(i*16+t*4)+isin(i*40+t*7)/2)>>6; } U8* p=px[T_WATER]; for (int y=0;y<128;y++) for (int x=0;x<128;x++) { int v=w[0][(x+(w[1][y]>>3))&127]+w[1][(y+x)&127]; *p++=128+(v>>1); } FlushCache(0); }

/* ---- meshes: strips of points, ready for vector unit 1 ---- */
typedef struct { float x,y,z; } V3;
typedef struct { U32* d; int q,nv; float s,rad; } Mesh;
#define BATCH 80
static U32 arena[7<<20>>2] __attribute__((aligned(64))); static U32* ar=arena; static Mesh* mm; static int mabe,bn; static i16 bp[BATCH][4],bt[BATCH][2]; static i8 bnm[BATCH][4]; static float msc;
static void bflush(void) { if (!bn) return; U32* p=ar; int n=bn; *p++=0; *p++=0; *p++=0x01000404; *p++=0x6C028000; *p++=n; *p++=0; *p++=0; *p++=0; U64 g=n|0x8000|1ull<<46|(U64)(4|1<<3|1<<4|1<<5|mabe<<6)<<47|3ull<<60; *p++=g; *p++=g>>32; *p++=0x412; *p++=0;
	*p++=0x01000103; *p++=0x6D008002|n<<16; memcpy(p,bp,n*8); p+=n*2; *p++=0x6E008003|n<<16; memcpy(p,bnm,n*4); p+=n; *p++=0x65008004|n<<16; memcpy(p,bt,n*4); p+=n; *p++=0x14000000; while ((p-ar)&3) *p++=0; ar=p; mm->nv+=n; bn=0; }
static void pt(V3 p,V3 n,float b,float s,float t,int start) { if (bn==BATCH) { bflush(); } if (bn==0&&start==0) { /* goes on in a new batch: the last two points again */ i16 a[2][4],c[2][2]; i8 e[2][4]; memcpy(a,bp+BATCH-2,16); memcpy(c,bt+BATCH-2,8); memcpy(e,bnm+BATCH-2,8); memcpy(bp,a,16); memcpy(bt,c,8); memcpy(bnm,e,8); bp[0][3]=bp[1][3]=(i16)0x8000; bn=2; }
	bp[bn][0]=lrintf(p.x*msc); bp[bn][1]=lrintf(p.y*msc); bp[bn][2]=lrintf(p.z*msc); bp[bn][3]=start?(i16)0x8000:0; bnm[bn][0]=lrintf(n.x*127); bnm[bn][1]=lrintf(n.y*127); bnm[bn][2]=lrintf(n.z*127); bnm[bn][3]=clampi(lrintf(b*127),0,127); bt[bn][0]=lrintf(s*4096); bt[bn][1]=lrintf(t*4096); bn++; float d=sqrtf(p.x*p.x+p.y*p.y+p.z*p.z); if (d>mm->rad) mm->rad=d; }
static void mopen(Mesh* m,float biggest,int abe) { mm=m; m->d=ar; m->nv=0; m->rad=0; msc=32000/biggest; m->s=1/msc; mabe=abe; bn=0; }
static void mclose(void) { bflush(); mm->q=(ar-mm->d)/4; if (ar>arena+sizeof arena/4) for (;;); }
static V3 v3(float x,float y,float z) { return (V3){x,y,z}; } static V3 vsub(V3 a,V3 b) { return v3(a.x-b.x,a.y-b.y,a.z-b.z); }
static V3 vnorm(V3 a) { float d=sqrtf(a.x*a.x+a.y*a.y+a.z*a.z); return d<1e-9f?v3(0,1,0):v3(a.x/d,a.y/d,a.z/d); } static V3 vcross(V3 a,V3 b) { return v3(a.y*b.z-a.z*b.y,a.z*b.x-a.x*b.z,a.x*b.y-a.y*b.x); }
/* a cloth of nu by nv points; closed: the last column is the first one again */
static V3 gp[40*40]; static float gb[40*40];
static void grid(int nu,int nv,int closed,float su,float sv,int flip) { static V3 n[40*40]; for (int j=0;j<nv;j++) for (int i=0;i<nu;i++) { int a=i?i-1:closed?nu-2:0,b=i<nu-1?i+1:closed?1:nu-1,c=j?j-1:0,d=j<nv-1?j+1:nv-1; V3 e=vsub(gp[j*nu+b],gp[j*nu+a]),f=vsub(gp[d*nu+i],gp[c*nu+i]); if (e.x*e.x+e.y*e.y+e.z*e.z<1e-9f) { int k=j?j-1:1; e=vsub(gp[k*nu+b],gp[k*nu+a]); } V3 q=vnorm(vcross(f,e)); n[j*nu+i]=flip?v3(-q.x,-q.y,-q.z):q; }
	for (int j=0;j<nv-1;j++) for (int i=0;i<nu;i++) for (int k=0;k<2;k++) { int q=(j+k)*nu+i; pt(gp[q],n[q],gb[q],i*su/(nu-1)-(su>7?su/2:0),(j+k)*sv/(nv-1)-(sv>7?sv/2:0),i==0); } }
static void gfill(float b) { for (int i=0;i<1600;i++) gb[i]=b; }
/* a rounded body around the y axis from y0 to y1; r0 r1 how thick at the ends, e how square (1 round) */
static void body(V3 c,float rx,float y0,float y1,float rz,float r0,float r1,int nu,int nv,float su,float sv) { for (int j=0;j<nv;j++) { float t=(float)j/(nv-1),k=sinf(t*3.14159f),q=powf(k<0?0:k,.45f)*(r0+(r1-r0)*t),y=y0+(y1-y0)*(.5f-.5f*cosf(t*3.14159f)); for (int i=0;i<nu;i++) { float a=i*6.28318f/(nu-1); gp[j*nu+i]=v3(c.x+rx*q*cosf(a),c.y+y,c.z+rz*q*sinf(a)); } } grid(nu,nv,1,su,sv,1); }
static void face(V3 a,V3 b,V3 c,V3 d,float s,float t,float br) { V3 n=vnorm(vcross(vsub(c,a),vsub(b,a))); n=v3(-n.x,-n.y,-n.z); pt(a,n,br,0,t,1); pt(b,n,br,s,t,1); pt(c,n,br,0,0,0); pt(d,n,br,s,0,0); }
static void pbox(float x,float y,float z,float w,float h,float d,float s,float t) { V3 p[8]; for (int i=0;i<8;i++) p[i]=v3(x+(i&1?w:-w),y+(i&2?h:0),z+(i&4?d:-d)); face(p[1],p[0],p[3],p[2],s,t,1); face(p[4],p[5],p[6],p[7],s,t,1); face(p[0],p[4],p[2],p[6],s,t,1); face(p[5],p[1],p[7],p[3],s,t,1); face(p[2],p[6],p[3],p[7],.4f,.1f,1); }

/* ---- the eye ---- */
typedef struct { float m[3][3]; V3 t; } Mtx; /* columns, then the place */
static Mtx view; static V3 eye; static float fx,fy,znear,zfar,fog0,fog1; static float vsx,vsy,vox,voy; static int mirrored; /* view: rows are the directions right, up, ahead */
static V3 lampdir[3]; static float lampcol[3][3],amb[3];
static const Mtx ONE={{{1,0,0},{0,1,0},{0,0,1}},{0,0,0}};
static Mtx rot(float ay,float ax,float az) { float a=sinf(ax),b=cosf(ax),c=sinf(ay),d=cosf(ay),e=sinf(az),f=cosf(az); Mtx m; m.m[0][0]=d*f+c*a*e; m.m[1][0]=c*a*f-d*e; m.m[2][0]=c*b; m.m[0][1]=b*e; m.m[1][1]=b*f; m.m[2][1]=-a; m.m[0][2]=d*a*e-c*f; m.m[1][2]=d*a*f+c*e; m.m[2][2]=d*b; m.t=v3(0,0,0); return m; }
static V3 mdir(const Mtx* m,V3 p) { return v3(m->m[0][0]*p.x+m->m[1][0]*p.y+m->m[2][0]*p.z,m->m[0][1]*p.x+m->m[1][1]*p.y+m->m[2][1]*p.z,m->m[0][2]*p.x+m->m[1][2]*p.y+m->m[2][2]*p.z); }
static V3 mpt(const Mtx* m,V3 p) { V3 q=mdir(m,p); return v3(q.x+m->t.x,q.y+m->t.y,q.z+m->t.z); }
static Mtx mmul(const Mtx* a,const Mtx* b) { Mtx r; for (int i=0;i<3;i++) { V3 q=mdir(a,v3(b->m[i][0],b->m[i][1],b->m[i][2])); r.m[i][0]=q.x; r.m[i][1]=q.y; r.m[i][2]=q.z; } r.t=mpt(a,b->t); return r; }
static Mtx at(V3 p,float ay,float ax,float az) { Mtx m=rot(ay,ax,az); m.t=p; return m; }
static void look(V3 e,V3 to,float roll,float zoom,float n,float f) { V3 d=vnorm(vsub(to,e)),x=vnorm(vcross(v3(0,1,0),d)),y=vcross(d,x); float s=sinf(roll),c=cosf(roll); V3 X=v3(x.x*c+y.x*s,x.y*c+y.y*s,x.z*c+y.z*s),Y=v3(y.x*c-x.x*s,y.y*c-x.y*s,y.z*c-x.z*s); if (mirrored) X=v3(-X.x,-X.y,-X.z);
	view.m[0][0]=X.x; view.m[1][0]=X.y; view.m[2][0]=X.z; view.m[0][1]=Y.x; view.m[1][1]=Y.y; view.m[2][1]=Y.z; view.m[0][2]=d.x; view.m[1][2]=d.y; view.m[2][2]=d.z; eye=e; view.t=v3(0,0,0); V3 q=mdir(&view,e); view.t=v3(-q.x,-q.y,-q.z); fx=zoom; fy=zoom*4/3; znear=n; zfar=f; }
static void viewport(float x,float y,float w,float h) { vsx=w/2; vsy=-h/2; vox=2048-W/2+x+w/2; voy=2048-H/2+y+h/2; }
static int seen(V3 p,float rad) { V3 q=mpt(&view,p); if (q.z<-rad||q.z>zfar+rad) return 0; float k=q.z+rad*1.6f; return fabsf(q.x)*fx<k+rad*fx&&fabsf(q.y)*fy<k+rad*fy; }
static int tris;
static void obj(const Mesh* m,const Mtx* w,int kind,float solid) { if (!seen(w->t,m->rad*1.01f*sqrtf(w->m[0][0]*w->m[0][0]+w->m[0][1]*w->m[0][1]+w->m[0][2]*w->m[0][2])*(kind>=8?3:1))) return; kind&=7; Mtx v=mmul(&view,w); topen(0x10000000,0); L[0]=0; L[1]=0; L[2]=0x01000404; L[3]=0x6C130000; float* f=(float*)(L+4); float A=(zfar+znear)/(zfar-znear),B=-2*zfar*znear/(zfar-znear);
	for (int i=0;i<3;i++,f+=4) { f[0]=v.m[i][0]*fx*m->s; f[1]=v.m[i][1]*fy*m->s; f[3]=v.m[i][2]*m->s; f[2]=f[3]*A; } f[0]=v.t.x*fx; f[1]=v.t.y*fy; f[3]=v.t.z; f[2]=f[3]*A+B; f+=4;
	f[0]=vsx; f[1]=vsy; f[2]=-8380000; f[3]=-255/(fog1-fog0); f+=4; f[0]=vox; f[1]=voy; f[2]=8388000; f[3]=255*fog1/(fog1-fog0); f+=4;
	float q=1/(127*sqrtf(w->m[0][0]*w->m[0][0]+w->m[0][1]*w->m[0][1]+w->m[0][2]*w->m[0][2])); for (int i=0;i<3;i++,f+=4) { for (int k=0;k<3;k++) f[k]=(lampdir[k].x*w->m[i][0]+lampdir[k].y*w->m[i][1]+lampdir[k].z*w->m[i][2])*q; f[3]=0; }
	float c=kind==2?1:1/127.f; for (int i=0;i<3;i++,f+=4) { f[0]=lampcol[i][0]*c; f[1]=lampcol[i][1]*c; f[2]=lampcol[i][2]*c; f[3]=0; } f[0]=amb[0]*c; f[1]=amb[1]*c; f[2]=amb[2]*c; f[3]=kind==2?solid/127:solid; f+=4; f[0]=fabsf(vsx)/2020; f[1]=fabsf(vsy)/2020; f[2]=1; f[3]=255; f+=4;
	float e=.49f/127*q*127; for (int i=0;i<3;i++,f+=4) { f[0]=v.m[i][0]*e; f[1]=-v.m[i][1]*e; f[2]=f[3]=0; } f[0]=f[1]=.5f; f[2]=f[3]=0; f+=4; ((int*)f)[0]=kind; ((int*)f)[1]=((int*)f)[2]=((int*)f)[3]=0; f+=4; L=(U32*)f; tclose(0);
	L[0]=m->q|0x30000000; L[1]=(U32)m->d&0x1FFFFFFF; L[2]=L[3]=0; L+=4; tris+=m->nv; }
#define ZMASK 0x100000000ull
static void state(int t,int p,U64 blend,U64 test,int zwrite) { ropen(); r(rTEX0,tex0(t,p)); r(rALPHA,blend); r(rTEST,test); r(rZBUF,ZB|1ull<<24|(zwrite?0:ZMASK)); rclose(); }
#define SOLID BLEND,TESTS(0,0,2),1
static void fogcol(U32 c) { ropen(); r(rFOG,c); rclose(); }
/* flat pictures that always face the eye */
static int spn; static void sopen(int t,int p,U64 blend) { ropen(); r(rTEX0,tex0(t,p)); r(rALPHA,blend); r(rTEST,TESTS(0,0,2)); r(rZBUF,ZB|1ull<<24|ZMASK); r(rPRIM,6|1<<4|1<<6|1<<8); spn=0; }
static void sprite(V3 p,float size,U32 col) { V3 q=mpt(&view,p); if (q.z<znear*2||q.z>zfar) return; float k=1/q.z,x=q.x*fx*k,y=q.y*fy*k,w=size*fx*k,h=size*fy*k; if (x-w>1||x+w<-1||y-h>1||y+h<-1||w>3) return; float A=(zfar+znear)/(zfar-znear),B=-2*zfar*znear/(zfar-znear); U32 z=8388000-8380000*(A+B*k); int X=(vox+x*vsx)*16,Y=(voy+y*vsy)*16,w1=w*vsx*16,h1=-h*vsy*16; r(rRGBAQ,col); r(rUV,8|8<<16); r(rXYZ,(U32)(X-w1)|(U64)(U32)(Y-h1)<<16|(U64)z<<32); r(rUV,2040|2040<<16); r(rXYZ,(U32)(X+w1)|(U64)(U32)(Y+h1)<<16|(U64)z<<32); spn++; }
static void sclose(void) { rclose(); }

/* ---- a picture: begin, end ---- */
static int back; static U32 lastflip; static int inflight; static U32 pics; static int ticksper=1;
#define TITLE_BG 0x80301810
extern U32 vu_start[],vu_end[];
static void begin(void) { cur^=1; L=lists[cur]; tris=0; topen(0,0); L[0]=0x03000014; L[1]=0x020001F6; L[2]=0; L[3]=0; L+=4; tclose(0); 
	ropen(); frame(FB(back),W,H); r(rZBUF,ZB|1ull<<24); r(rTEST,TESTS(0,0,1)); r(rCONT,1); r(rCLIP,1); r(rDTHE,0); r(rPABE,0); r(rFBA,0); r(rTEXA,0x80ull<<32); r(rTEX1,1<<5|1<<6); r(rCLAMP,0); r(rALPHA,BLEND); r(rPRIM,6); r(rRGBAQ,0x80000000); r(rXYZ,PX(0,W)|(U64)PX(0,H)<<16); r(rXYZ,PX(W,W)|(U64)PX(H,H)<<16); rclose(); }
static void glow(int limit,int k) { ropen(); r(rTFLUSH,0); frame(GLOW1,256,224); r(rZBUF,ZB|1ull<<24|ZMASK); r(rTEST,TESTS(0,0,1)); r(rCLAMP,5); r(rTEX0,(U64)FB(back)*32|8ull<<14|9ull<<26|9ull<<30|1ull<<35); r(rALPHA,0x0Aull|(2ull<<4)|(128ull<<32)); /* only the new picture */ image(0,0,256,224,256,224,.5f,.5f,512,448,0x80808080); r(rALPHA,SUB); rect(0,0,256,224,256,224,0,0x80000000|limit*0x10101);
	r(rTFLUSH,0); frame(GLOW2,128,112); r(rTEX0,GLOW1*32|4ull<<14|8ull<<26|8ull<<30|1ull<<35); r(rALPHA,0x0Aull|(2ull<<4)|(128ull<<32)); image(0,0,128,112,128,112,.5f,.5f,256,224,0x80808080); 
	r(rTFLUSH,0); frame(FB(back),W,H); r(rTEX0,GLOW2*32|2ull<<14|7ull<<26|7ull<<30|1ull<<35); r(rALPHA,ADDK(k)); for (int i=0;i<4;i++) image(0,0,512,448,W,H,1.8f+(i&1?1.6f:-1.6f),1.8f+(i&2?1.6f:-1.6f),124.4f,108.4f,0x80808080); r(rCLAMP,0); r(rTFLUSH,0); rclose(); }
static void topentext(void) { ropen(); frame(FB(back),W,H); r(rTEX0,tex0(T_FONT,T_FONT)); r(rALPHA,BLEND); r(rTEST,TESTS(0,0,1)); r(rZBUF,ZB|1ull<<24|ZMASK); }
static void text(float x,float y,float w,float h,U32 c,const char* s) { for (;*s;s++,x+=w*7/8) { int g=*s-32; if (g>0&&g<64) image(x,y,w*7/8,h,W,H,(g&15)*8+.5f,(g>>4)*12+.5f,7,11,c); } }
static void wait_gs(void) { while (REG(0x10009000)&0x100); while (!(REG64(0x12001000)&2)); }
static void show(void) { REG64(0x12000070)=REG64(0x12000090)=(U64)FB(back^1)|8ull<<9; back^=1; }
static void end(void) { ropen(); r(rFINISH,0); rclose(); L[0]=0x70000000; L[1]=L[2]=L[3]=0; L+=4; int q=(L-lists[cur])/4; if (q>peakq) peakq=q; if (q>LISTQ) for (;;); SyncDCache(lists[cur],L);
	if (inflight) wait_gs(); REG64(0x12001000)=2; }
static void flip(void) { /* the picture that is finished goes on the screen at the next picture change */ if (vb-lastflip>=(U32)ticksper) { U32 v=vb; while (vb==v); } else while (vb-lastflip<(U32)ticksper); lastflip=vb; show(); pics++; }
static void kick(void) { REG(0x10009030)=(U32)lists[cur]&0x1FFFFFFF; REG(0x10009020)=0; REG(0x10009000)=0x145; inflight=1; }
