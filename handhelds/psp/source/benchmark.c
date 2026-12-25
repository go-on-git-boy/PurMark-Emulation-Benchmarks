/* "PSP Benchmark" for the PSP, version 3: loads an emulator the way demanding 3D games do. Everything in it (code, pictures, models, sounds) is
   made by this file. Four parts of 10 seconds, 60 pictures a second wanted: WORLD (landscape seen far away, trees with shadows, water), CROWD
   (38 jointed figures with weighted vertices and shadows, flags in the wind, skeletons on the vector unit), EFFECTS (picture drawn into textures and
   used again, a curved sheet of lava, particles in many small lists, moving palettes), LOGIC (colliding balls with shadows, unpacking pictures while it
   runs, many small draws). Sound: 28 voices with echo through the sound library. */
typedef unsigned u32; typedef unsigned short u16; typedef unsigned char u8; typedef signed char s8; typedef short s16; typedef int s32;
#include "font.h"
#define A16 __attribute__((aligned(16)))
#define A64 __attribute__((aligned(64)))
#define MEN 38
#ifndef PART
#define PART -1
#endif
/* ---- the system's functions: name of the library, then its functions with their numbers ---- */
#define LIB(tag,name,attr) __asm__(".section .rodata.str,\"a\"\n" tag "_s: .asciz \"" name "\"\n.align 2\n.section .lib.stub,\"a\"\n.word " tag "_s\n.word " attr "\n.word (" tag "_e-" tag "_t)/8<<16|5\n.word " tag "_n\n.word " tag "_t\n.section .rodata.nid." tag ",\"a\"\n" tag "_n:\n.section .sceStub." tag ",\"ax\"\n" tag "_t:\n.text\n");
#define FN(tag,fn,nid) __asm__(".section .rodata.nid." tag ",\"a\"\n.word " nid "\n.section .sceStub." tag ",\"ax\"\n.globl " fn "\n.ent " fn "\n.set noreorder\n" fn ": jr $31\nnop\n.set reorder\n.end " fn "\n.text\n");
#define END(tag) __asm__(".section .sceStub." tag ",\"ax\"\n" tag "_e:\n.text\n");
LIB("thr","ThreadManForUser","0x40010000") FN("thr","sceKernelCreateThread","0x446D8DE6") FN("thr","sceKernelStartThread","0xF475845D") FN("thr","sceKernelSleepThread","0x9ACE131E") FN("thr","sceKernelGetSystemTimeLow","0x369ED59D") FN("thr","sceKernelDelayThread","0xCEADEB47") END("thr")
LIB("iof","IoFileMgrForUser","0x40010000") FN("iof","sceIoOpen","0x109F50BC") FN("iof","sceIoClose","0x810C4BC3") FN("iof","sceIoRead","0x6A638D83") FN("iof","sceIoWrite","0x42EC03AC") FN("iof","sceIoGetstat","0xACE946E8") FN("iof","sceIoMkdir","0x06A70004") END("iof")
int sceIoOpen(const char*,int,int); int sceIoClose(int); int sceIoRead(int,void*,int); int sceIoWrite(int,const void*,int); int sceIoGetstat(const char*,void*); int sceIoMkdir(const char*,int); int sceKernelDelayThread(u32);
LIB("dsp","sceDisplay","0x40010000") FN("dsp","sceDisplaySetMode","0x0E20F177") FN("dsp","sceDisplaySetFrameBuf","0x289D82FE") FN("dsp","sceDisplayWaitVblankStart","0x984C27E7") FN("dsp","sceDisplayGetVcount","0x9C6EAAD7") END("dsp")
LIB("ge","sceGe_user","0x40010000") FN("ge","sceGeEdramGetAddr","0xE47E40E4") FN("ge","sceGeListEnQueue","0xAB49E76A") FN("ge","sceGeDrawSync","0xB287BD61") END("ge")
LIB("ctl","sceCtrl","0x40010000") FN("ctl","sceCtrlPeekBufferPositive","0x3A622550") END("ctl")
LIB("aud","sceAudio","0x40010000") FN("aud","sceAudioChReserve","0x5EC81C55") FN("aud","sceAudioOutputBlocking","0x136CAF51") END("aud")
LIB("utl","UtilsForUser","0x40010000") FN("utl","sceKernelDcacheWritebackAll","0x79D1C3FA") END("utl")
LIB("sas","sceSasCore","0x40010000") FN("sas","sasInit","0x42778A9F") FN("sas","sasCore","0xA3589D81") FN("sas","sasVoice","0x99944089") FN("sas","sasPitch","0xAD84D37F") FN("sas","sasVolume","0x440CA7D8") FN("sas","sasOn","0x76F01ACA") FN("sas","sasOff","0xA0CF2FA4") FN("sas","sasEnv","0xCBCD4F79") FN("sas","sasRevType","0x33D4AB37") FN("sas","sasRevParam","0x267A6DD2") FN("sas","sasRevVon","0xF983B186") FN("sas","sasRevVol","0xD5A229C9") END("sas")
LIB("pow","scePower","0x40010000") FN("pow","scePowerSetClockFrequency","0x737486F2") END("pow")
int sceKernelCreateThread(const char*,int(*)(u32,void*),int,int,u32,void*); int sceKernelStartThread(int,u32,void*); int sceKernelSleepThread(void); u32 sceKernelGetSystemTimeLow(void);
int sceDisplaySetMode(int,int,int); int sceDisplaySetFrameBuf(void*,int,int,int); int sceDisplayWaitVblankStart(void); int sceDisplayGetVcount(void); u8* sceGeEdramGetAddr(void); int sceGeListEnQueue(void*,void*,int,void*); int sceGeDrawSync(int);
int sceCtrlPeekBufferPositive(void*,int); int sceAudioChReserve(int,int,int); int sceAudioOutputBlocking(int,int,void*); void sceKernelDcacheWritebackAll(void); int scePowerSetClockFrequency(int,int,int);
int sasInit(void*,int,int,int,int); int sasCore(void*,void*); int sasVoice(void*,int,void*,int,int); int sasPitch(void*,int,int); int sasVolume(void*,int,int,int,int,int); int sasOn(void*,int); int sasOff(void*,int); int sasEnv(void*,int,u32,u32); int sasRevType(void*,int); int sasRevParam(void*,int,int); int sasRevVon(void*,int,int); int sasRevVol(void*,int,int);
extern char __lib_stub_top[], __lib_stub_bottom[], _gp[];
const struct { u16 attr,ver; char name[28]; void *gp,*ent,*entend,*stub,*stubend; } module_info __attribute__((section(".rodata.sceModuleInfo"),used))={0,0x101,"PSP Benchmark",_gp,0,0,__lib_stub_top,__lib_stub_bottom};
void* memset(void* d,int c,u32 n) { u8* p=d; while (n--) *p++=c; return d; }
void* memcpy(void* d,const void* s,u32 n) { u8* p=d; const u8* q=s; if (!(((u32)d|(u32)s|n)&3)) { u32* a=d; const u32* b=s; for (n>>=2;n--;) *a++=*b++; } else while (n--) *p++=*q++; return d; }

/* ---- numbers ---- */
static float sint[1024]; static float fsin(float x) { s32 i=(s32)(x*1024.f); return sint[i&1023]; } static float fcos(float x) { return fsin(x+.25f); } /* period 1 */
static float msin(float x) { float s=1; if (x>=.5f) { x-=.5f; s=-1; } if (x>.25f) x=.5f-x; x*=6.2831853f; float y=x*x; return s*x*(1-y*(1/6.f-y*(1/120.f-y/5040.f))); }
static float root(float x) { float r; __asm__("sqrt.s %0,%1":"=f"(r):"f"(x)); return r; }
static u32 rs=7; static u32 rnd(void) { rs=rs*1103515245u+12345u; return rs>>8; } static float rn(void) { return (rnd()&0xffff)*(1/65536.f); }
static float hash(int x,int y) { u32 h=x*374761393u+y*668265263u; h=(h^(h>>13))*1274126177u; return ((h^(h>>16))&0xffff)*(1/65536.f); }
static float noise(float x,float y,int m) { int i=(int)x,j=(int)y; float a=x-i,b=y-j; a=a*a*(3-2*a); b=b*b*(3-2*b); m--; return (hash(i&m,j&m)*(1-a)+hash((i+1)&m,j&m)*a)*(1-b)+(hash(i&m,(j+1)&m)*(1-a)+hash((i+1)&m,(j+1)&m)*a)*b; }
typedef struct { float m[16]; } A16 Mat; /* rows are the axes, then the place */
/* the vector unit: a*b with a first, as most PSP games do it */
#define W(x) ".word " #x "\n"
#define LVQ(vt,rs,off) (0xD8000000u|(rs)<<21|((vt)&31)<<16|(off)|((vt)>>5))
#define SVQ(vt,rs,off) (0xF8000000u|(rs)<<21|((vt)&31)<<16|(off)|((vt)>>5))
static void vmul4(Mat* r,const Mat* a,const Mat* b) { register Mat* x __asm__("$4")=r; register const Mat* y __asm__("$5")=a; register const Mat* z __asm__("$6")=b;
	__asm__ volatile(".word %3,%4,%5,%6,%7,%8,%9,%10,%11,%12,%13,%14,%15\n"::"r"(x),"r"(y),"r"(z),"i"(LVQ(0,5,0)),"i"(LVQ(1,5,16)),"i"(LVQ(2,5,32)),"i"(LVQ(3,5,48)),"i"(LVQ(4,6,0)),"i"(LVQ(5,6,16)),"i"(LVQ(6,6,32)),"i"(LVQ(7,6,48)),
	"i"(0xF0008080u|0u<<16|(4u^0x20)<<8|8u),"i"(SVQ(8,4,0)),"i"(SVQ(9,4,16)),"i"(SVQ(10,4,32)),"i"(SVQ(11,4,48)):"memory"); }
/* n points through a matrix, 4 numbers each */
static void vpoints(float* d,const float* s,const Mat* m,int n) { register float* x __asm__("$4")=d; register const float* y __asm__("$5")=s; register const Mat* z __asm__("$6")=m;
	__asm__ volatile(".word %0,%1,%2,%3\n"::"i"(LVQ(0,6,0)),"i"(LVQ(1,6,16)),"i"(LVQ(2,6,32)),"i"(LVQ(3,6,48)),"r"(z),"r"(y):"memory");
	while (n--) { __asm__ volatile(".word %2,%3,%4\n"::"r"(x),"r"(y),"i"(LVQ(4,5,0)),"i"(0xF1808080u|4u<<16|0x20u<<8|5u),"i"(SVQ(5,4,0)):"memory"); x+=4; y+=4; } }
/* more of the vector unit's instructions. Q: 4 numbers, S: one number. Registers: 0 to 31 are columns, 32*row more for one number */
#define VADDQ(d,s,t) (0x60008080u|(t)<<16|(s)<<8|(d))
#define VSUBQ(d,s,t) (0x60808080u|(t)<<16|(s)<<8|(d))
#define VDOTQ(d,s,t) (0x64808080u|(t)<<16|(s)<<8|(d))
#define VSCLQ(d,s,t) (0x65008080u|(t)<<16|(s)<<8|(d))
#define VMULS(d,s,t) (0x64000000u|(t)<<16|(s)<<8|(d))
#define VSUBS(d,s,t) (0x60800000u|(t)<<16|(s)<<8|(d))
#define VRSQ(d,s) (0xD0110000u|(s)<<8|(d))
#define VMIDTQ(d) (0xF3838080u|(d))
#define VROTQ(d,s,how) (0xF3A08080u|(how)<<16|(s)<<8|(d)) /* how: place of the cosine, place of the sine *4, 16 for minus sine */
#define VMMULQ(d,a,b) (0xF0008080u|(a)<<16|((b)^0x20)<<8|(d))
/* one bone: its three angles go from pose a to pose b (t), then the three turns and the parent's matrix come together. at: its place on the parent */
static void turnbone(float* r,const float* a,const float* b,const float* t,const float* at,const float* parent) { register float* x __asm__("$4")=r; register const float* y __asm__("$5")=a; register const float* z __asm__("$6")=b; register const float* u __asm__("$7")=t; register const float* v __asm__("$8")=at; register const float* w __asm__("$9")=parent;
	__asm__ volatile(".word %6,%7,%8,%9,%10,%11\n"::"r"(x),"r"(y),"r"(z),"r"(u),"r"(v),"r"(w),"i"(LVQ(28,5,0)),"i"(LVQ(29,6,0)),"i"(LVQ(30,7,0)),"i"(VSUBQ(29,29,28)),"i"(VSCLQ(29,29,30)),"i"(VADDQ(28,28,29)):"memory");
	__asm__ volatile(".word %0,%1,%2,%3,%4,%5,%6,%7,%8,%9,%10\n"::"i"(VMIDTQ(0)),"i"(VROTQ(1,28,0x09)),"i"(VROTQ(2,28,0x16)),"i"(VMIDTQ(4)),"i"(VROTQ(4,60,0x18)),"i"(VROTQ(6,60,0x02)),"i"(VMMULQ(8,0,4)),"i"(VMIDTQ(12)),"i"(VROTQ(12,92,0x04)),"i"(VROTQ(13,92,0x11)),"i"(VMMULQ(16,8,12)):"memory");
	__asm__ volatile(".word %3,%4,%5,%6,%7,%8,%9,%10,%11,%12\n"::"r"(x),"r"(v),"r"(w),"i"(LVQ(19,8,0)),"i"(LVQ(20,9,0)),"i"(LVQ(21,9,16)),"i"(LVQ(22,9,32)),"i"(LVQ(23,9,48)),"i"(VMMULQ(24,16,20)),"i"(SVQ(24,4,0)),"i"(SVQ(25,4,16)),"i"(SVQ(26,4,32)),"i"(SVQ(27,4,48)):"memory"); }
/* cloth: points with 4 numbers, held together by springs. A row of n springs from a to b: both ends are pulled to the wanted distance (c: half of it, a half) */
static void springs(float* a,float* b,int n,int skip,const float* c) { register float* x __asm__("$4")=a; register float* y __asm__("$5")=b; register const float* z __asm__("$6")=c; __asm__ volatile(".word %0\n"::"i"(LVQ(4,6,0)),"r"(z):"memory");
	while (n--) { __asm__ volatile(".word %2,%3,%4,%5,%6,%7,%8,%9,%10,%11,%12,%13\n"::"r"(x),"r"(y),"i"(LVQ(0,4,0)),"i"(LVQ(1,5,0)),"i"(VSUBQ(2,1,0)),"i"(VDOTQ(3,2,2)),"i"(VRSQ(3,3)),"i"(VMULS(3,3,4)),"i"(VSUBS(3,36,3)),"i"(VSCLQ(2,2,3)),"i"(VADDQ(0,0,2)),"i"(VSUBQ(1,1,2)),"i"(SVQ(0,4,0)),"i"(SVQ(1,5,0)):"memory"); x+=skip; y+=skip; } }
/* moves n points on: p, where they were q, c: wind and weight, c+4: how much of the speed stays */
static void swing(float* p,float* q,int n,const float* c) { register float* x __asm__("$4")=p; register float* y __asm__("$5")=q; register const float* z __asm__("$6")=c; __asm__ volatile(".word %0,%1\n"::"i"(LVQ(4,6,0)),"i"(LVQ(5,6,16)),"r"(z):"memory");
	while (n--) { __asm__ volatile(".word %2,%3,%4,%5,%6,%7,%8,%9\n"::"r"(x),"r"(y),"i"(LVQ(0,4,0)),"i"(LVQ(1,5,0)),"i"(VSUBQ(2,0,1)),"i"(VSCLQ(2,2,5)),"i"(SVQ(0,5,0)),"i"(VADDQ(2,2,4)),"i"(VADDQ(0,0,2)),"i"(SVQ(0,4,0)):"memory"); x+=4; y+=4; } }
#define CW 16
#define CH 12
#define CLOTHS 24
static struct { float p[CW*CH][4],q[CW*CH][4]; } cloth[CLOTHS] A16;
static void ident(Mat* m) { memset(m,0,64); m->m[0]=m->m[5]=m->m[10]=m->m[15]=1; }
static void place(Mat* m,float x,float y,float z,float yaw,float s) { ident(m); float a=fsin(yaw)*s,b=fcos(yaw)*s; m->m[0]=b; m->m[2]=-a; m->m[5]=s; m->m[8]=a; m->m[10]=b; m->m[12]=x; m->m[13]=y; m->m[14]=z; }
static void joint(Mat* m,float x,float y,float z,float rx,float rz) { float a=fsin(rx),b=fcos(rx),c=fsin(rz),d=fcos(rz); ident(m); m->m[0]=d; m->m[1]=c; m->m[4]=-c*b; m->m[5]=d*b; m->m[6]=a; m->m[8]=c*a; m->m[9]=-d*a; m->m[10]=b; m->m[12]=x; m->m[13]=y; m->m[14]=z; }

/* ---- lists for the graphics unit ---- */
static u32 list[2][60000] A64; static u32* g; static u8 pool[2][700000] A64; static u8* pp; static u32 calls;
static u32 fbits(float f) { union { float f; u32 u; } v; v.f=f; return v.u>>8; }
#define C(op,v) (*g++=(u32)(op)<<24|((u32)(v)&0xffffff))
#define F(op,f) (*g++=(u32)(op)<<24|fbits(f))
static void* take(u32 n) { void* r=pp; pp+=(n+15)&~15; return r; }
static void mat43(int num,int dat,int at,const Mat* m) { C(num,at); for (int i=0;i<4;i++) for (int j=0;j<3;j++) F(dat,m->m[i*4+j]); }
static void mat44(int num,int dat,const Mat* m) { C(num,0); for (int i=0;i<16;i++) F(dat,m->m[i]); }
static void draw(int prim,u32 type,int n,const void* idx,const void* v) { C(0x12,type); if (idx) { C(0x10,((u32)idx>>8)&0xff0000); C(0x02,(u32)idx); } if (v) { C(0x10,((u32)v>>8)&0xff0000); C(0x01,(u32)v); } C(0x04,prim<<16|n); calls++; }
enum { TRI=3, STRIP=4, FAN=5, SPR=6 };
#define TC16 2u
#define TCF 3u
#define COL 0x1Cu
#define N8 0x20u
#define P16 0x100u
#define PF 0x180u
#define IX 0x1000u
#define THR 0x800000u
typedef struct { s16 u,v; u32 c; s16 x,y,z,p; } V2; /* on the screen */
typedef struct { s16 u,v; u32 c; s8 n[4]; s16 x,y,z,p; } VN; typedef struct { float u,v; u32 c; float x,y,z; } VF; typedef struct { u8 w[4]; s16 u,v; u32 c; s8 n[4]; s16 x,y,z,p; } VW;
static u8* vram; static int page_;
static void target(u32 off,int w,int h,int stride) { C(0x9C,off); C(0x9D,stride); C(0xD2,3); C(0xD4,0); C(0xD5,(h-1)<<10|(w-1)); C(0x15,0); C(0x16,(h-1)<<10|(w-1)); F(0x42,w*.5f); F(0x43,h*-.5f); F(0x44,32767.f); F(0x45,2048.f); F(0x46,2048.f); F(0x47,32767.f); C(0x4C,(2048-w/2)<<4); C(0x4D,(2048-h/2)<<4); }
static void clear(u32 c,int w,int h,int what) { V2* v=take(2*sizeof(V2)); v[0]=(V2){0,0,c,0,0,-1,0}; v[1]=(V2){0,0,c,(s16)w,(s16)h,-1,0}; C(0xD3,what); draw(SPR,TC16|COL|P16|THR,2,0,v); C(0xD3,0); }
static void texture(const void* p,int fmt,int lw,int lh,int stride,int swz) { C(0xA0,(u32)p); C(0xA8,((u32)p>>8)&0xff0000|stride); C(0xB8,lh<<8|lw); C(0xC3,fmt); C(0xC2,swz); C(0xCB,0); C(0x1E,1); }
/* the same with smaller copies of the picture behind it, for things far away. bits: how many each point has */
static void levels(const u8* p,int fmt,int bits,int lw,int n,int swz) { for (int l=0;l<n;l++) { int w=1<<(lw-l); C(0xA0+l,(u32)p); C(0xA8+l,((u32)p>>8)&0xff0000|w); C(0xB8+l,(lw-l)<<8|(lw-l)); p+=w*w*bits/8; } C(0xC3,fmt); C(0xC2,(n-1)<<16|swz); C(0xC8,0); C(0xC6,0x107); C(0xCB,0); C(0x1E,1); }
static void palette(const void* p,int n) { C(0xB0,(u32)p); C(0xB1,((u32)p>>8)&0xff0000); C(0xC5,0xff03); C(0xC4,n/8); }

/* ---- pictures, unswizzled ones go through swz() ---- */
static u8 grass[512*512*3/2] A64, skin[128*128] A64; static u32 pdust[256] A64, pgrass[256] A64, pbark[256] A64, pskin[256] A64, pfire[256] A64; static u16 leaf[256*256*3/2] A64; static u8 fire[256*256] A64; static u16 sky[512*256] A64; static u8 dust[32*32] A64;
static u8 scratch[512*512]; static void swz(u8* d,const u8* s,int w,int h) { for (int y=0;y<h;y+=8) for (int x=0;x<w;x+=16) for (int j=0;j<8;j++) { memcpy(d,s+(y+j)*w+x,16); d+=16; } }
static u32 rgb(int r,int g_,int b) { return 0xff000000u|b<<16|g_<<8|r; }
static u8 packed[8][20000], fresh[8][128*128] A64; static u32 plen[8];
/* a simple packer of the kind games use: a flag byte, then 8 items, each one byte or (distance,length) */
static u32 pack(u8* d,const u8* s,int n) { int i=0; u8* o=d; while (i<n) { u8* fl=o++; *fl=0; for (int b=0;b<8&&i<n;b++) { int bl=0,bd=0; for (int k=1;k<=64&&k<=i;k++) { int l=0; while (l<18&&i+l<n&&s[i+l]==s[i-k+l]) l++; if (l>bl) { bl=l; bd=k; } } int k=128; if (k<=i) { int l=0; while (l<18&&i+l<n&&s[i+l]==s[i-k+l]) l++; if (l>bl) { bl=l; bd=k; } } if (bl>2) { *fl|=1<<b; *o++=bd; *o++=bl; i+=bl; } else *o++=s[i++]; } } return o-d; }
static void unpack(u8* d,const u8* s,int n) { u8* e=d+n; while (d<e) { u32 fl=*s++; for (int b=0;b<8&&d<e;b++,fl>>=1) { if (fl&1) { const u8* q=d-*s++; int l=*s++; do *d++=*q++; while (--l); } else *d++=*s++; } } }
static void pictures(void) {
	for (int i=0;i<1024;i++) sint[i]=msin(i*(1/1024.f));
	for (int y=0;y<512;y++) for (int x=0;x<512;x++) scratch[y*512+x]=(u8)(noise(x*.0625f,y*.0625f,32)*100+noise(x*.25f,y*.25f,128)*70+noise(x*.5f,y*.5f,256)*30+hash(x,y)*50);
	{ u8* o=grass; for (int w=512;;w/=2) { swz(o,scratch,w,w); o+=w*w; if (w==16) break; for (int y=0;y<w/2;y++) for (int x=0;x<w/2;x++) { const u8* q=scratch+y*2*w+x*2; int m=(q[0]+q[1]+q[w]+q[w+1]+2)/4; scratch[y*(w/2)+x]=(u8)m; } } }
	for (int y=0;y<128;y++) for (int x=0;x<128;x++) scratch[y*128+x]=(u8)(((x>>4^y>>4)&1)*40+noise(x*.125f,y*.125f,16)*100+noise(x*.5f,y*.5f,64)*50+40); swz(skin,scratch,128,128);
	for (int i=0;i<256;i++) { pgrass[i]=rgb(30+i/3,60+i*5/8,20+i/5); pbark[i]=rgb(60+i/2,45+i/3,30+i/5); pdust[i]=rgb(i/2,i*3/4,i); pskin[i]=rgb(130+i/3,120+i/3,110+i/3); int a=i; pfire[i]=(u32)a<<24|(u32)(i>200?(i-200)*4:0)<<16|(u32)(i>90?(i-90)*3/2:0)<<8|(i>85?255:i*3); }
	{ u16* o=leaf; for (int k=1;k<=8;k*=2) for (int j=0;j<256;j+=k) for (int i=0;i<256;i+=k) { float x=i*.5f,y=j*.5f; float w=((j>>1)&31)/31.f*(24+y*.28f)*.5f+4; float d=x-64; if (d<0) d=-d; float n=noise(x*.25f,y*.25f,32)*.6f+noise(x,y,128)*.4f; int on=d<w-n*9&&y>3; *o++=(u16)((on?15:0)<<12|(int)(2+n*3)<<8|(int)(6+n*8)<<4|(int)(2+n*4)); } }
	for (int j=0;j<256;j++) for (int i=0;i<256;i++) { float x=i*.5f,y=j*.5f; float d=(x-64)*(x-64)/3000.f+(y<100?(100-y)/110.f:(y-100)/30.f); float v=(1-d)*(0.4f+noise(x*.125f,y*.125f,16)*.7f+noise(x*.5f,y*.5f,64)*.3f); fire[j*256+i]=(u8)(v<=0?0:v>1?255:v*255); }
	for (int j=0;j<256;j++) for (int i=0;i<512;i++) { float x=i*.5f,y=j*.5f; float n=noise(x*.0625f,y*.0625f,16)*.55f+noise(x*.125f,y*.125f,32)*.3f+noise(x*.5f,y*.5f,128)*.15f; n=n>.5f?(n-.5f)*2.2f:0; int r=(int)(8+y/12+n*14),gg=(int)(20+y/6+n*20),b=(int)(26+y/25); if (r>31) r=31; if (gg>63) gg=63; if (b>31) b=31; sky[j*512+i]=(u16)(b<<11|gg<<5|r); }
	for (int y=0;y<32;y++) for (int x=0;x<32;x++) { float d=root((x-15.5f)*(x-15.5f)+(y-15.5f)*(y-15.5f))/15.5f; dust[y*32+x]=d<1?(u8)((1-d)*230):0; }
	for (int k=0;k<8;k++) { for (int y=0;y<128;y++) for (int x=0;x<128;x++) { int r=(x+k*8)/16+(y/16)*3; scratch[y*128+x]=(u8)((r*37+k*20)&0xe0|(int)(noise(x*.125f,y*.125f,16)*12)); } plen[k]=pack(packed[k],scratch,128*128); }
}

/* ---- landscape ---- */
#define N 128
#define HALF (N/2)
#define TREES 1400
static float hills[N+1][N+1]; static VN land[N/8*(N/8)][81] A64; static u16 lidx[8*20] A64; static int lcount;
static float height(float x,float z) { x+=HALF; z+=HALF; if (x<0) x=0; if (z<0) z=0; if (x>N-.1f) x=N-.1f; if (z>N-.1f) z=N-.1f; int i=(int)x,j=(int)z; float a=x-i,b=z-j; return (hills[j][i]*(1-a)+hills[j][i+1]*a)*(1-b)+(hills[j+1][i]*(1-a)+hills[j+1][i+1]*a)*b; }
static struct { float x,y,z,s; } trees[TREES]; static u32 treelist[TREES][36] A64;
static void landscape(void) {
	for (int z=0;z<=N;z++) for (int x=0;x<=N;x++) { float dx=x-HALF,dz=z-HALF,r=root(dx*dx+dz*dz); hills[z][x]=noise(x*.125f,z*.125f,64)*5+noise(x*.5f,z*.5f,64)*.7f+(r>30?(r-30)*(.12f+noise(x*.0625f,z*.0625f,64)*.45f):0)-2.2f; }
	/* every field of 8 by 8 has its own points, side by side in memory */
	for (int c=0;c<N/8*(N/8);c++) for (int j=0;j<=8;j++) for (int i=0;i<=8;i++) { int x=c%(N/8)*8+i,z=c/(N/8)*8+j; VN* v=&land[c][j*9+i]; float a=hills[z][x?x-1:0]-hills[z][x<N?x+1:N],b=hills[z?z-1:0][x]-hills[z<N?z+1:N][x],l=126/root(a*a+b*b+4); int k=210+(int)(noise(x*.25f,z*.25f,64)*45);
		*v=(VN){(s16)(u16)(i*4096),(s16)(u16)(j*4096),rgb(k,k,k-20),{(s8)(a*l),(s8)(2*l),(s8)(b*l),0},(s16)((x-HALF)*256),(s16)(hills[z][x]*256),(s16)((z-HALF)*256),0}; }
	u16* o=lidx; for (int r=0;r<8;r++) for (int x=0;x<=8;x++) { int i=r*9+x; if (x==0&&r) *o++=(u16)i; *o++=(u16)i; *o++=(u16)(i+9); if (x==8) *o++=(u16)(i+9); } lcount=o-lidx;
	for (int i=0;i<TREES;i++) { do { trees[i].x=rn()*108-54; trees[i].z=rn()*108-54; trees[i].y=height(trees[i].x,trees[i].z); } while (trees[i].y<-.2f); trees[i].s=.8f+rn()*.8f; } }

/* ---- models ---- */
static VN tree[18]; static int treen; static VW man[4*4*8*6]; static int mann; static VN ball[2][6*8*6]; static int balln[2];
static void put(VN* v,float x,float y,float z,float nx,float ny,float nz,float u,float w,u32 c) { float l=126/root(nx*nx+ny*ny+nz*nz+.0001f); *v=(VN){(s16)(u*32767),(s16)(w*32767),c,{(s8)(nx*l),(s8)(ny*l),(s8)(nz*l),0},(s16)(x*8192),(s16)(y*8192),(s16)(z*8192),0}; }
/* one limb: a tube of 5 rings with 8 sides, the rings near its end follow the next bone partly */
static void limb(int bone,int next,float x,float y,float r,float len) { for (int k=0;k<4;k++) for (int s=0;s<8;s++) { static const u8 q[6][2]={{0,0},{0,1},{1,0},{1,0},{0,1},{1,1}}; for (int t=0;t<6;t++) { int ks=k+q[t][0],ss=s+q[t][1]; float a=ss*.125f,f=ks*.25f,rr=r*(1-.35f*f)*(ks==0||ks==4?.8f:1); VW* v=&man[mann++]; memset(v,0,sizeof *v); int w=ks==4?96:ks==3?40:0; if (next<0) w=0; v->w[bone]=(u8)(128-w); if (next>=0) v->w[next]=(u8)w; v->u=(s16)(ss*4096); v->v=(s16)(f*16000); v->c=0xffffffff; v->n[0]=(s8)(msin(a>=1?a-1:a)*120); v->n[2]=(s8)(msin(a+.25f>=1?a-.75f:a+.25f)*120); v->x=(s16)((x+rr*v->n[0]/120.f)*8192); v->y=(s16)((y+len*f)*8192); v->z=(s16)(rr*v->n[2]/120.f*8192); } } }
static void models(void) {
	for (int k=0;k<3;k++) { float a=k/6.f,c=msin(a+.25f),s=msin(a),n=.55f; VN* v=&tree[treen]; put(v,-c*n,.25f,-s*n,-s,.4f,c,0,1,0xffffffff); put(v+1,c*n,.25f,s*n,-s,.4f,c,1,1,0xffffffff); put(v+2,-c*n,2.f,-s*n,-s,.4f,c,0,0,0xffffffff); v[3]=v[2]; v[4]=v[1]; put(v+5,c*n,2.f,s*n,-s,.4f,c,1,0,0xffffffff); treen+=6; }
	limb(0,1,0,0,.26f,.8f); limb(1,-1,0,.85f,.17f,.35f); int split=mann; limb(0,1,.34f,.02f,.1f,.7f); limb(2,3,.12f,-.45f,.12f,.45f); (void)split;
	/* balls: a fine one, and a plain one for far away */
	for (int d=0;d<2;d++) for (int y=0;y<(d?4:6);y++) for (int x=0;x<(d?6:8);x++) { float su=d?1/6.f:.125f,sv=d?.25f:1/6.f; static const u8 q[6][2]={{0,0},{0,1},{1,0},{1,0},{0,1},{1,1}}; for (int t=0;t<6;t++) { float a=(x+q[t][1])*su,b=(y+q[t][0])*sv*.5f; if (a>=1) a-=1; float r=msin(b),h=msin(b+.25f),px=r*msin(a),pz=r*msin(a+.25f>=1?a-.75f:a+.25f); put(&ball[d][balln[d]++],px,h,pz,px,h,pz,(x+q[t][1])*su,(y+q[t][0])*sv,0xffffffff); } } }

/* a tree never moves, so its matrix and its three draws lie ready in a small list of its own, which the big list calls */
static void treelists(void) { u32* keep=g; for (int i=0;i<TREES;i++) { g=treelist[i]; static Mat m; place(&m,trees[i].x,trees[i].y-.3f,trees[i].z,i*.13f,trees[i].s*4); mat43(0x3A,0x3B,0,&m); for (int k=0;k<treen;k+=6) { C(0x55,0xffffff-(k+(i&3)*8)*0x010101); C(0x10,((u32)tree>>8)&0xff0000); C(0x01,(u32)(tree+k)); C(0x04,TRI<<16|6); } C(0x0B,0); } g=keep; }

/* ---- the scene ---- */
static Mat view, proj, vp; static float ex,ey,ez,yaw; static u32 step; static u32 clearc=0xffe0c0a0;
static void camera(float x,float y,float z,float ya,float pi) { ex=x; ey=y; ez=z; yaw=ya; float a=fsin(ya),b=fcos(ya),c=fsin(pi),d=fcos(pi); ident(&view); view.m[0]=b; view.m[4]=0; view.m[8]=-a; view.m[1]=a*c; view.m[5]=d; view.m[9]=b*c; view.m[2]=a*d; view.m[6]=-c; view.m[10]=b*d;
	for (int i=0;i<3;i++) view.m[12+i]=-(x*view.m[i]+y*view.m[4+i]+z*view.m[8+i]); memset(&proj,0,64); float nn=.3f,ff=150; proj.m[0]=1.1f; proj.m[5]=1.95f; proj.m[10]=-(ff+nn)/(ff-nn); proj.m[11]=-1; proj.m[14]=-2*ff*nn/(ff-nn); vmul4(&vp,&view,&proj); mat43(0x3C,0x3D,0,&view); mat44(0x3E,0x3F,&proj); }
static void begin3d(void) { C(0x23,1); C(0xDE,5); C(0xE7,0); C(0x1C,1); C(0x1D,0); C(0x50,1); C(0x1F,1); F(0xCD,96.f); F(0xCE,1/78.f); C(0xCF,0xd8c8b0); C(0x17,1); C(0x18,1); C(0x19,1); C(0x5E,0); C(0x5F,0); C(0x60,0); F(0x63,.5f); F(0x64,.8f); F(0x65,.3f); F(0x66,-.7f); F(0x67,.3f); F(0x68,-.4f);
	C(0x8F,0); C(0x90,0xd0e8ff); C(0x91,0); C(0x92,0); C(0x93,0x604030); C(0x94,0); C(0x5C,0x605850); C(0x5D,255); C(0x53,3); C(0x54,0); C(0x55,0xffffff); C(0x56,0xffffff); C(0x57,0); C(0x58,255); C(0x21,0); C(0x22,0); C(0xC6,0x101); C(0xC7,0); C(0xC0,0); C(0xC9,0x100); F(0x4A,0); F(0x4B,0); }
static void skybox(void) { V2* v=take(2*sizeof(V2)); int s=(int)(yaw*1024)&1023; C(0x17,0); C(0x1F,0); C(0x23,0); C(0xE7,1); texture(sky,0,9,8,512,0); C(0xC6,0x101); C(0xC7,0x100); v[0]=(V2){(s16)(-s+1024),0,-1,0,0,0,0}; v[1]=(V2){(s16)(-s+1024+480),255,-1,480,210,0,0}; draw(SPR,TC16|COL|P16|THR,2,0,v); C(0xE7,0); C(0x23,1); C(0x1F,1); C(0x17,1); }
static int seen(float x,float y,float z,float r) { static float p[4] A16,q[4] A16; p[0]=x; p[1]=y; p[2]=z; p[3]=1; vpoints(q,p,&vp,1); return q[3]>-r&&q[0]<q[3]+r*1.5f&&q[0]>-q[3]-r*1.5f; }
static u8 near_[N/8*(N/8)];
static void drawland(void) { static Mat m; ident(&m); m.m[0]=m.m[5]=m.m[10]=128; mat43(0x3A,0x3B,0,&m); levels(grass,5,8,9,6,1); palette(pgrass,256); F(0x48,2); F(0x49,2); for (int c=0;c<N/8*(N/8);c++) { float x=(c%(N/8))*8-HALF+4,z=(c/(N/8))*8-HALF+4; if (!seen(x,hills[c/(N/8)*8+4][c%(N/8)*8+4],z,7.5f)) { near_[c]=0; continue; } near_[c]=1; draw(STRIP,TC16|COL|N8|P16|IX,lcount,lidx,land[c]); } F(0x48,1); F(0x49,1); C(0xC6,0x101); }
/* ---- shadows: everything is drawn once more as the sun sees it into a picture of 256 by 256, and that picture is laid over the ground with the graphics unit's texture matrix ---- */
#define SHADOW 0x160000
static float sx_,sz_; static Mat sun, sunp; static u32 actors[2][2][12000] A64; static int hasactors;
static void sunview(float x,float z,float r) { static const float d[3]={.5f,.8f,.3f}; sx_=x; sz_=z; float l=root(.25f+.09f),a=.5f/l,b=.3f/l,h=.8f/root(.98f),v=l/root(.98f); (void)d; ident(&sun); /* right (b,0,-a), up, towards the sun */
	sun.m[0]=b; sun.m[4]=0; sun.m[8]=-a; sun.m[1]=-a*h; sun.m[5]=v; sun.m[9]=-b*h; sun.m[2]=a*v; sun.m[6]=h; sun.m[10]=b*v; float y=height(x,z); for (int i=0;i<3;i++) sun.m[12+i]=-(x*sun.m[i]+y*sun.m[4+i]+z*sun.m[8+i]); sun.m[14]-=60; memset(&sunp,0,64); sunp.m[0]=sunp.m[5]=1/r; sunp.m[10]=-2/150.f; sunp.m[14]=-1; sunp.m[15]=1; }
static void shadows(u32 fb,int trees_,float r) { target(SHADOW,256,256,256); clear(0xffffffff,256,256,0x301) /* only the colors: the depths still belong to the big picture */; C(0xD4,2<<10|2); C(0xD5,253<<10|253); mat43(0x3C,0x3D,0,&sun); mat44(0x3E,0x3F,&sunp); C(0x23,0); C(0xE7,1); C(0x1F,0); C(0x18,0); C(0x5C,0x808080); C(0x1D,0);
	levels((u8*)leaf,2,16,8,4,0); C(0x22,1); C(0xDB,0xff8006); C(0xC7,0x101); C(0x12,TC16|COL|N8|P16); for (int i=0;i<trees_;i++) { float x=trees[i].x-sx_,z=trees[i].z-sz_; if (x*x+z*z>r*r*2) continue; C(0x10,((u32)treelist[i]>>8)&0xff0000); C(0x0A,(u32)treelist[i]); calls+=3; } C(0x22,0); C(0x55,0xffffff);
	if (hasactors) { C(0x1E,0); C(0x10,((u32)actors[page_][0]>>8)&0xff0000); C(0x0A,(u32)actors[page_][0]); C(0x1E,1); }
	target(fb,480,272,512); C(0x23,1); C(0xE7,0); C(0x1F,1); C(0x18,1); C(0x5C,0x605850); C(0xC7,0); C(0xC6,0x101); C(0x55,0xffffff); C(0x56,0xffffff); C(0x53,3); mat43(0x3C,0x3D,0,&view); mat44(0x3E,0x3F,&proj); }
static void shade(void) { static Mat m,t,u; ident(&m); m.m[0]=m.m[5]=m.m[10]=128; vmul4(&t,&m,&sun); vmul4(&u,&t,&sunp); for (int i=0;i<4;i++) { u.m[i*4]=u.m[i*4]*.5f+(i==3)*.5f; u.m[i*4+1]=u.m[i*4+1]*-.5f+(i==3)*.5f; u.m[i*4+2]=i==3; }
	mat43(0x3A,0x3B,0,&m); mat43(0x40,0x41,0,&u); C(0xC0,1); C(0xC9,3); C(0x17,0); C(0x1F,0); C(0x21,1); C(0xDF,0x0A); C(0xE0,0); C(0xE7,1); C(0xDE,5); texture((u8*)0x04000000+SHADOW,3,8,8,256,0); C(0xC7,0x101); C(0xC6,0x101);
	for (int c=0;c<N/8*(N/8);c++) if (near_[c]) draw(STRIP,TC16|COL|N8|P16|IX,lcount,lidx,land[c]); C(0xC0,0); C(0xC9,0x100); C(0x17,1); C(0x1F,1); C(0x21,0); C(0xE7,0); C(0xC7,0); }
/* the figures or balls of this picture go into a list of their own, drawn twice */
static u32* mainlist; static void open_(int k) { mainlist=g; g=actors[page_][k]; } static void close_(void) { C(0x0B,0); g=mainlist; } static void showactors(int k) { C(0x10,((u32)actors[page_][k]>>8)&0xff0000); C(0x0A,(u32)actors[page_][k]); }
static void drawtrees(int n) { levels((u8*)leaf,2,16,8,4,0); C(0x22,1); C(0xDB,0xff8006); C(0xC7,0x101); C(0x12,TC16|COL|N8|P16); for (int i=0;i<n;i++) { if (!seen(trees[i].x,trees[i].y+2,trees[i].z,3)) continue; C(0x10,((u32)treelist[i]>>8)&0xff0000); C(0x0A,(u32)treelist[i]); calls+=3; } C(0x55,0xffffff); C(0x22,0); C(0xC7,0); C(0xC6,0x101); }
static void water(void) { int n=48; VF* v=take(n*(n*2+2)*sizeof(VF)); VF* o=v; float t=step*.01f; static Mat m; ident(&m); mat43(0x3A,0x3B,0,&m); C(0x17,0); C(0x21,1); C(0xDF,0x32); levels(grass,5,8,9,6,1); u32* p=take(1024); for (int i=0;i<256;i++) p[i]=0x90000000u|(u32)(150+i/4)<<16|(u32)(90+i/3)<<8|(u32)(40+i/4); palette(p,256);
	for (int z=0;z<n;z++) { for (int x=0;x<=n;x++) for (int k=0;k<2;k++) { float px=x*2.f-n,pz=(z+k)*2.f-n; *o++=(VF){px*.1f+t*.1f,pz*.1f+t*.07f,0xffffffff,px,-.55f+.12f*fsin(px*.11f+t)+.1f*fcos(pz*.13f+t*.7f),pz}; } draw(STRIP,TCF|COL|PF,2*n+2,0,o-2*n-2); } C(0x21,0); C(0x17,1); C(0xC6,0x101); palette(pgrass,256); }
typedef struct { float x,z,vx,vz,ph,h; int team; } Man; static Man men[MEN];
static void figure(Man* a,int from,int to) { static Mat w,b[8],f[8]; float y=height(a->x,a->z),s=fsin(a->ph),c=fcos(a->ph); place(&w,a->x,y+1.f,a->z,a->h,1.1f); u32 col=a->team?0xffa0a0ff:0xffffb0a0; (void)col;
	C(0x55,a->team?0x9090ff:0xffa090); C(0x56,a->team?0x9090ff:0xffa090); C(0x53,0); mat43(0x3A,0x3B,0,&w);
	for (int side=from;side<to;side++) { float q=side?-1:1; joint(&b[0],0,0,0,.02f*s,.01f*c*q); joint(&b[1],0,.0f,0,.04f*c,.03f*s); vmul4(&f[0],&b[0],&b[0]); vmul4(&f[1],&b[1],&f[0]); joint(&b[2],0,-.4f,0,.09f*s*q+.5f,.01f); vmul4(&f[2],&b[2],&f[0]); joint(&b[3],0,0,.05f,.06f*c*q,0); vmul4(&f[3],&b[3],&f[2]); if (side) for (int i=0;i<4;i++) for (int k=0;k<4;k++) f[i].m[k*4]=-f[i].m[k*4];
		for (int i=0;i<4;i++) { f[i].m[0]*=4; f[i].m[1]*=4; f[i].m[2]*=4; f[i].m[4]*=4; f[i].m[5]*=4; f[i].m[6]*=4; f[i].m[8]*=4; f[i].m[9]*=4; f[i].m[10]*=4; mat43(0x2A,0x2B,i*12,&f[i]); } draw(TRI,TC16|COL|N8|P16|0x200u|3u<<14,mann,0,man); } C(0x53,3); C(0x55,0xffffff); C(0x56,0xffffff); }
static void movemen(int n) { for (int i=0;i<n;i++) { Man* a=&men[i]; float fx=-a->x*.0006f,fz=-(a->z+4)*.0006f; for (int j=0;j<n;j++) if (j!=i) { float dx=a->x-men[j].x,dz=a->z-men[j].z,d=dx*dx+dz*dz; if (d<2.2f&&d>.0001f) { d=(1.5f-root(d))*.02f; fx+=dx*d; fz+=dz*d; } else if (men[j].team!=a->team&&d<60) { d=.0012f/(1+d); fx-=dx*d; fz-=dz*d; } } a->vx=(a->vx+fx)*.96f; a->vz=(a->vz+fz)*.96f; a->x+=a->vx; a->z+=a->vz; float sp=root(a->vx*a->vx+a->vz*a->vz); a->ph+=sp*.35f+.004f; if (sp>.002f) { float t=a->vx/(sp+.0001f); a->h+=((a->vz<0?.5f-t*.25f:t*.25f)-a->h)*.05f; } } }
static struct { float x,y,z,vx,vy,vz; int t; } dustp[2400];
static void particles(int n) { C(0x17,0); C(0x21,1); C(0xE7,1); C(0xDF,0xA2); C(0xE1,0xffffff); texture(dust,5,5,5,32,0); static Mat m; ident(&m); mat43(0x3A,0x3B,0,&m); float rx=view.m[0]*.16f,rz=view.m[8]*.16f; for (int i=0;i<n;i+=12) { VF* v=take(12*6*sizeof(VF)); VF* o=v; for (int k=i;k<i+12;k++) { if (--dustp[k].t<0) { float a=rn(); dustp[k].x=fsin(k*.01f)*(k&1?6:11); dustp[k].z=fcos(k*.01f)*(k&1?6:11)-4; dustp[k].y=height(dustp[k].x,dustp[k].z)+.2f; dustp[k].vx=fsin(a)*.05f; dustp[k].vz=fcos(a)*.05f; dustp[k].vy=.08f+rn()*.1f; dustp[k].t=30+(rnd()&63); } dustp[k].vy-=.0028f; float x=dustp[k].x+=dustp[k].vx,y=dustp[k].y+=dustp[k].vy,z=dustp[k].z+=dustp[k].vz; u32 c=0xff000000u|(u32)(dustp[k].t)<<17|(u32)(60+dustp[k].t)<<8|200; VF q[4]={{0,0,c,x-rx,y+.16f,z-rz},{1,0,c,x+rx,y+.16f,z+rz},{0,1,c,x-rx,y-.16f,z-rz},{1,1,c,x+rx,y-.16f,z+rz}}; *o++=q[0]; *o++=q[1]; *o++=q[2]; *o++=q[2]; *o++=q[1]; *o++=q[3]; } palette((i/12&3)?pfire:pdust,256); draw(TRI,TCF|COL|PF,72,0,v); } C(0xE7,0); C(0x21,0); C(0x17,1); }
static void fires(int n) { C(0x17,0); C(0x21,1); C(0xDF,0x32); C(0xE7,1); texture(fire,5,8,8,256,0); for (int i=0;i<n;i++) { float a=i/(float)n+step*.0003f,x=fsin(a)*(6+(i&3)*4),z=fcos(a)*(6+(i&3)*4)-4,y=height(x,z); u32* p=take(1024); int up=((step+i*7)>>1)&15; for (int k=0;k<256;k++) p[k]=k<16?0:pfire[k+up>255?255:k+up]; palette(p,256); VF* v=take(4*sizeof(VF)); float rx=view.m[0]*2.2f,rz=view.m[8]*2.2f,h=4+fsin(step*.02f+i*.3f); v[0]=(VF){0,0,-1,x-rx,y+h,z-rz}; v[1]=(VF){1,0,-1,x+rx,y+h,z+rz}; v[2]=(VF){0,1,-1,x-rx,y-.4f,z-rz}; v[3]=(VF){1,1,-1,x+rx,y-.4f,z+rz}; draw(STRIP,TCF|COL|PF,4,0,v); } C(0xE7,0); C(0x21,0); C(0x17,1); }
/* the picture so far, made small and laid over itself: glow */
static void glow(u32 fb) { u32 small=0x160000; C(0x17,0); C(0x1F,0); C(0x23,0); C(0xE7,1); C(0xC7,0x101); C(0xC6,0x101); for (int pass=0;pass<4;pass++) { int sw=pass==0?480:240>>(pass-1),sh=pass==0?272:136>>(pass-1); target(small+pass*0x24000,240>>pass,136>>pass,256); texture((u8*)0x04000000+(pass==0?fb:small+(pass-1)*0x24000),3,pass==0?9:8,pass==0?9:8,pass==0?512:256,0); V2* v=take(2*sizeof(V2)); v[0]=(V2){0,0,-1,0,0,0,0}; v[1]=(V2){(s16)sw,(s16)sh,-1,(s16)(240>>pass),(s16)(136>>pass),0,0}; draw(SPR,TC16|COL|P16|THR,2,0,v); }
	target(fb,480,272,512); C(0x21,1); C(0xDF,0xAA); C(0xE0,0x202020); C(0xE1,0xe0e0e0); for (int pass=1;pass<4;pass++) { texture((u8*)0x04000000+small+pass*0x24000,3,8,8,256,0); for (int x=0;x<480;x+=32) { V2* v=take(2*sizeof(V2)); int w=240>>pass,h=136>>pass; v[0]=(V2){(s16)(x*w/480),0,-1,(s16)x,0,0,0}; v[1]=(V2){(s16)((x+32)*w/480),(s16)h,-1,(s16)(x+32),272,0,0}; draw(SPR,TC16|COL|P16|THR,2,0,v); } } C(0x21,0); C(0xE7,0); C(0x23,1); C(0x1F,1); C(0x17,1); C(0xC7,0); }

/* ---- what a game thinks about: small programs for its actors, ways over a grid, bones between two poses, unpacking ---- */
enum { PUSH,LOAD,STORE,ADD,SUB,MUL,AND,LESS,JZ,JMP,NEAR,TURN,END };
static const s16 brain[]={PUSH,0,STORE,0, /*4*/LOAD,0,PUSH,12,LESS,JZ,44, LOAD,0,NEAR,STORE,1,LOAD,1,LOAD,2,LESS,JZ,28,LOAD,1,STORE,2,TURN, /*28*/LOAD,3,LOAD,1,ADD,PUSH,1023,AND,STORE,3,LOAD,0,PUSH,1,ADD,STORE,0, /*42*/JMP,4, /*44*/LOAD,3,PUSH,3,MUL,PUSH,4095,AND,STORE,3,END};
typedef struct { s32 v[8]; s32 x,z,dir,pad; } Actor; static Actor act[96]; static u32 thought;
static void think(Actor* a) { s32 st[16]; s32* p=st; const s16* pc=brain; a->v[2]=1<<20; for (;;) { thought++; switch (*pc++) {
	case PUSH: *p++=*pc++; break; case LOAD: *p++=a->v[*pc++]; break; case STORE: a->v[*pc++]=*--p; break; case ADD: p--; p[-1]+=p[0]; break; case SUB: p--; p[-1]-=p[0]; break; case MUL: p--; p[-1]*=p[0]; break; case AND: p--; p[-1]&=p[0]; break; case LESS: p--; p[-1]=p[-1]<p[0]; break;
	case JZ: if (!*--p) pc=brain+*pc; else pc++; break; case JMP: pc=brain+*pc; break; case NEAR: { Actor* b=&act[(a-act+1+p[-1]*7)%96]; s32 dx=a->x-b->x,dz=a->z-b->z; p[-1]=(dx*dx+dz*dz)>>8; } break; case TURN: a->dir+=(a->v[0]*37+a->v[1])&15; break; case END: a->x+=((a->dir>>3)&15)-7; a->z+=((a->dir>>5)&15)-7; a->x&=4095; a->z&=4095; return; } } }
static u16 way[64*64]; static u16 q_[64*64]; static u8 wall[64*64];
static void ways(int from) { memset(way,0xff,sizeof way); int h=0,t=0; q_[t++]=from; way[from]=0; while (h<t) { int c=q_[h++]; u16 n=way[c]+1; static const s8 d[4]={1,-1,64,-64}; for (int k=0;k<4;k++) { int e=c+d[k]; if (wall[e]||way[e]<=n) continue; way[e]=n; q_[t++]=e; } } }
typedef struct { float x,y,z,w; } Q; static Q pose[8][32]; static Mat bone[32], world[32];
static void skeleton(int k,float t) { const Q* a=pose[k&7]; const Q* b=pose[(k+1)&7]; for (int i=0;i<32;i++) { float d=a[i].x*b[i].x+a[i].y*b[i].y+a[i].z*b[i].z+a[i].w*b[i].w,u=d<0?-t:t,s=1-t; float x=a[i].x*s+b[i].x*u,y=a[i].y*s+b[i].y*u,z=a[i].z*s+b[i].z*u,w=a[i].w*s+b[i].w*u; d=1/root(x*x+y*y+z*z+w*w); x*=d; y*=d; z*=d; w*=d; float* m=bone[i].m; m[0]=1-2*(y*y+z*z); m[1]=2*(x*y+w*z); m[2]=2*(x*z-w*y); m[4]=2*(x*y-w*z); m[5]=1-2*(x*x+z*z); m[6]=2*(y*z+w*x); m[8]=2*(x*z+w*y); m[9]=2*(y*z-w*x); m[10]=1-2*(x*x+y*y); m[3]=m[7]=m[11]=0; m[12]=0; m[13]=.2f; m[14]=0; m[15]=1; if (i) vmul4(&world[i],&bone[i],&world[(i-1)/2]); else world[0]=bone[0]; } }
static float angles[8][32][4] A16, hang[4] A16={0,.2f,0,1}; static Mat still, turned[32];
static void turnings(int n) { for (int k=0;k<n;k++) { static float t[4] A16; t[0]=((step+k*5)&31)*(1/32.f); for (int i=0;i<32;i++) turnbone(turned[i].m,angles[k&7][i],angles[(k+1)&7][i],t,hang,i?turned[(i-1)/2].m:still.m); } }
static void minds(void) { ident(&still); for (int k=0;k<8;k++) for (int i=0;i<32;i++) for (int j=0;j<3;j++) angles[k][i][j]=rn()*1.2f-.6f; for (int i=0;i<96;i++) { act[i].x=rnd()&4095; act[i].z=rnd()&4095; act[i].dir=rnd(); } for (int i=0;i<64*64;i++) wall[i]=(i&63)==0||(i&63)==63||i<64||i>=63*64||hash(i,3)<.28f; for (int k=0;k<8;k++) for (int i=0;i<32;i++) { float x=rn()-.5f,y=rn()-.5f,z=rn()-.5f,w=rn()+.3f,d=1/root(x*x+y*y+z*z+w*w); pose[k][i]=(Q){x*d,y*d,z*d,w*d}; } }
static u8 room[4][128*128];
static void work(int actors,int fields,int bones,int packs) { for (int i=0;i<actors;i++) think(&act[(step+i)%96]); for (int i=0;i<fields;i++) ways(65*20+((step+i*9)&31)+64*((i*5)&15)); for (int i=0;i<bones;i++) skeleton(i,((step+i*5)&31)*(1/32.f)); for (int i=0;i<packs;i++) unpack(room[i&3],packed[(step+i)&7],128*128); }
static void clothstart(void) { for (int i=0;i<CLOTHS;i++) for (int k=0;k<CW*CH;k++) { float* p=cloth[i].p[k]; float* q=cloth[i].q[k]; p[0]=q[0]=(k%CW)*.12f; p[1]=q[1]=2-(k/CW)*.12f; p[2]=q[2]=fsin(k%CW*.1f+i*.2f)*.05f; p[3]=q[3]=0; } }
static void cloths(int n,int rounds) { static const float half[4] A16={.06f,.5f,0,0}; for (int i=0;i<n;i++) { static float c[8] A16; float t=step*.013f+i*.17f; c[0]=.0018f+.0008f*fsin(t); c[1]=-.0011f; c[2]=.0016f*fsin(t*1.7f); c[3]=0; c[4]=.985f; float (*p)[4]=cloth[i].p; swing(p[0],cloth[i].q[0],CW*CH,c);
	for (int r=0;r<rounds;r++) { for (int y=0;y<CH;y++) springs(p[y*CW],p[y*CW+1],CW-1,4,half); springs(p[0],p[CW],CW*(CH-1),4,half); for (int y=0;y<CH;y++) { p[y*CW][0]=0; p[y*CW][1]=2-y*.12f; p[y*CW][2]=0; } } } }
static u16 cidx[(CH-1)*(CW*2+2)] A64; static int cn;
static void drawcloths(int n) { if (!cn) for (int y=0;y<CH-1;y++) for (int x=0;x<CW;x++) { int i=y*CW+x; if (!x&&y) cidx[cn++]=i; cidx[cn++]=i; cidx[cn++]=i+CW; if (x==CW-1) cidx[cn++]=i+CW; }
	C(0x17,0); texture(skin,5,7,7,128,1); for (int i=0;i<n;i++) { VF* v=take(CW*CH*sizeof(VF)); const float* p=cloth[i].p[0]; for (int k=0;k<CW*CH;k++,p+=4) { int l=(int)((p[2]-p[k%CW?-2:2])*900)+190; if (l<70) l=70; if (l>255) l=255; v[k]=(VF){(k%CW)*.0625f,(k/CW)*.0833f,i&1?rgb(l/3,l/3,l):rgb(l,l/3,l/4),p[0],p[1],p[2]}; }
		float a=i/(float)n,x=fsin(a)*9.5f,z=fcos(a)*9.5f-4; static Mat m; place(&m,x,height(x,z)+2,z,a*3,1); mat43(0x3A,0x3B,0,&m); draw(STRIP,TCF|COL|PF|IX,cn,cidx,v);
		VF* q=take(4*sizeof(VF)); for (int k=0;k<4;k++) q[k]=(VF){0,0,0xff406080,k&1?0:-.07f,k&2?-2.5f:2.1f,0}; C(0x1E,0); draw(STRIP,TCF|COL|PF,4,0,q); C(0x1E,1); } C(0x17,1); }
/* a sheet of glowing lava: the graphics unit makes its points itself from a net of 20 by 20 (spline) */
#define LV 20
static void lava(void) { VF* v=take(LV*LV*sizeof(VF)); float t=step*.004f; for (int j=0;j<LV;j++) for (int i=0;i<LV;i++) { float x=i*1.7f-16,z=j*1.7f-20; int k=200+(int)(50*fsin(i*.21f+t)); v[j*LV+i]=(VF){i*.4f+t,j*.4f,rgb(k,k,k),x,.0f+.35f*fsin(i*.17f+t*3)+.35f*fcos(j*.19f+t*2+i*.05f),z}; }
	static Mat m; ident(&m); mat43(0x3A,0x3B,0,&m); C(0x17,0); u32* p=take(1024); for (int k=0;k<256;k++) { int h=k+(int)(30*fsin(t+.3f)); p[k]=rgb(h>255?255:h<60?60:h,h>120?(h-120)*3/2>255?255:(h-120)*3/2:10,h>210?(h-210)*4>255?255:(h-210)*4:0); } palette(p,256); texture(skin,5,7,7,128,1); C(0x36,8<<8|8); C(0x37,0); C(0x12,TCF|COL|PF); C(0x10,((u32)v>>8)&0xff0000); C(0x01,(u32)v); C(0x06,3<<18|3<<16|LV<<8|LV); calls++; C(0x17,1); palette(pgrass,256); }
#define NB 540
#define GRID 32
static struct { float x,y,z,vx,vy,vz; } bl[NB]; static s16 cell[GRID*GRID], nxt[NB];
static void balls(void) { for (int sub=0;sub<2;sub++) { memset(cell,0xff,sizeof cell); for (int i=0;i<NB;i++) { bl[i].vy-=.004f; bl[i].x+=bl[i].vx; bl[i].y+=bl[i].vy; bl[i].z+=bl[i].vz; float h=height(bl[i].x,bl[i].z)+.5f; if (bl[i].y<h) { float a=height(bl[i].x-.3f,bl[i].z)-height(bl[i].x+.3f,bl[i].z),b=height(bl[i].x,bl[i].z-.3f)-height(bl[i].x,bl[i].z+.3f); bl[i].y=h; bl[i].vy*=-.55f; bl[i].vx+=a*.02f; bl[i].vz+=b*.02f; if (((step+i*5)&255)<2) bl[i].vy=.2f; } if (bl[i].x*bl[i].x>230) bl[i].vx-=bl[i].x*.002f; if (bl[i].z*bl[i].z>230) bl[i].vz-=bl[i].z*.002f; bl[i].vx*=.995f; bl[i].vz*=.995f; int c=(int)(bl[i].x+GRID/2),d=(int)(bl[i].z+GRID/2); if (c<0) c=0; if (d<0) d=0; if (c>GRID-1) c=GRID-1; if (d>GRID-1) d=GRID-1; nxt[i]=cell[d*GRID+c]; cell[d*GRID+c]=i; }
	for (int d=0;d<GRID;d++) for (int c=0;c<GRID;c++) for (int i=cell[d*GRID+c];i>=0;i=nxt[i]) for (int dd=d;dd<=d+1&&dd<GRID;dd++) for (int cc=dd==d?c:c-1;cc<=c+1;cc++) { if (cc<0||cc>GRID-1) continue; for (int j=dd==d&&cc==c?nxt[i]:cell[dd*GRID+cc];j>=0;j=nxt[j]) { float dx=bl[i].x-bl[j].x,dy=bl[i].y-bl[j].y,dz=bl[i].z-bl[j].z,r=dx*dx+dy*dy+dz*dz; if (r>1||r<.0001f) continue; r=root(r); float k=(1-r)*.5f/r; bl[i].x+=dx*k; bl[i].y+=dy*k; bl[i].z+=dz*k; bl[j].x-=dx*k; bl[j].y-=dy*k; bl[j].z-=dz*k; float v=((bl[i].vx-bl[j].vx)*dx+(bl[i].vy-bl[j].vy)*dy+(bl[i].vz-bl[j].vz)*dz)/(r*r)*.8f; if (v<0) { bl[i].vx-=dx*v; bl[i].vy-=dy*v; bl[i].vz-=dz*v; bl[j].vx+=dx*v; bl[j].vy+=dy*v; bl[j].vz+=dz*v; } } } } }
static void drawballs(void) { int k=(step>>2)&7; unpack(fresh[k],packed[k],128*128); C(0xC7,0); for (int i=0;i<NB;i++) { if (!(i%75)) { texture(fresh[i/75],5,7,7,128,0); palette(i&1?pgrass:pfire+0,256); } if (!(i&7)) palette(((i>>3)&1)?pbark:pgrass,256); if (!seen(bl[i].x,bl[i].y,bl[i].z,1)) continue; static Mat m; place(&m,bl[i].x,bl[i].y,bl[i].z,bl[i].x*.2f,2.f); u32 c=0x808080+(i*0x123457&0x7f7f7f); C(0x55,c); C(0x56,c); C(0x53,0); mat43(0x3A,0x3B,0,&m); { float dx=bl[i].x-ex,dz=bl[i].z-ez; int d=dx*dx+dz*dz>4*4; draw(TRI,TC16|COL|N8|P16,balln[d],0,ball[d]); } } C(0x53,3); C(0x55,0xffffff); C(0x56,0xffffff); }
static void ballshadows(void) { C(0x53,0); C(0x55,0xffffff); for (int i=0;i<NB;i++) { float x=bl[i].x-sx_,z=bl[i].z-sz_; if (x*x+z*z>64) continue; static Mat m; place(&m,bl[i].x,bl[i].y,bl[i].z,0,2.f); mat43(0x3A,0x3B,0,&m); draw(TRI,TC16|COL|N8|P16,balln[1],0,ball[1]); } C(0x53,3); }
static void flat(void) { C(0x1E,0); C(0x17,0); C(0x1F,0); C(0x23,0); C(0xE7,1); C(0x21,0); C(0x22,0); }
static void text(int x,int y,int k,u32 c,const char* s) { flat(); for (;*s;s++,x+=7*k) { const unsigned char* f=font[(*s-32)&63]; V2* v=take(80*sizeof(V2)); int n=0; for (int j=0;j<12;j++) for (int i=0;i<8;) { if (!(f[j]>>i&1)) { i++; continue; } int e=i; while (e<8&&f[j]>>e&1) e++; v[n++]=(V2){0,0,c,(s16)(x+i*k),(s16)(y+j*k),0,0}; v[n++]=(V2){0,0,c,(s16)(x+e*k),(s16)(y+j*k+k),0,0}; i=e; } if (n) draw(SPR,TC16|COL|P16|THR,n,0,v); } C(0x1E,1); C(0x23,1); C(0xE7,0); }
static char* num(char* p,int v,int w) { p+=w; char* e=p; *p=0; do { *--p='0'+v%10; v/=10; w--; } while (v&&w>0); while (w-->0) *--p=' '; return e; }
static void tenth(char* s,u32 v) { num(s,v/10,3); s[3]='.'; s[4]='0'+v%10; s[5]=0; }

/* ---- sound: made here, packed in the system's own format, played by its sound library ---- */
static u8 sascore[4096] A64; static u8 vag[3][1024*2] A64; static s16 out[2][256*2] A64;
static void vags(void) { for (int k=0;k<3;k++) { int phase=0; for (int b=0;b<128;b++) { u8* p=&vag[k][b*16]; p[0]=0x04; p[1]=b==0?6:b==127?3:2; for (int i=0;i<14;i++) { int v[2]; for (int j=0;j<2;j++) { float a=(phase++)*(1/56.f)*(k+1); float s=fsin(a)*.6f+(k?fsin(a*3)*.3f:0)+(k==2?rn()*.4f-.2f:0); v[j]=(int)(s*7)&15; } p[2+i]=(u8)(v[1]<<4|v[0]); } } } }
static int sound(u32 a,void* b) { (void)a;(void)b; static const u8 tune[16]={0,7,12,16,19,16,12,7,5,9,12,17,21,17,12,9}; static const u16 semi[12]={4096,4340,4598,4871,5161,5468,5793,6137,6502,6889,7298,7732}; int ch=sceAudioChReserve(-1,256,0); sasInit(sascore,256,32,0,44100); sasRevType(sascore,4); sasRevParam(sascore,0,0); sasRevVol(sascore,0x800,0x800); sasRevVon(sascore,1,1); for (int i=0;i<28;i++) { sasVoice(sascore,i,vag[i%3],2048,1); sasEnv(sascore,i,0x80FF,0x5FC8); } u32 t=0; int at=0,v=0; for (;;t++) { if (t%14==0) { for (int k=0;k<4;k++) { int n=tune[at&15]+(k*12)/2; v=(v+1)%28; sasPitch(sascore,v,(semi[n%12]<<(n/12))>>2); sasVolume(sascore,v,500+k*60,740-k*60,400,400); sasOff(sascore,v); sasOn(sascore,v); } at++; } sasCore(sascore,out[t&1]); sceAudioOutputBlocking(ch,0x8000,out[t&1]); } return 0; }

/* ---- the real time, seen from inside: a small file is written and its date read. An emulator writes it to the card of the machine it runs on, so the date goes on at its own pace when the emulator is slow. Dates go in steps of 2 seconds ---- */
#define PLACE "ms0:/PSP/SAVEDATA/BNCH00001"
static volatile int now_=-1; static volatile u32 nowv;
static int clock_(u32 a,void* b) { (void)a;(void)b; static u8 st[128] A64; for (u32 n=0;;n++) { int f=sceIoOpen(PLACE "/CLOCK.BIN",0x602,0777); if (f>=0) { sceIoWrite(f,&n,4); sceIoClose(f); if (sceIoGetstat(PLACE "/CLOCK.BIN",st)>=0&&*(u16*)(st+48)>1980) { int s=*(u16*)(st+56)*60+*(u16*)(st+58); nowv=sceDisplayGetVcount(); now_=s; } } sceKernelDelayThread(90000); } return 0; }

/* What a scene took. The scenes are always STEPS steps of the game and one picture each, whatever the speed.
   The score: 1000 times the geometric mean, over the scenes, of real pictures a second divided by the 60 the scenes are made for. 1000 is full speed. Keep this formula: old numbers have to stay comparable. */
#define VERSION 3
#define STEPS 600
#define SLOT 630
#define INTRO 240
#define WANTED 60
typedef struct { u32 ticks,pics,secs,sticks,low,check; } Result; static Result res[4];
typedef struct { u32 magic,version,runs,score,best,check,sum; } Kept; static Kept kept A64; static u32 lastscore;
/* for measuring from outside: scene, step, last times, then (since step 60) vblanks, steps, sums and worst of the processor time and of the time with the graphics unit, draws, sizes */
volatile struct { char mark[8]; u32 v[14]; } stat A64={"HARDSTAT"};
static u32 mixin(u32 h,const void* p,u32 n) { const u8* b=p; while (n--) h=(h^*b++)*16777619u; return h; }
static float power(float x,int up) { float l=0,y; if (up) { int n=(int)x; if (x<n) n--; float f=x-n,s=1,b=1.41421356f; for (int i=0;i<20;i++) { f*=2; if (f>=1) { s*=b; f-=1; } b=root(b); } while (n>0) { s*=2; n--; } while (n<0) { s*=.5f; n++; } return s; } while (x>=2) { x*=.5f; l+=1; } while (x<1) { x*=2; l-=1; } y=.5f; for (int i=0;i<20;i++) { x*=x; if (x>=2) { x*=.5f; l+=y; } y*=.5f; } return l; }
static u32 keptsum(void) { return mixin(2166136261u,&kept,sizeof kept-4); }
static void load(void) { int f=sceIoOpen(PLACE "/RESULTS.BIN",1,0); if (f>=0) { sceIoRead(f,&kept,sizeof kept); sceIoClose(f); } if (kept.magic!=0x42454E43||kept.version!=VERSION||kept.sum!=keptsum()) memset(&kept,0,sizeof kept); lastscore=kept.score; }
static void finish(void) { float l=0; u32 h=2166136261u; int ok=1; for (int i=0;i<4;i++) { h=mixin(h,&res[i].check,4); if (res[i].secs) l+=power((float)res[i].pics/res[i].secs/WANTED,0); else ok=0; } kept.magic=0x42454E43; kept.version=VERSION; kept.check=h; kept.runs++; kept.score=ok?(u32)(power(l*.25f,1)*1000+.5f):0; if (kept.score>kept.best) kept.best=kept.score; kept.sum=keptsum(); int f=sceIoOpen(PLACE "/RESULTS.BIN",0x602,0777); if (f>=0) { sceIoWrite(f,&kept,sizeof kept); sceIoClose(f); } }
#define GREY 0xffa0a0a0
#define WHITE 0xffffffff
#define GOLD 0xff60e0ff
static void page(void) { clear(0xff2c1810,480,272,0x701); text(32,20,3,WHITE,"PSP BENCHMARK"); text(320,32,1,GREY,"VERSION 3"); }
static void line(int y,const char* what,u32 v) { char s[16]; text(32,y,1,GREY,what); num(s,v,5); text(170,y,1,WHITE,v?s:"   --"); }
static void intro(void) { page(); text(32,76,1,WHITE,"FOUR SCENES, ABOUT 46 SECONDS."); text(32,94,1,WHITE,"IT PLAYS BY ITSELF AND SHOWS ITS NUMBERS AT THE END."); line(134,"RUNS SO FAR",kept.runs); line(152,"LAST SCORE",kept.score); line(170,"BEST SCORE",kept.best); }
static const char* const names[4]={"WORLD","CROWD","EFFECTS","LOGIC"};
static void results(void) { char s[40]; page(); text(32,66,1,GREY,"SCENE"); text(130,66,1,GREY,"REAL FPS"); text(214,66,1,GREY,"LOWEST"); text(286,66,1,GREY,"SPEED"); text(350,66,1,GREY,"GAME FPS");
	for (int i=0;i<4;i++) { Result* q=&res[i]; int y=84+i*16; text(32,y,1,WHITE,names[i]); if (q->secs) { tenth(s,q->pics*10/q->secs); text(144,y,1,GOLD,s); num(s,q->low,3); text(228,y,1,WHITE,s); num(s,(q->sticks*1000/q->secs+300)/600,4); s[4]='%'; s[5]=0; text(286,y,1,WHITE,s); } else text(130,y,1,GOLD,"NO CLOCK"); tenth(s,STEPS*600/q->ticks); text(364,y,1,WHITE,s); }
	text(32,158,2,WHITE,"SCORE"); num(s,kept.score,5); text(144,158,2,GOLD,kept.score?s:"   --"); text(240,164,1,GREY,"FULL SPEED IS 1000");
	line(194,"LAST TIME",lastscore); line(210,"BEST SCORE",kept.best); text(32,226,1,GREY,"SAME RUN CHECK"); for (int i=0;i<8;i++) s[i]="0123456789ABCDEF"[kept.check>>(28-i*4)&15]; s[8]=0; text(170,226,1,WHITE,s);
	text(32,248,1,GREY,"FINISHED. THESE NUMBERS STAY HERE."); }
/* everything that moves back to its start, so that each scene is the same on every run */
static void begin(void) { step=0; rs=7; memset(men,0,sizeof men); memset(bl,0,sizeof bl); memset(dustp,0,sizeof dustp); memset(act,0,sizeof act); minds(); clothstart(); for (int i=0;i<MEN;i++) { men[i].x=rn()*18-9; men[i].z=rn()*18-13; men[i].team=i&1; men[i].ph=rn(); } for (int i=0;i<NB;i++) { bl[i].x=rn()*28-14; bl[i].z=rn()*28-14; bl[i].y=4+rn()*8; } for (int i=0;i<2400;i++) dustp[i].t=rnd()&63; }
/* one step and its picture. Moving happens only while the scene counts, after that it stands still until its time is over */
static void scene(int part,u32 fb,int move) {
 static int hit[4][4]={{320,5,160,1},{120,3,60,0},{352,4,96,3},{250,3,48,2}}; clear(clearc,480,272,0x701); F(0x48,1); F(0x49,1); if (move) work(hit[part][0],hit[part][1],hit[part][2],hit[part][3]);
	float t=step*(1/600.f); static const u8 far[4]={20,14,12,14}; float cx=fsin(t*.7f)*far[part],cz=fcos(t*.7f)*far[part]-4; begin3d(); float hx=cx-fsin(t*.7f)*(part?14:20),hz=cz-fcos(t*.7f)*(part?14:20); sunview(hx,hz,part?11:22); camera(cx,height(cx,cz)+(part==2?3.f:2.6f),cz,t*.7f,part==3?.05f:.02f); skybox(); drawland();
	const int men_[4]={8,MEN,0,0}; int nm=men_[part]; if (move&&nm) movemen(nm); static const s16 sk[4]={130,160,60,190}; if (move) turnings(sk[part]);
	hasactors=part!=2; for (int h=0;nm&&h<2;h++) { open_(h); if (h) { texture(skin,5,7,7,128,1); palette(pskin,256); } for (int i=0;i<nm;i++) if (seen(men[i].x,1,men[i].z,2.5f)) figure(&men[i],h,h+1); close_(); }
	if (part==3) { if (move) balls(); open_(0); ballshadows(); close_(); }
	if (part!=2) { float r=part?11:22; shadows(fb,part?150:TREES,r); shade(); }
	if (part==0) { drawtrees(TREES); water(); texture(skin,5,7,7,128,1); palette(pskin,256); showactors(0); showactors(1); } if (part==1) { drawtrees(120); texture(skin,5,7,7,128,1); palette(pskin,256); showactors(0); showactors(1); if (move) cloths(12,16); drawcloths(12); }
	if (part==2) { lava(); drawtrees(300); fires(56); particles(2400); glow(fb); } if (part==3) { drawballs(); drawtrees(150); }
	char s[8]; text(16,240,2,WHITE,names[part]); num(s,part+1,1); memcpy(s+1," OF 4",6); text(394,240,2,GOLD,s); }

static void tally(void) { static u32 last; u32 v=sceDisplayGetVcount(); if (step>60&&step<590) { stat.v[4]+=v-last; stat.v[5]++; stat.v[6]+=stat.v[2]; stat.v[7]+=stat.v[3]; if (stat.v[2]>stat.v[8]) stat.v[8]=stat.v[2]; if (stat.v[3]>stat.v[9]) stat.v[9]=stat.v[3]; } last=v; u32 l=g-list[page_],p=pp-pool[page_]; if (l>stat.v[11]) stat.v[11]=l; if (p>stat.v[12]) stat.v[12]=p; }
static int run(u32 a,void* b) { (void)a;(void)b; vram=sceGeEdramGetAddr(); pictures(); landscape(); models(); treelists(); vags(); for (int i=0;i<8;i++) unpack(fresh[i],packed[i],128*128); sceIoMkdir("ms0:/PSP",0777); sceIoMkdir("ms0:/PSP/SAVEDATA",0777); sceIoMkdir(PLACE,0777); load();
	sceDisplaySetMode(0,480,272); int th=sceKernelCreateThread("sound",sound,0x12,0x4000,0x80000000,0); sceKernelStartThread(th,0,0); th=sceKernelCreateThread("clock",clock_,0x18,0x4000,0x80000000,0); sceKernelStartThread(th,0,0);
	int part=PART<0?0:PART,cur=-1,done=0,sec=-1,e0=0; u32 zero=sceDisplayGetVcount(),start=0,ep=0,et=0;
	for (;;) { u32 v=sceDisplayGetVcount(),t0=sceKernelGetSystemTimeLow(); int show=PART<0&&cur<0&&v-zero<INTRO;
		if (!done&&!show&&(cur<0||(step>=STEPS&&(PART>=0||v-start>=SLOT)))) { if (cur>=0&&PART<0&&++part==4) { part=3; done=1; finish(); } if (!done) { cur=part; begin(); sec=-2; start=sceDisplayGetVcount(); } }
		u32 fb=page_?0x88000:0; int move=!show&&!done&&step<STEPS; g=list[page_]; pp=pool[page_]; calls=0; C(0x9E,0x110000); C(0x9F,512); C(0xD6,0); C(0xD7,65535); target(fb,480,272,512);
		if (show) intro(); else if (done) results(); else scene(part,fb,move); C(0x0F,0); C(0x0C,0);
		sceKernelDcacheWritebackAll(); /* the graphics unit still draws the picture before this one, as in most games */ stat.v[2]=sceKernelGetSystemTimeLow()-t0; sceGeDrawSync(0); stat.v[3]=sceKernelGetSystemTimeLow()-t0; tally(); sceDisplayWaitVblankStart(); sceDisplaySetFrameBuf(vram+(page_?0:0x88000),512,3,0); sceGeListEnQueue(list[page_],0,-1,0); page_^=1; stat.v[0]=part; stat.v[1]=step; if (calls>stat.v[10]) stat.v[10]=calls;
		if (move) { step++; Result* q=&res[part]; int c=now_; u32 cv=nowv; if (sec==-2) { *q=(Result){0,0,0,0,999,0}; sec=c; e0=0; }
			else if (c>=0&&c!=sec) { int d=(c-sec+3600)%3600; sec=c; if (e0) { u32 n=step-ep; q->pics+=n; q->secs+=d; q->sticks+=cv-et; if (n/d<q->low) q->low=n/d; } e0=1; ep=step; et=cv; }
			if (step==STEPS) { q->ticks=sceDisplayGetVcount()-start; q->check=mixin(mixin(mixin(mixin(2166136261u,men,sizeof men),bl,sizeof bl),dustp,sizeof dustp),act,sizeof act); if (!q->pics) q->secs=0; if (q->low==999) q->low=0; } } }
	return 0; }
int _start(u32 a,void* b) { (void)a;(void)b; scePowerSetClockFrequency(333,333,166); int th=sceKernelCreateThread("main",run,0x20,0x40000,0x80004000,0); sceKernelStartThread(th,0,0); sceKernelSleepThread(); return 0; }
