/* N64 Benchmark, version 4 (rounder figures, trees of three crossed pictures, stones, cloud shadows): a Nintendo 64 program that loads an emulator the way demanding 3D games do. Everything in it (code, pictures,
   models, sounds) is made by this file; the "microcode" entries are empty blocks that carry only the names emulators look for,
   so it runs on emulators with high-level graphics and sound, not on a real console.
   Four parts of 10 seconds: WORLD (landscape, trees, water), CROWD (12 jointed figures with collisions), EFFECTS (see-through
   layers, particles, picture unpacking), SPLIT (4 views at once). One step of the game is one picture, at most 30 a second. */
typedef unsigned u32; typedef volatile unsigned vu32; typedef unsigned short u16; typedef unsigned char u8; typedef signed char s8; typedef short s16; typedef int s32;
#include "font.h"
#define IO(a) (*(vu32*)(0xA0000000u|(a)))
#define PHYS(p) ((u32)(p)&0x1fffffff)
#define ALIGN16 __attribute__((aligned(16)))
#ifndef PART
#define PART -1
#endif
int main(void);
__asm__(".section .text.start,\"ax\"\n.set noreorder\n.set noat\n.globl _start\n_start:\n lui $29,0x8040\n lui $8,%hi(_bss)\n addiu $8,$8,%lo(_bss)\n lui $9,%hi(_end)\n addiu $9,$9,%lo(_end)\n1: sw $0,0($8)\n sltu $1,$8,$9\n bnez $1,1b\n addiu $8,$8,4\n"
" lui $8,0x2000\n ori $8,$8,0xff01\n lui $8,0x3000\n mtc0 $8,$12\n li $8,0x01000800\n ctc1 $8,$31\n jal main\n nop\n2: b 2b\n nop\n"
/* interrupts: the usual registers are saved, then the C part looks at who called. A waiting program sits in "idle" until its message is there. */
".globl vec\nvec: lui $26,%hi(entry)\n addiu $26,$26,%lo(entry)\n jr $26\n nop\n"
"entry: lui $27,%hi(frame)\n addiu $27,$27,%lo(frame)\n sd $1,0($27)\n sd $2,8($27)\n sd $3,16($27)\n sd $4,24($27)\n sd $5,32($27)\n sd $6,40($27)\n sd $7,48($27)\n sd $8,56($27)\n sd $9,64($27)\n sd $10,72($27)\n sd $11,80($27)\n sd $12,88($27)\n sd $13,96($27)\n sd $14,104($27)\n sd $15,112($27)\n sd $24,120($27)\n sd $25,128($27)\n sd $31,136($27)\n sd $29,144($27)\n mfhi $8\n mflo $9\n sd $8,152($27)\n sd $9,160($27)\n lui $29,%hi(istack+4080)\n addiu $29,$29,%lo(istack+4080)\n mfc0 $4,$14\n jal isr\n mfc0 $5,$13\n"
" mtc0 $2,$14\n lui $27,%hi(frame)\n addiu $27,$27,%lo(frame)\n ld $8,152($27)\n ld $9,160($27)\n mthi $8\n mtlo $9\n ld $1,0($27)\n ld $2,8($27)\n ld $3,16($27)\n ld $4,24($27)\n ld $5,32($27)\n ld $6,40($27)\n ld $7,48($27)\n ld $8,56($27)\n ld $9,64($27)\n ld $10,72($27)\n ld $11,80($27)\n ld $12,88($27)\n ld $13,96($27)\n ld $14,104($27)\n ld $15,112($27)\n ld $24,120($27)\n ld $25,128($27)\n ld $31,136($27)\n ld $29,144($27)\n eret\n nop\n"
".globl idle\nidle: mtc0 $4,$12\n nop\n nop\n1: b 1b\n nop\n.globl idle_end\nidle_end: jr $31\n nop\n.set at\n.set reorder\n.text\n");
extern u32 vec[4]; extern char idle_end[]; void idle(u32 status); /* lets interrupts in and waits: in one piece, so that none comes in between unseen */ u32 frame[44] ALIGN16; u8 istack[4096] ALIGN16;
void* memset(void* d,int c,u32 n) { u8* p=d; while (n--) *p++=c; return d; }
void* memcpy(void* d,const void* s,u32 n) { u8* p=d; const u8* q=s; if (!(((u32)d|(u32)s|n)&3)) { u32* a=d; const u32* b=s; for (n>>=2;n--;) *a++=*b++; } else while (n--) *p++=*q++; return d; }
static void flush(const void* p,u32 n) { const u8* a=(const u8*)((u32)p&~15); const u8* e=(const u8*)p+n; for (;a+64<=e;a+=64) __asm__ volatile("cache 0x19,0(%0)\n cache 0x19,16(%0)\n cache 0x19,32(%0)\n cache 0x19,48(%0)"::"r"(a)); for (;a<e;a+=16) __asm__ volatile("cache 0x19,0(%0)"::"r"(a)); } /* games write the data cache back before the other chips read it */
static u32 irqoff(void) { u32 s; __asm__ volatile("mfc0 %0,$12":"=r"(s)); __asm__ volatile("mtc0 %0,$12\nnop\nnop"::"r"(s&~1)); return s; }
static void irqset(u32 s) { __asm__ volatile("mtc0 %0,$12\nnop"::"r"(s)); }

/* ---- messages ---- */
enum { M_VI=1, M_SP=2, M_DP=4, M_AI=8, M_PI=16 };
static volatile u32 got, waitfor, ticks, spkind; static volatile u32 vi_next; static void audio_tick(void);
u32 isr(u32 epc,u32 cause) {
	u32 mi=IO(0x4300008); if (cause&0x8000) { u32 c; __asm__ volatile("mfc0 %0,$9":"=r"(c)); __asm__ volatile("mtc0 %0,$11"::"r"(c-1)); }
	if (mi&1) { IO(0x4040010)=8; got|=M_SP; } if (mi&8) { IO(0x4400010)=0; ticks++; got|=M_VI; if (vi_next) IO(0x4400004)=vi_next; } if (mi&2) IO(0x4800018)=0; if (mi&4) { IO(0x450000C)=0; got|=M_AI; } if (mi&16) { IO(0x4600010)=2; got|=M_PI; } if (mi&32) { IO(0x4300000)=0x800; got|=M_DP; }
	if (waitfor&got) { waitfor=0; if (epc-(u32)idle<(u32)idle_end-(u32)idle) return (u32)idle_end; } return epc; }
static void await(u32 m) { for (;;) { u32 s=irqoff(); if (got&m) { got&=~m; irqset(s); return; } waitfor=m; idle(s); } }

/* ---- numbers ---- */
static float sint[1025]; static float fsin(float x) { s32 i=(s32)(x*1024.f); return sint[i&1023]; } /* period 1 */
static float fcos(float x) { return fsin(x+.25f); }
static float msin(float x) { float s=1; if (x>=.5f) { x-=.5f; s=-1; } if (x>.25f) x=.5f-x; x*=6.2831853f; float y=x*x; return s*x*(1-y*(1/6.f-y*(1/120.f-y/5040.f))); }
static float root(float x) { float r; __asm__("sqrt.s %0,%1":"=f"(r):"f"(x)); return r; }
static float fabsf_(float x) { return x<0?-x:x; }
static u32 rs=7; static u32 rnd(void) { rs=rs*1103515245u+12345u; return rs>>8; } static float rn(void) { return (rnd()&0xffff)*(1/65536.f); }
static float hash(int x,int y) { u32 h=x*374761393u+y*668265263u; h=(h^(h>>13))*1274126177u; return ((h^(h>>16))&0xffff)*(1/65536.f); }
static float noise(float x,float y,int m) { int i=(int)x,j=(int)y; float a=x-i,b=y-j; a=a*a*(3-2*a); b=b*b*(3-2*b); m--; return (hash(i&m,j&m)*(1-a)+hash((i+1)&m,j&m)*a)*(1-b)+(hash(i&m,(j+1)&m)*(1-a)+hash((i+1)&m,(j+1)&m)*a)*b; }
typedef float MF[4][4]; typedef struct { s16 i[16]; u16 f[16]; } Mtx;
static void mulj(MF r,const MF a,const MF b) { /* for joints: the last column is always 0 0 0 1 */ for (int j=0;j<3;j++) { float x=b[0][j],y=b[1][j],z=b[2][j]; r[0][j]=a[0][0]*x+a[0][1]*y+a[0][2]*z; r[1][j]=a[1][0]*x+a[1][1]*y+a[1][2]*z; r[2][j]=a[2][0]*x+a[2][1]*y+a[2][2]*z; r[3][j]=a[3][0]*x+a[3][1]*y+a[3][2]*z+b[3][j]; } r[0][3]=r[1][3]=r[2][3]=0; r[3][3]=1; }
static void mul(MF r,const MF a,const MF b) { MF t; for (int i=0;i<4;i++) for (int j=0;j<4;j++) t[i][j]=a[i][0]*b[0][j]+a[i][1]*b[1][j]+a[i][2]*b[2][j]+a[i][3]*b[3][j]; for (int i=0;i<4;i++) for (int j=0;j<4;j++) r[i][j]=t[i][j]; }
static void tofix(Mtx* o,const MF m) { const float* p=&m[0][0]; for (int i=0;i<16;i++) { s32 v=(s32)(p[i]*65536.f); o->i[i]=v>>16; o->f[i]=v; } }
static void place(MF m,float x,float y,float z,float yaw,float s) { float a=fsin(yaw)*s,b=fcos(yaw)*s; m[0][0]=b;m[0][1]=0;m[0][2]=-a;m[0][3]=0; m[1][0]=0;m[1][1]=s;m[1][2]=0;m[1][3]=0; m[2][0]=a;m[2][1]=0;m[2][2]=b;m[2][3]=0; m[3][0]=x;m[3][1]=y;m[3][2]=z;m[3][3]=1; }
static void joint(MF m,float x,float y,float z,float rx,float rz) { float a=fsin(rx),b=fcos(rx),c=fsin(rz),d=fcos(rz); m[0][0]=d;m[0][1]=c;m[0][2]=0;m[0][3]=0; m[1][0]=-c*b;m[1][1]=d*b;m[1][2]=a;m[1][3]=0; m[2][0]=c*a;m[2][1]=-d*a;m[2][2]=b;m[2][3]=0; m[3][0]=x;m[3][1]=y;m[3][2]=z;m[3][3]=1; }

/* ---- display lists ---- */
typedef struct { u32 a,b; } G; typedef struct { s16 x,y,z,f,s,t; u8 c[4]; } Vtx;
static G dl[2][30000] ALIGN16; static G* g; static Mtx mt[2][2000] ALIGN16; static Mtx* mp; static Vtx dv[2][6000] ALIGN16; static Vtx* vp;
static u16 fb[3][320*240] __attribute__((aligned(64))); static u16 zb[320*240] __attribute__((aligned(64)));
#define C(x,y) (g->a=(x),g->b=(y),g++)
#define SYNC() C(0xE7000000,0)
static void tri2(int a,int b,int c,int d,int e,int f) { C(0x06000000|a<<17|b<<9|c<<1,d<<17|e<<9|f<<1); }
static void tri1(int a,int b,int c) { C(0x05000000|a<<17|b<<9|c<<1,0); }
static void verts(const Vtx* v,int n,int at) { C(0x01000000|n<<12|(at+n)<<1,PHYS(v)); }
#define FW 9
/* the triangles that are the same for every block, row or part stand in lists of their own, as games do it */
static G l_land[20] ALIGN16,l_water[20] ALIGN16,l_part[24] ALIGN16,l_flag[FW+4] ALIGN16;
#define CALL(l) C(0xDE000000,PHYS(l))
static void lists(void) { G* save=g; g=l_land; for (int j=0;j<4;j++) for (int i=0;i<4;i++) { int k=j*5+i; tri2(k,k+5,k+1,k+1,k+5,k+6); } C(0xDF000000,0); g=l_water; for (int i=0;i<15;i++) tri2(i,i+16,i+1,i+1,i+16,i+17); C(0xDF000000,0); g=l_part; for (int r=0;r<3;r++) for (int q=0;q<7;q++) tri2(r*8+q,r*8+q+8,r*8+q+1,r*8+q+1,r*8+q+8,r*8+q+9); C(0xDF000000,0); g=l_flag; for (int i=0;i<FW-1;i++) tri2(i,i+FW,i+1,i+1,i+FW,i+FW+1); C(0xDF000000,0); g=save; flush(l_land,sizeof l_land); flush(l_water,sizeof l_water); flush(l_part,sizeof l_part); flush(l_flag,sizeof l_flag); }
static void matrix(const Mtx* m,int proj,int load,int push) { C(0xDA380000|((proj?4:0)|(load?2:0)|(push?1:0))^1,PHYS(m)); }
static void pop(void) { C(0xD8380002,64); }
static void modes(u32 clear,u32 set) { C(0xD9000000|(~clear&0xffffff),set); }
#define G_ZBUF 1u
#define G_SHADE 4u
#define G_CULLB 0x400u
#define G_FOG 0x10000u
#define G_LIGHT 0x20000u
#define G_SMOOTH 0x200000u
static void combine(int a0,int b0,int c0,int d0,int Aa0,int Ab0,int Ac0,int Ad0,int a1,int b1,int c1,int d1,int Aa1,int Ab1,int Ac1,int Ad1) {
	C(0xFC000000|(a0&15)<<20|(c0&31)<<15|(Aa0&7)<<12|(Ac0&7)<<9|(a1&15)<<5|(c1&31),(b0&15)<<28|(d0&7)<<15|(Ab0&7)<<12|(Ad0&7)<<9|(b1&15)<<24|(Aa1&7)<<21|(Ac1&7)<<18|(d1&7)<<6|(Ab1&7)<<3|(Ad1&7)); }
enum { CMB=0,T0=1,T1=2,PRIM=3,SHD=4,ENVC=5,ONE=6,ZERO=31, LODF=13, T0A=8, SHDA=11 };
static void cc_modulate(void) { combine(T0,ZERO,SHD,ZERO, T0,7,SHD,7, T0,ZERO,SHD,ZERO, T0,7,SHD,7); } static void cc_modfog(void) { combine(T0,ZERO,SHD,ZERO, T0,7,7,T0, ZERO,ZERO,ZERO,CMB, 7,7,7,CMB); }
static void cc_2tex(void) { combine(T1,T0,SHDA,T0, 7,7,7,ONE, CMB,ZERO,SHD,ZERO, 7,7,7,CMB); } /* two pictures blended by the vertex, times light */
static void cc_mul2(void) { combine(T0,ZERO,SHD,ZERO, T0,7,SHD,7, CMB,ZERO,PRIM,ZERO, CMB,7,PRIM,7); }
static void cc_glow(void) { combine(PRIM,ENVC,T0,ENVC, T0,7,SHD,7, PRIM,ENVC,T0,ENVC, T0,7,SHD,7); }
static void cc_text(void) { combine(ZERO,ZERO,ZERO,PRIM, T0,7,PRIM,7, ZERO,ZERO,ZERO,PRIM, T0,7,PRIM,7); }
static void cc_shade(void) { combine(ZERO,ZERO,ZERO,SHD, 7,7,7,SHD, ZERO,ZERO,ZERO,SHD, 7,7,7,SHD); }
static void other(int two,int persp,int filter,int tlut,u32 rm) { C(0xEF000000|(two?1u<<20:0)|(persp?1u<<19:0)|(filter?2u<<12:0)|(tlut?2u<<14:0)|(6u<<9)|(3u<<6)|(3u<<4),rm); }
#define RM_OPA  0x00552078u /* z compare, z update, antialias, opaque */
#define RM_OPAF 0xC8112078u /* the same after fog */
#define RM_CUT  0x00553078u /* cut-out by alpha */
#define RM_XLU  0x005049D8u /* see-through, z compare */
#define RM_XLU0 0x00504240u /* see-through, no z */
static void prim(u32 c) { C(0xFA000000,c); } static void envc(u32 c) { C(0xFB000000,c); }
static int lg(int n) { int l=0; while (n>1) n>>=1,l++; return l; }
enum { RGBA=0,CI=2,IA=3,I=4 };
static void texture(const void* p,int fmt,int siz,int w,int h,int tile,int tmem) { /* the usual block load */
	int bytes=w*h*(4<<siz)/8, words=bytes/2, line=(w*(4<<siz)/8+7)/8, dxt=(2048+line-1)/line; u32 m=(w&(w-1))?0:lg(w)<<4, n=(h&(h-1))?0:lg(h)<<14;
	C(0xFD100000|fmt<<21,PHYS(p)); C(0xF5100000|tmem,0x07000000); C(0xE6000000,0); C(0xF3000000,0x07000000|(words-1)<<12|dxt); SYNC();
	C(0xF5000000|fmt<<21|siz<<19|line<<9|tmem,tile<<24|n|m); C(0xF2000000,tile<<24|(w-1)<<14|(h-1)<<2); }
static void palette(const u16* p,int n) { C(0xFD100000,PHYS(p)); C(0xE8000000,0); C(0xF5000100,0x07000000); C(0xE6000000,0); C(0xF0000000,0x07000000|(n-1)<<14); SYNC(); }
static void texon(int on) { C(0xD7000000|(on?2:0),0xFFFFFFFF); }
static void rect(int x0,int y0,int x1,int y1,int s,int t,int dsdx,int dtdy) { C(0xE4000000|(x1*4)<<12|y1*4,(x0*4)<<12|y0*4); C(0xE1000000,(s&0xffff)<<16|(t&0xffff)); C(0xF1000000,(dsdx&0xffff)<<16|(dtdy&0xffff)); }
static void fill(int x0,int y0,int x1,int y1) { C(0xF6000000|(x1*4)<<12|y1*4,(x0*4)<<12|y0*4); }

/* ---- pictures ---- */
static u16 t_grass[32*32] ALIGN16,t_rock[32*32] ALIGN16,t_cloth[4][64*32] ALIGN16,t_water[64*32] ALIGN16,t_sky[64*32] ALIGN16; static u8 t_tree[64*64/2] ALIGN16; static u16 p_tree[16] ALIGN16; static u8 t_glow[32*32] ALIGN16; static u8 t_font[64*96/2] ALIGN16; static u8 t_anim[4][64*32] ALIGN16; static u16 p_anim[256] ALIGN16; static u8 packed[8][3000];
static u32 c5551(float r,float gg,float b,int a) { int R=r*31,Gg=gg*31,B=b*31; if (R>31)R=31; if (Gg>31)Gg=31; if (B>31)B=31; if (R<0)R=0; if (Gg<0)Gg=0; if (B<0)B=0; return R<<11|Gg<<6|B<<1|a; }
static void pictures(void) {
	for (int y=0;y<32;y++) for (int x=0;x<32;x++) { float n=noise(x/8.f,y/8.f,4)*.5f+noise(x/2.f,y/2.f,16)*.5f; int k=y*32+x; t_grass[k]=c5551(n*.35f+.1f,n*.5f+.3f,n*.2f+.05f,1); t_rock[k]=c5551(n*.6f+.2f,n*.5f+.2f,n*.4f+.15f,1);
		float a=(x-15.5f)/16,b=(y-15.5f)/16,d=1-root(a*a+b*b); if (d<0) d=0; t_glow[k]=(int)(d*d*15.9f)*17; }
	for (int y=0;y<32;y++) for (int x=0;x<64;x++) { float n=noise(x/8.f,y/8.f,8)*.5f+noise(x/2.f,y/2.f,32)*.5f,m=.75f+noise(x/1.5f,y/1.5f,32)*.25f; int k=y*64+x; t_water[k]=c5551(n*n*.5f,n*.5f+.2f,n*.4f+.5f,1);
		for (int c=0;c<4;c++) { float l=((x&15)<1||(y&15)<1)?.45f:((x+y)&7)<2?m*.8f:m; t_cloth[c][k]=c5551((c==0||c==3?.95f:.3f)*l,(c==1||c==3?.85f:.35f)*l,(c==2?.95f:.3f)*l,1); } }
	for (int y=0;y<32;y++) for (int x=0;x<64;x++) { float v=y/32.f,c=(noise(x/8.f,y/3.f,8)*.6f+noise(x/2.f,y/1.5f,32)*.4f-.45f)*2; if (c<0)c=0; t_sky[y*64+x]=c5551(.2f+.4f*v+c*.6f,.4f+.35f*v+c*.5f,.85f+c*.2f,1); }
	for (int i=0;i<16;i++) p_tree[i]=i?c5551(.12f+i*.015f,.25f+i*.04f,.08f+i*.01f,1):0; p_tree[15]=c5551(.45f,.3f,.15f,1);
	for (int y=0;y<64;y++) for (int x=0;x<64;x++) { float w=(y<50)?(y%17)*1.0f+y*.32f+3:4; float d=fabsf_(x-31.5f)+noise(x/3.f,y/3.f,16)*5; int c=d<w?(y<50?1+(int)(hash(x,y)*13):15):0; u8* o=&t_tree[y*32+x/2]; *o=x&1?(*o&0xf0)|c:(*o&15)|c<<4; }
	for (int y=0;y<96;y++) for (int x=0;x<64;x++) { int on=font[y/12*8+(x>>3)][y%12]>>(x&7)&1; u8* o=&t_font[y*32+x/2]; *o=x&1?(*o&0xf0)|(on?15:0):(*o&15)|(on?0xf0:0); }
	for (int i=0;i<256;i++) { float a=i/255.f; p_anim[i]=c5551(a*2,a*a*1.6f,a*a*a*a*1.3f,a>.12f); }
	for (int f=0;f<8;f++) { static u8 b[64*32]; for (int y=0;y<32;y++) for (int x=0;x<64;x++) { float n=noise(x/8.f,(y+f*4)/8.f,8)*.6f+noise(x/4.f,(y+f*4)/4.f,16)*.4f,e=1-fabsf_(x-31.5f)/32; float v=n*e*1.5f*(.3f+y/32.f); if (v>1)v=1; b[y*64+x]=((int)(v*255))&0xf8; }
		u8* o=packed[f]; int i=0; while (i<2048) { u8* c=o++; *c=0; for (int k=0;k<8&&i<2048;k++) { int bl=0,bo=0; for (int d=1;d<=(i<64?i:64);d++) { int l=0; while (l<17&&i+l<2048&&b[i+l]==b[i+l-d]) l++; if (l>bl) bl=l,bo=d; } if (bl>=3) { *o++=(bl-3)<<4|(bo-1)>>8; *o++=bo-1; i+=bl; } else { *c|=0x80>>k; *o++=b[i++]; } if (o-packed[f]>2980) i=2048; } } } }
static void unpack(u8* d,const u8* s,int n) { /* the usual way games pack their files */ u8* e=d+n; u32 c=0; int k=0; while (d<e) { if (!k) { c=*s++; k=8; } if (c&0x80) *d++=*s++; else { int l=(s[0]>>4)+3; const u8* q=d-(((s[0]&15)<<8|s[1])+1); s+=2; do *d++=*q++; while (--l&&d<e); } c<<=1; k--; } }

/* ---- world: 32x32 blocks of 4x4 squares; figures of 15 parts ---- */
#define N 129 /* squares of 100, 32 by 32 blocks of 4 by 4 */
#define HALF 64
static s16 height[N][N]; static Vtx land[32][32][25] ALIGN16; typedef struct Tri { float n[3],d; s16 lo[3],hi[3]; struct Tri* next; } Tri; static Tri tris[128*128*2]; static Tri* cell[64][64]; static Vtx part[4][32] ALIGN16, stone[4][32] ALIGN16; static Vtx sky[32][8] ALIGN16; static Vtx waterv[2][256] ALIGN16;
static void world(void) {
	for (int y=0;y<N;y++) for (int x=0;x<N;x++) { float r=root((x-64.f)*(x-64.f)+(y-64.f)*(y-64.f)); height[y][x]=noise(x/8.f+1,y/8.f+1,32)*260+noise(x/3.f,y/3.f,64)*70-120+(r>48?(r-48)*24:0); }
	for (int b=0;b<32;b++) for (int a=0;a<32;a++) for (int j=0;j<5;j++) for (int i=0;i<5;i++) { int x=a*4+i,y=b*4+j; Vtx* v=&land[b][a][j*5+i]; int h=height[y][x],hx=height[y][x<N-1?x+1:x],hy=height[y<N-1?y+1:y][x]; v->x=(x-HALF)*100; v->z=(y-HALF)*100; v->y=h; v->s=i*1024; v->t=j*1024; float l=.75f-(hx-h)*.0035f-(hy-h)*.002f; if (l<.25f)l=.25f; if (l>1)l=1; v->c[0]=v->c[1]=l*250; v->c[2]=l*230; float s=(fabsf_(hx-h)+fabsf_(hy-h))*2.5f; v->c[3]=s>255?255:s; }
	Tri* t=tris; for (int y=0;y<N-1;y++) for (int x=0;x<N-1;x++) for (int k=0;k<2;k++,t++) { float p[3][3]; static const s8 o[2][3][2]={{{0,0},{0,1},{1,0}},{{1,0},{0,1},{1,1}}}; for (int i=0;i<3;i++) { int X=x+o[k][i][0],Y=y+o[k][i][1]; p[i][0]=(X-HALF)*100; p[i][2]=(Y-HALF)*100; p[i][1]=height[Y][X]; }
		float a[3],b[3]; for (int i=0;i<3;i++) { a[i]=p[1][i]-p[0][i]; b[i]=p[2][i]-p[0][i]; t->lo[i]=p[0][i]<p[1][i]?(p[0][i]<p[2][i]?p[0][i]:p[2][i]):(p[1][i]<p[2][i]?p[1][i]:p[2][i]); t->hi[i]=p[0][i]>p[1][i]?(p[0][i]>p[2][i]?p[0][i]:p[2][i]):(p[1][i]>p[2][i]?p[1][i]:p[2][i]); }
		t->n[0]=a[1]*b[2]-a[2]*b[1]; t->n[1]=a[2]*b[0]-a[0]*b[2]; t->n[2]=a[0]*b[1]-a[1]*b[0]; float l=1/root(t->n[0]*t->n[0]+t->n[1]*t->n[1]+t->n[2]*t->n[2]); for (int i=0;i<3;i++) t->n[i]*=l; t->d=t->n[0]*p[0][0]+t->n[1]*p[0][1]+t->n[2]*p[0][2]; t->next=cell[y/2][x/2]; cell[y/2][x/2]=t; }
	for (int k=0;k<4;k++) for (int r=0;r<4;r++) for (int i=0;i<8;i++) { static const float thick[4]={.72f,1.05f,.98f,.62f}; static const s8 up[4]={50,14,-14,-46}; float a=i/7.f,x=msin(a>=1?a-1:a),z=msin(a+.25f>=1?a-.75f:a+.25f);
		Vtx* v=&part[k][r*8+i]; float w=(k==0?27:k==1?12:k==2?19:10)*(k==2&&!r?.2f:thick[r]); v->x=x*w; v->z=z*w*(k==0?.7f:1); v->y=-(k==0?52:k==1?38:k==2?30:34)*r/3; v->s=i*600; v->t=r*600; v->c[0]=(s8)(x*112); v->c[1]=up[r]; v->c[2]=(s8)(z*112); v->c[3]=255;
		v=&stone[k][r*8+i]; static const float wide[4]={0,.8f,1,.75f},high[4]={1,.8f,.35f,-.3f}; w=60*wide[r]*(.8f+hash(i%7+r*8,k+20)*.4f); v->x=x*w; v->z=z*w; v->y=high[r]*(60+hash(i%7+r*8,k+30)*18); v->s=i*580; v->t=r*640; v->c[0]=(s8)(x*(r?112:40)); v->c[1]=r?30:118; v->c[2]=(s8)(z*(r?112:40)); v->c[3]=255; }
	for (int k=0;k<32;k++) for (int q=0;q<8;q++) { Vtx* v=&sky[k][q]; int i=k+(q&1),r=q>>1; float a=i/32.f; if (a>=1) a=0; v->x=msin(a)*9000; v->z=msin(a+.25f>=1?a-.75f:a+.25f)*9000; v->y=7800-r*2900; v->s=i*256; v->t=r*333; *(u32*)v->c=(0xff-r*21)<<24|(0xff-r*13)<<16|(0xff-r*5)<<8|255; } }
static float ground(float x,float y,float z,const Tri** hit) { /* walk the lists like games do: only triangles below the feet count */
	int a=(int)(x+6400)/200,b=(int)(z+6400)/200; float best=-10000; if (a<0||b<0||a>63||b>63) return 0; const Tri* t=cell[b][a]; for (;t;t=t->next) { if (x<t->lo[0]||x>t->hi[0]||z<t->lo[2]||z>t->hi[2]||t->n[1]<.01f) continue; float h=(t->d-t->n[0]*x-t->n[2]*z)/t->n[1]; if (h>y+120||h<best) continue; best=h; if (hit) *hit=t; } return best; }

typedef struct Actor { float x,y,z,yaw,speed,phase,vy; int kind,state,timer; float hp; struct Actor* target; void (*think)(struct Actor*); u8 path[64]; } Actor; static Actor act[40]; static int nact; static u32 thought;
static void push(Actor* a) { for (int i=0;i<nact;i++) { Actor* b=&act[i]; if (a==b) continue; float dx=a->x-b->x,dz=a->z-b->z,d=dx*dx+dz*dz; if (d<3600&&d>.01f) { float r=root(d),k=(60-r)*.5f/r; a->x+=dx*k; a->z+=dz*k; } } }
static void walk(Actor* a) { float X=a->x+fsin(a->yaw)*a->speed,Z=a->z+fcos(a->yaw)*a->speed; const Tri* t=0; for (int k=0;k<3;k++) { float w=ground(X+fsin(a->yaw+k/3.f)*30,a->y,Z+fcos(a->yaw+k/3.f)*30,&t); if (w<-9000) return; } if (t&&t->n[1]<.55f) { a->yaw+=.03f; return; } if (X<-1900||X>1900||Z<-1900||Z>1900) { a->yaw+=.02f; return; } a->x=X; a->z=Z; a->vy-=4; a->y+=a->vy; float h=ground(X,a->y,Z,&t); if (a->y<h) { a->y=h; a->vy=0; } a->phase+=a->speed*.004f; }
static void hunter(Actor* a) { if (--a->timer<0) { float best=1e9f; for (int i=0;i<nact;i++) { Actor* b=&act[i]; float dx=b->x-a->x,dz=b->z-a->z,d=dx*dx+dz*dz; if (b!=a&&d<best) best=d,a->target=b; } a->timer=20+(rnd()&15); } Actor* b=a->target; if (b) { float dx=b->x-a->x,dz=b->z-a->z,s=fsin(a->yaw),c=fcos(a->yaw); a->yaw+=(dx*c-dz*s)>0?.012f:-.012f; } walk(a); push(a); }
static void runner(Actor* a) { if (--a->timer<0) { a->timer=30+(rnd()&63); a->state=rnd()&3; } if (a->state==1) a->yaw+=.008f; if (a->state==2) a->yaw-=.008f; if (a->state==3&&a->vy==0) a->vy=30;
	for (int i=0;i<64;i++) { u32 k=a->path[i]+a->path[(i+1)&63]*3+a->path[(i+8)&63]*5+i; a->path[i]=(k^(k>>3))&0xff; thought+=k; } walk(a); push(a); }
static void actors(int n) { nact=n; for (int i=0;i<n;i++) { Actor* a=&act[i]; memset(a,0,sizeof *a); a->x=(rn()-.5f)*(n>8?1400:2600); a->z=(rn()-.5f)*(n>8?1400:2600); a->y=1000; a->yaw=rn(); a->speed=9+rn()*8; a->kind=i&3; a->think=(i&1)?hunter:runner; for (int k=0;k<64;k++) a->path[k]=rnd(); } }

/* shortest ways over the map to the first figure, as games plan their enemies' moves */
static u8 way[N-1][N-1]; static u16 queue[(N-1)*(N-1)];
static void ways(void) { int tx=((int)act[0].x+6400)/100,tz=((int)act[0].z+6400)/100; if (tx<33||tz<33||tx>94||tz>94) return; for (int z=32;z<96;z++) memset(&way[z][32],255,64); int a=0,b=0; way[tz][tx]=0; queue[b++]=tz<<7|tx; while (a<b) { int q=queue[a++],x=q&127,z=q>>7,d=way[z][x]; if (d>26) break; static const s8 n[4][2]={{1,0},{-1,0},{0,1},{0,-1}}; for (int k=0;k<4;k++) { int X=x+n[k][0],Z=z+n[k][1]; if (X<1||Z<1||X>94||Z>94||way[Z][X]!=255) continue; int s=height[Z][X]-height[z][x]; if (s>90||s<-160) continue; way[Z][X]=d+1; queue[b++]=Z<<7|X; } }
	for (int i=1;i<nact;i+=2) { Actor* c=&act[i]; int x=((int)c->x+6400)/100,z=((int)c->z+6400)/100; if (x<1||z<1||x>126||z>126) continue; int d=way[z][x]; if (way[z][x+1]<d) c->yaw+=(.25f-c->yaw)*.04f; else if (way[z][x-1]<d) c->yaw+=(.75f-c->yaw)*.04f; else if (way[z+1][x]<d) c->yaw*=.96f; else if (way[z-1][x]<d) c->yaw+=(.5f-c->yaw)*.04f; } }
/* flags: points held together by springs, with light worked out for every point */

#define FH 7
#define FLAGS 12
typedef struct { float p[3],v[3]; } Knot; static Knot flag[FLAGS][FW*FH]; static Vtx fv[2][FLAGS][FW*FH] ALIGN16; static int fset;
static void flags(u32 t) { static int w; w^=1; for (int f=0;f<FLAGS;f++) { Knot* k=flag[f]; float fx=(hash(f,9)-.5f)*2200,fz=(hash(f,8)-.5f)*2200; if ((fset&255)<FLAGS) { float h=ground(fx,2000,fz,0); for (int i=0;i<FW*FH;i++) { k[i].p[0]=fx+i%FW*18; k[i].p[1]=h+230-i/FW*18; k[i].p[2]=fz; k[i].v[0]=k[i].v[1]=k[i].v[2]=0; } fset++; }
		static float a[FW*FH][3]; for (int i=0;i<FW*FH;i++) { a[i][0]=fsin(t*.006f+i*.05f)*.5f+.5f; a[i][1]=-.35f; a[i][2]=fsin(t*.009f+i*.11f+f)*1.1f; }
		/* every thread between two knots pulls at both */ for (int y=0;y<FH;y++) for (int x=0;x<FW;x++) { int i=y*FW+x; static const s8 nb[4][3]={{1,0,1},{0,1,FW},{1,1,FW+1},{-1,1,FW-1}}; for (int q=0;q<4;q++) { int X=x+nb[q][0]; if (X<0||X>=FW||y+nb[q][1]>=FH) continue; int o=i+nb[q][2]; float dx=k[o].p[0]-k[i].p[0],dy=k[o].p[1]-k[i].p[1],dz=k[o].p[2]-k[i].p[2]; float l=root(dx*dx+dy*dy+dz*dz)+.01f,e=(l-(q<2?18.f:25.5f))*.16f/l; dx*=e; dy*=e; dz*=e; a[i][0]+=dx; a[i][1]+=dy; a[i][2]+=dz; a[o][0]-=dx; a[o][1]-=dy; a[o][2]-=dz; } }
		for (int i=0;i<FW*FH;i++) if (i%FW) for (int j=0;j<3;j++) k[i].v[j]=(k[i].v[j]+a[i][j])*.93f;
		Vtx* v=fv[w][f]; for (int i=0;i<FW*FH;i++,v++) { for (int j=0;j<3;j++) k[i].p[j]+=k[i].v[j]; v->x=k[i].p[0]; v->y=k[i].p[1]; v->z=k[i].p[2]; v->s=i%FW*500; v->t=i/FW*600; int a=i%FW<FW-1?i+1:i-1,b=i/FW<FH-1?i+FW:i-FW; float x=k[a].p[0]-k[i].p[0],y=k[a].p[1]-k[i].p[1],z=k[a].p[2]-k[i].p[2],X=k[b].p[0]-k[i].p[0],Y=k[b].p[1]-k[i].p[1],Z=k[b].p[2]-k[i].p[2]; float nx=y*Z-z*Y,ny=z*X-x*Z,nz=x*Y-y*X; float l=fabsf_(nz*.8f+nx*.5f)/(root(nx*nx+ny*ny+nz*nz)+.01f); int c=90+(int)(l*160); if (c>255) c=255; *(u32*)v->c=c<<24|c<<16|c<<8|255; } flush(fv[w][f],sizeof fv[w][f]); } fset=fset&255|w<<8; }
/* ---- drawing the world ---- */
static MF eyem,projm; static float ex,ey,ez,eyaw; static float sx,cx; static int shown;
static int visible(float x,float z,float r,float far) { float dx=x-ex,dz=z-ez,f=dx*sx+dz*cx,s=dx*cx-dz*sx; if (f<-r||f>far) return 0; return fabsf_(s)<f*.95f+r*1.6f; }
static void camera(float x,float y,float z,float yaw,float pitch,float aspect) { ex=x;ey=y;ez=z;eyaw=yaw; sx=fsin(yaw);cx=fcos(yaw); float sp=fsin(pitch),cp=fcos(pitch); MF v={{-cx,-sx*sp*-1,-sx*cp,0},{0,cp,-sp*1,0},{sx,cx*sp,-cx*cp,0},{0,0,0,1}};
	v[0][0]=-cx; v[0][1]=sx*sp; v[0][2]=-sx*cp; v[1][0]=0; v[1][1]=cp; v[1][2]=sp; v[2][0]=sx; v[2][1]=cx*sp; v[2][2]=-cx*cp; for (int j=0;j<3;j++) v[3][j]=-(x*v[0][j]+y*v[1][j]+z*v[2][j]); 
	float n=20,f=11000,k=1.6f; MF p={{k/aspect,0,0,0},{0,k,0,0},{0,0,(n+f)/(n-f),-1},{0,0,2*n*f/(n-f),0}}; mul(eyem,v,p); tofix(mp,p); matrix(mp++,1,1,0); tofix(mp,v); matrix(mp++,0,1,0); C(0xDB0E0000,0x00000019); }
#define FOG 976
static void setup3d(int fog) { SYNC(); texon(1); modes(0xffffff,G_ZBUF|G_SHADE|G_SMOOTH|G_CULLB|(fog?G_FOG:0)); if (fog) { C(0xDB080000,(u32)(128000/(1000-FOG))<<16|(((500-FOG)*256/(1000-FOG))&0xffff)); C(0xF8000000,0xb0c8e0ff); } }
static G l_block[32][32][3] ALIGN16; static u8 t_cloud[64*64] ALIGN16; static u16 seenb[1024]; static int clouds_; /* 1: shadows of clouds move over the land, a second layer on the same triangles */
static void blocks(void) { G* save=g; for (int b=0;b<32;b++) for (int a=0;a<32;a++) { g=l_block[b][a]; verts(land[b][a],25,0); CALL(l_land); C(0xDF000000,0); } g=save; flush(l_block,sizeof l_block); for (int y=0;y<64;y++) for (int x=0;x<64;x++) { float n=noise(x/16.f,y/16.f,4)*.65f+noise(x/8.f,y/8.f,8)*.35f; n=(n-.45f)*4; t_cloud[y*64+x]=n<0?0:n>1?255:(int)(n*255); } flush(t_cloud,sizeof t_cloud); }
static void cloudshadows(int n,u32 t) { SYNC(); cc_glow(); combine(ZERO,ZERO,ZERO,PRIM,T0,7,PRIM,7,ZERO,ZERO,ZERO,PRIM,T0,7,PRIM,7); prim(0x00102080); other(0,1,1,0,0x00504DD8); modes(G_FOG,0); texture(t_cloud,I,1,64,64,0,0); C(0xF5000000|I<<21|1<<19|8<<9,6<<14|4<<10|6<<4|4); for (int i=0;i<n;i++) { int a=seenb[i]&31,b=seenb[i]>>5,u=(t/2-a*32)&255,v=(t/4-b*32)&255; C(0xF2000000|u<<12|v,(u+252)<<12|(v+252)); CALL(l_block[b][a]); } }
static void drawland(float far,u32 t) { int near_=0; setup3d(1); other(1,1,1,0,RM_OPAF); cc_2tex(); texture(t_grass,RGBA,2,32,32,0,0); texture(t_rock,RGBA,2,32,32,1,256); for (int b=0;b<32;b++) for (int a=0;a<32;a++) { float x=(a*4+2-HALF)*100,z=(b*4+2-HALF)*100; if (!visible(x,z,300,far)) continue; shown++; CALL(l_block[b][a]); if (clouds_&&visible(x,z,300,far*.6f)) seenb[near_++]=b<<5|a; } if (near_) { cloudshadows(near_,t); setup3d(1); }
	/* water: its waves are calculated anew */ static int w; w^=1; Vtx* v=waterv[w]; for (int j=0;j<16;j++) for (int i=0;i<16;i++,v++) { v->x=i*800-6000; v->z=j*800-6000; v->y=-55+fsin(t*.008f+i*.21f+j*.13f)*14; v->s=i*2048+t*16; v->t=j*2048+t*9; v->c[0]=v->c[1]=v->c[2]=200+(int)(fsin(t*.01f+i*.3f)*50); v->c[3]=150; } flush(waterv[w],sizeof waterv[w]);
	SYNC(); cc_mul2(); prim(0xffffffff); other(1,1,1,0,0xC8104A50|0x10); texture(t_water,RGBA,2,64,32,0,0); for (int j=0;j<15;j++) { verts(waterv[w]+j*16,32,0); CALL(l_water); } }
static void drawsky(void) { SYNC(); texon(1); modes(0xffffff,G_SHADE|G_SMOOTH); other(0,1,1,0,0x0F0A4000); cc_modulate(); texture(t_sky,RGBA,2,64,32,0,0); MF m; place(m,ex,ey-300,ez,0,1); tofix(mp,m); matrix(mp++,0,0,1); /* only the parts in front of the eye */ for (int i=0;i<32;i++) { float d=(i+.5f)/32-eyaw; d-=(int)d; if (d<0) d+=1; if (d>.5f) d=1-d; if (d<.17f) { verts(sky[i],8,0); for (int r=0;r<3;r++) tri2(r*2,r*2+2,r*2+1,r*2+1,r*2+2,r*2+3); } } pop(); }
static void drawflags(float far) { setup3d(1); modes(G_CULLB,0); other(1,1,1,0,RM_OPAF); cc_modfog(); for (int f=0;f<FLAGS;f++) { Vtx* v=fv[fset>>8&1][f]; if (!visible(v->x,v->z,200,far)) continue; texture(t_cloth[f&3],RGBA,2,64,32,0,0); for (int j=0;j<FH-1;j++) { verts(v+j*FW,FW*2,0); CALL(l_flag); } } }
#define SPREAD 7600
static struct { float x,z,h,w; } wood[900]; static void forest(void) { for (int i=0;i<900;i++) { wood[i].x=(hash(i,1)-.5f)*SPREAD; wood[i].z=(hash(i,2)-.5f)*SPREAD; wood[i].h=ground(wood[i].x,2000,wood[i].z,0); wood[i].w=70+hash(i,3)*50; } }
/* a tree is three crossed pictures. Trees and stones never move, so their points, matrices and orders lie ready */
static Vtx wv[900][12] ALIGN16; static G l_tree[900][5] ALIGN16; static u8 dry[900];
static void growth(void) { G* save=g; for (int i=0;i<900;i++) { float x=wood[i].x,z=wood[i].z,h=wood[i].h,w=wood[i].w,a=hash(i,4); dry[i]=h>=-40; for (int k=0;k<12;k++) { Vtx* v=&wv[i][k]; float b=a+(k>>2)/6.f; if (b>=1) b-=1; float s=k&1?w:-w; v->x=x-fcos(b)*s; v->z=z+fsin(b)*s; v->y=h+(k&2?0:w*2.4f)-6; v->s=k&1?2047:0; v->t=k&2?2047:0; int c=0xc0+(k>>2)*0x18; *(u32*)v->c=c<<24|c<<16|c<<8|255; }
	g=l_tree[i]; verts(wv[i],12,0); for (int k=0;k<3;k++) tri2(k*4,k*4+2,k*4+1,k*4+1,k*4+2,k*4+3); C(0xDF000000,0); } g=save; flush(wv,sizeof wv); flush(l_tree,sizeof l_tree); }
static void trees(int n,float far) { setup3d(1); other(1,1,1,1,0xC8113079); C(0xF9000000,0x00000060); cc_modfog(); palette(p_tree,16); texture(t_tree,CI,0,64,64,0,0); modes(G_CULLB,0); for (int i=0;i<n;i++) { float x=wood[i].x,z=wood[i].z; if (!dry[i]||!visible(x,z,150,far)||(x-ex)*(x-ex)+(z-ez)*(z-ez)<300*300.f) continue; CALL(l_tree[i]); } SYNC(); C(0xE3001001,0); }
#define STONES 480
static struct { float x,z; } rock[STONES]; static Mtx rm[STONES] ALIGN16; static G l_stone[STONES][5] ALIGN16;
static void stones(void) { G* save=g; for (int i=0;i<STONES;i++) { float x=rock[i].x=(hash(i,11)-.5f)*6400,z=rock[i].z=(hash(i,12)-.5f)*6400; MF m; place(m,x,ground(x,2000,z,0),z,hash(i,13),.4f+hash(i,14)*1.1f); tofix(&rm[i],m); g=l_stone[i]; matrix(&rm[i],0,0,1); verts(stone[i&3],32,0); CALL(l_part); pop(); C(0xDF000000,0); } g=save; flush(rm,sizeof rm); flush(l_stone,sizeof l_stone); }
/* parent, kind of part, offset, how it swings */
static const struct { s8 up,kind; s16 x,y,z; s8 a,b; } bone[15]={{-1,0,0,104,0,3,0},{0,2,0,34,0,-3,2},{0,1,30,-4,0,40,8},{2,3,0,-36,0,25,0},{3,3,0,-32,0,10,0},{0,1,-30,-4,0,-40,-8},{5,3,0,-36,0,-25,0},{6,3,0,-32,0,-10,0},{0,0,0,-46,0,2,0},{8,1,13,-14,0,-38,0},{9,1,0,-36,0,30,0},{10,3,0,-34,0,50,0},{8,1,-13,-14,0,38,0},{12,1,0,-36,0,-30,0},{13,3,0,-34,0,50,0}};
static u32 lights[8] ALIGN16={0x50506000,0x50506000}, sun[4] ALIGN16={0xfff0d000,0xfff0d000,0x40583800,0};
static int nstone;
static void figures(float far) { setup3d(1); modes(0,G_LIGHT); other(1,1,1,0,RM_OPAF); cc_modfog(); C(0xDB020000,24); C(0xDC08060A|(1<<19)*0,PHYS(sun)); (g-1)->a=0xDC08000A|((24*2/8)<<8)|((16-1)/8)<<19; C(0xDC08000A|((24*3/8)<<8)|((16-1)/8)<<19,PHYS(lights));
	texture(t_rock,RGBA,2,32,32,0,0); for (int i=0;i<nstone;i++) if (visible(rock[i].x,rock[i].z,120,far)) CALL(l_stone[i]);
	for (int i=0;i<nact;i++) { Actor* a=&act[i]; if (!visible(a->x,a->z,120,far)) continue; MF w[15],m,j; texture(t_cloth[a->kind],RGBA,2,64,32,0,0); place(m,a->x,a->y,a->z,a->yaw,1); for (int k=0;k<15;k++) { float s=fsin(a->phase+(bone[k].up>8||(bone[k].up>1)?.12f:0)); float bend=(k==10||k==13)?-(s<0?-s:s)*bone[k].a:s*bone[k].a; joint(j,bone[k].x,bone[k].y,bone[k].z,bend*(1/360.f),bone[k].b*(1/360.f)); mulj(w[k],j,bone[k].up<0?m:w[bone[k].up]); tofix(mp,w[k]); matrix(mp++,0,0,1); verts(part[bone[k].kind],32,0); CALL(l_part); pop(); } } modes(G_LIGHT,0);
	/* shadows on the ground */ SYNC(); cc_glow(); prim(0x000000ff); envc(0x000000ff); other(0,1,1,0,RM_XLU); texture(t_glow,I,1,32,32,0,0); for (int i=0;i<nact;i++) { Actor* a=&act[i]; if (!visible(a->x,a->z,60,far)) continue; float h=ground(a->x,a->y,a->z,0)+4; Vtx* v=vp; for (int k=0;k<4;k++,vp++) { vp->x=a->x+(k&1?45:-45); vp->z=a->z+(k&2?45:-45); vp->y=h; vp->s=k&1?1023:0; vp->t=k&2?1023:0; *(u32*)vp->c=0x000000b0; } verts(v,4,0); tri2(0,2,1,1,2,3); } }
typedef struct { float x,y,z,vx,vy,vz,life; u32 c; } Spark; static Spark sp[320]; static int nsp;
static void sparks(void) { for (int i=0;i<nsp;i++) { Spark* p=&sp[i]; p->life-=.02f; if (p->life<=0) { Actor* a=&act[rnd()%(nact?nact:1)]; p->x=a->x; p->y=a->y+60; p->z=a->z; p->vx=(rn()-.5f)*24; p->vz=(rn()-.5f)*24; p->vy=rn()*30; p->life=.5f+rn()*.5f; p->c=rnd()&1?0xffc04000:0x60a0ff00; } p->x+=p->vx; p->y+=p->vy; p->z+=p->vz; p->vy-=1.6f; float h=ground(p->x,p->y,p->z,0); if (p->y<h) { p->y=h; p->vy*=-.6f; } }
	setup3d(0); modes(G_CULLB,0); cc_glow(); other(0,1,1,0,RM_XLU); texture(t_glow,I,1,32,32,0,0); for (int i=0;i<nsp;i++) { Spark* p=&sp[i]; if (!visible(p->x,p->z,60,4000)) continue; if ((i&15)==0) { SYNC(); prim(p->c|255); envc(0xff2000ff); } float w=24+(1-p->life)*50; Vtx* v=vp; for (int k=0;k<4;k++,vp++) { float s=k&1?w:-w; vp->x=p->x-cx*s; vp->z=p->z+sx*s; vp->y=p->y+(k&2?-w:w); vp->s=k&1?1023:0; vp->t=k&2?1023:0; *(u32*)vp->c=0xffffff00|(int)(p->life*255); } verts(v,4,0); tri2(0,2,1,1,2,3); } }
static void flames(u32 t,int n) { static int last=-1,k; if ((int)(t/3)!=last) { last=t/3; k=(k+1)&3; unpack(t_anim[k],packed[last&7],2048); flush(t_anim[k],2048); unpack(t_anim[(k+1)&3],packed[(last+3)&7],2048); flush(t_anim[(k+1)&3],2048); }
	SYNC(); texon(1); modes(0xffffff,G_SHADE|G_SMOOTH|G_ZBUF); other(1,1,1,1,RM_XLU&~0u); cc_mul2(); prim(0xffffffd0); palette(p_anim,256); for (int i=0;i<n;i++) { texture(t_anim[(k+(i&1))&3],CI,1,64,32,0,0); float a=i*2.39f/6.2832f,r=200+i*36,x=fsin(a)*r,z=fcos(a)*r,h=ground(x,2000,z,0),w=90+i*3; Vtx* v=vp; for (int q=0;q<4;q++,vp++) { float s=q&1?w:-w; vp->x=x-cx*s; vp->z=z+sx*s; vp->y=h+(q&2?-20:w*2.2f+fsin(t*.03f+i)*20); vp->s=q&1?2047:0; vp->t=q&2?1023:0; *(u32*)vp->c=0xffffffff; } verts(v,4,0); tri2(0,2,1,1,2,3); } SYNC(); C(0xE3001001,0); }
static void text(int x,int y,int s,u32 c,const char* t) { SYNC(); cc_text(); other(0,0,0,0,RM_XLU0); prim(c); texture(t_font,I,0,64,96,0,0); for (;*t;t++,x+=7*s) { int q=*t-32; if (q<=0||q>63) continue; rect(x,y,x+8*s,y+12*s,(q&7)*8*32,(q>>3)*12*32,1024/s,1024/s); } }
static char* num(char* p,int v,int w) { p+=w; char* e=p; *p=0; do { *--p='0'+v%10; v/=10; w--; } while (v&&w>0); while (w-->0) *--p=' '; return e; }
static void hud(u32 t) { SYNC(); texon(1); modes(0xffffff,0); C(0xE3000A01,0); cc_modulate(); other(0,0,1,0,RM_XLU0); for (int i=0;i<10;i++) { texture(t_cloth[i&3],RGBA,2,32,32,0,0); prim(0xffffffff); rect(16+i*18,10,32+i*18,26,0,0,2048,2048); } SYNC(); combine(ZERO,ZERO,ZERO,PRIM,7,7,7,PRIM,ZERO,ZERO,ZERO,PRIM,7,7,7,PRIM); for (int i=0;i<4;i++) { prim(0x00000080); fill(16+i*74,216,84+i*74,226); prim(0x40ff40c0-i*0x18200000); fill(17+i*74,217,17+i*74+(int)(33+fsin(t*.004f+i*.2f)*32),225); } }

/* ---- sound: 24 voices, unpacked, resampled and mixed by the sound microcode ---- */
#define VOICES 24
static u32 au_data[64] ALIGN16,ucode[1024] ALIGN16,gf_data[512] ALIGN16; static s16 book[4*16] ALIGN16; static u8 wave[6][9*160] ALIGN16; static s16 pcm[3][480*2] ALIGN16; static struct { s16 a[40]; } vst[VOICES][3] ALIGN16; static G al[2][1400] ALIGN16; static struct { int pos,wave,step,vol,pan,rate; } vo[VOICES]; static u8 vo0[sizeof vo]; static int ab,pb,pfull; static u32 seqt;
static void sounds(void) { au_data[0]=1; au_data[0x28/4]=0x1e24138c; au_data[0x30/4]=0xf0000f00; for (int i=0;i<16;i++) book[16+i]=i<8?0:1024>>(i-8); for (int i=0;i<8;i++) book[i]=0,book[8+i]=0;
	for (int w=0;w<6;w++) for (int b=0;b<160;b++) { u8* o=&wave[w][b*9]; *o++=(w==5?10:11)<<4; for (int i=0;i<16;i++) { float p=(b*16+i)*(w+2)/64.f; p-=(int)p; float v=w==5?rn()*2-1:w&1?msin(p)*.8f:(p<.5f?.5f:-.5f)+msin(p)*.3f; int n=(int)(v*7)&15; if (i&1) *o++|=n; else *o=n<<4; } }
	for (int i=0;i<VOICES;i++) { vo[i].wave=i%6; vo[i].step=5+i%6; vo[i].vol=1200; vo[i].pan=i*5; } }
static int sound(void) { /* the list for one picture time: 3 rounds of 160 samples */ G* save=g; g=al[ab]; seqt++; static const u8 st[12]={5,6,7,8,9,10,10,9,8,7,6,5};
	for (int i=0;i<VOICES;i++) { if ((seqt+i*7)%(20+i%5*8)==0) { vo[i].step=st[(seqt/20+i*5)%12]; vo[i].vol=(i%6==5?900:1900); vo[i].rate=i%6==5?80:30; vo[i].pos=0; } vo[i].vol-=vo[i].rate*vo[i].vol>>11; }
	C(0x07000000,0); for (int c=0;c<3;c++) { C(0x02000440,0x500); C(0x0B000080,PHYS(book)); for (int i=0;i<VOICES;i++) { int first=c==0&&vo[i].pos==0,n=vo[i].step; int fl=first?1:0;
			if (vo[i].pos+n>160) vo[i].pos=0; C(0x08000000|0x2b0,(0x00000000)|((n*9+7+8)&~7)); u32 src=PHYS(wave[vo[i].wave]+vo[i].pos*9); C(0x04000000,src&~7); C(0x08000000|(0x2b0+(src&7)),n*32); C(0x01000000|fl<<16,PHYS(&vst[i][0])); vo[i].pos+=n;
			C(0x08000000|0x20,0x170<<16|0x140); C(0x05000000|fl<<16|(n*0x8000/10&0xffff),PHYS(&vst[i][1])); if (fl) { C(0x09060000|(vo[i].vol*(127-vo[i].pan)>>7),0); C(0x09040000|(vo[i].vol*vo[i].pan>>7),0); } C(0x09020000|(vo[i].vol*(127-vo[i].pan)>>7),0x00010000); C(0x09000000|(vo[i].vol*vo[i].pan>>7),0x00010000); C(0x09080000|0x7000,0x2000);
			C(0x08000000|0x170,0x440<<16|0x140); C(0x08080000|0x580,0x6c0<<16|0x800); C(0x03000000|fl<<16|8<<16,PHYS(&vst[i][2])); }
		C(0x08000000,0x140); C(0x0C002000,0x6c0<<16|0x440); C(0x0C002000,0x800<<16|0x580); C(0x08000000,0x280); C(0x0D000000,0x440<<16|0x580); C(0x06000000,PHYS(pcm[pb]+c*320)); }
	int n=g-al[ab]; g=save; flush(al[ab],n*8); return n; }

/* ---- the graphics and sound chip's tasks ---- */
static void task(int type,const void* data,u32 dsize,const void* list,u32 lsize) { static u32 t[16] ALIGN16; t[0]=type; t[1]=0; t[2]=PHYS(ucode); t[3]=0xd0; t[4]=PHYS(ucode); t[5]=0x1000; t[6]=PHYS(data); t[7]=dsize; t[8]=t[9]=t[10]=t[11]=0; t[12]=PHYS(list); t[13]=lsize; t[14]=t[15]=0; flush(t,64);
	while (!(IO(0x4040010)&1)); IO(0x4040000)=0xFC0; IO(0x4040004)=PHYS(t); IO(0x4040008)=63; while (IO(0x4040018)&1); IO(0x4080000)=0; IO(0x4040010)=0x00000125|0x2B00*0; }
static u32 vis0(int y0,int h,int w,int sd) { /* screen part for a view */ static Vtx dummy; (void)dummy; (void)y0;(void)h;(void)w;(void)sd; return 0; }
static s16 vps[4][8] ALIGN16; static void viewport(int k,int x,int y,int w,int h) { s16* v=vps[k]; v[0]=w*2; v[1]=h*2; v[2]=511; v[3]=0; v[4]=(x*2+w)*2; v[5]=(y*2+h)*2; v[6]=511; v[7]=0; flush(v,16); C(0xDC080008,PHYS(v)); C(0xED000000|(x*4)<<12|y*4,((x+w)*4)<<12|(y+h)*4); (void)vis0; }
static void ucodes(void) { static const char n[]="RSP Gfx ucode F3DEX       fifo 2.08  Stage Test, only the name for emulators\n"; memcpy((u8*)gf_data+0x100,n,sizeof n); for (int i=0;i<1024;i++) ucode[i]=0; }
/* The real time, seen from inside: the clock some cartridges have. Emulators give it the time of the machine they run on, so it goes on at its own pace when the emulator is slow. -1: no such clock */
static int seconds(void) { static u32 pif[16] ALIGN16; for (int i=0;i<16;i++) pif[i]=0; pif[1]=0x02090702; pif[4]=0x00FE0000; pif[15]=1; flush(pif,64);
	for (int i=0;i<100000&&IO(0x4800018)&3;i++); IO(0x4800000)=PHYS(pif); IO(0x4800010)=0x1FC007C0; for (int i=0;i<100000&&IO(0x4800018)&3;i++); IO(0x4800000)=PHYS(pif); IO(0x4800004)=0x1FC007C0; for (int i=0;i<100000&&IO(0x4800018)&3;i++); IO(0x4800018)=0;
	const volatile u8* p=(const volatile u8*)(PHYS(pif)|0xA0000000); if (p[5]&0xC0) return -1; int c=p[8]; return (c>>4)*10+(c&15); }
/* What a scene took. The scenes are always STEPS steps of the game and one picture each, whatever the speed */
#ifndef CROWDN
#define CROWDN 36
#define SPLITN 240
#endif
#ifndef WAYS2
#define WAYS2 -1
#endif
#define STEPS 300
#define SLOT 630
#define INTRO 240
typedef struct { u32 ticks,pics,secs,sticks,low,check; } Result; static Result res[4];
static u32 mixin(u32 h,const void* p,u32 n) { const u8* b=p; while (n--) h=(h^*b++)*16777619u; return h; }
static void tenth(char* s,u32 v) { num(s,v/10,3); s[3]='.'; s[4]='0'+v%10; s[5]=0; }
/* The score: 1000 times the geometric mean, over the scenes, of real pictures a second divided by the 30 the scenes are made for. 1000 is full speed. Keep this formula: old numbers have to stay comparable. */
#define VERSION 4
#define WANTED 30
static float power(float x,int up) { float l=0,y; /* log2 or 2 to the power, by halving */ if (up) { int n=(int)x; if (x<n) n--; float f=x-n,s=1,b=1.41421356f; for (int i=0;i<20;i++) { f*=2; if (f>=1) { s*=b; f-=1; } b=root(b); } while (n>0) { s*=2; n--; } while (n<0) { s*=.5f; n++; } return s; } while (x>=2) { x*=.5f; l+=1; } while (x<1) { x*=2; l-=1; } y=.5f; for (int i=0;i<20;i++) { x*=x; if (x>=2) { x*=.5f; l+=y; } y*=.5f; } return l; }
typedef struct { u32 magic,version,runs,score,best,check,sum; } Kept; static Kept kept ALIGN16; static u32 lastscore; static int stored;
static void cartram(int write) { IO(0x4600024)=5; IO(0x4600028)=12; IO(0x460002C)=13; IO(0x4600030)=2; flush(&kept,sizeof kept); while (IO(0x4600010)&3); IO(0x4600000)=PHYS(&kept); IO(0x4600004)=0x08000000; if (write) IO(0x4600008)=sizeof kept-1; else IO(0x460000C)=sizeof kept-1; while (IO(0x4600010)&3); flush(&kept,sizeof kept); }
static u32 keptsum(void) { return mixin(2166136261u,&kept,sizeof kept-4); }
static void load(void) { cartram(0); if (kept.magic!=0x42454E43||kept.version!=VERSION||kept.sum!=keptsum()) memset(&kept,0,sizeof kept); lastscore=kept.score; }
static void finish(void) { float l=0; u32 h=2166136261u; int ok=1; for (int i=0;i<4;i++) { h=mixin(h,&res[i].check,4); if (res[i].secs) l+=power((float)res[i].pics/res[i].secs/WANTED,0); else ok=0; } kept.magic=0x42454E43; kept.version=VERSION; kept.check=h; kept.runs++; kept.score=ok?(u32)(power(l*.25f,1)*1000+.5f):0; if (kept.score>kept.best) kept.best=kept.score; kept.sum=keptsum(); cartram(1); stored=1; }
static void page(void) { SYNC(); combine(ZERO,ZERO,ZERO,PRIM,7,7,7,PRIM,ZERO,ZERO,ZERO,PRIM,7,7,7,PRIM); C(0xE3000A01,0); other(0,0,0,0,RM_XLU0); prim(0x10182cff); fill(0,0,319,239); text(20,18,2,0xffffffff,"N64 BENCHMARK"); text(216,24,1,0xa0a0a0ff,"VERSION 4"); }
static void line(int y,const char* what,u32 v) { char s[16]; text(20,y,1,0xa0a0a0ff,what); num(s,v,5); text(132,y,1,0xffffffff,v?s:"   --"); }
static void intro(void) { page(); text(20,60,1,0xffffffff,"FOUR SCENES, ABOUT 46 SECONDS."); text(20,76,1,0xffffffff,"IT PLAYS BY ITSELF AND SHOWS ITS"); text(20,88,1,0xffffffff,"NUMBERS AT THE END."); line(120,"RUNS SO FAR",kept.runs); line(136,"LAST SCORE",kept.score); line(152,"BEST SCORE",kept.best); }
static void results(const char* const* name) { char s[40]; page(); text(20,50,1,0xa0a0a0ff,"SCENE    REAL FPS LOWEST SPEED GAME FPS");
	for (int i=0;i<4;i++) { Result* q=&res[i]; int y=66+i*14; text(20,y,1,0xffffffff,name[i]); if (q->secs) { tenth(s,q->pics*10/q->secs); text(97,y,1,0xffe060ff,s); num(s,q->low,3); text(160,y,1,0xffffffff,s); num(s,(q->sticks*100/q->secs+30)/60,4); s[4]='%'; s[5]=0; text(195,y,1,0xffffffff,s); } else text(83,y,1,0xffe060ff,"NO CLOCK"); tenth(s,STEPS*600/q->ticks); text(251,y,1,0xffffffff,s); }
	text(20,134,2,0xffffffff,"SCORE"); num(s,kept.score,5); text(97,134,2,0xffe060ff,kept.score?s:"   --"); text(195,132,1,0xa0a0a0ff,"FULL SPEED"); text(195,144,1,0xa0a0a0ff,"IS 1000");
	line(166,"LAST TIME",lastscore); line(180,"BEST SCORE",kept.best); text(20,194,1,0xa0a0a0ff,"SAME RUN CHECK"); for (int i=0;i<8;i++) s[i]="0123456789ABCDEF"[kept.check>>(28-i*4)&15]; s[8]=0; text(132,194,1,0xffffffff,s);
	text(20,214,1,0xa0a0a0ff,"FINISHED. THESE NUMBERS STAY HERE."); }
/* for measuring from outside: scene, step, pictures counted, ticks, average and worst busy time of the processor (parts in 1000 of the time of a picture), orders, points and matrices */
volatile struct { char mark[8]; u32 v[12]; } stat ALIGN16={"HARDSTAT"};
static u32 count(void) { u32 c; __asm__ volatile("mfc0 %0,$9":"=r"(c)); return c; }
static void tally(int part,u32 step,u32 busy,int orders,int points,int mats) { static u32 sum,n,lt; busy/=1562; stat.v[0]=part; stat.v[1]=step; if (step>30&&step<STEPS-5) { sum+=busy; n++; stat.v[2]=n; stat.v[3]+=ticks-lt; stat.v[4]=sum/n; if (busy>stat.v[5]) stat.v[5]=busy; if (orders>stat.v[6]) stat.v[6]=orders; if (points>stat.v[7]) stat.v[7]=points; if (mats>stat.v[8]) stat.v[8]=mats; } lt=ticks; flush(&stat,sizeof stat); }
int main(void) {
	for (u32 a=0x80000000;a<=0x80000180;a+=0x80) for (int i=0;i<4;i++) ((vu32*)a)[i]=vec[i];
	for (int i=0;i<1024;i++) sint[i]=msin(i/1024.f); pictures(); world(); lists(); blocks(); forest(); growth(); stones(); sounds(); memcpy(vo0,vo,sizeof vo); ucodes(); load();
	IO(0x4400000)=0x3206; /* not interlaced */ IO(0x4400004)=PHYS(fb[0]); IO(0x4400008)=320; IO(0x440000C)=2; IO(0x4400014)=0x3E52239; IO(0x4400018)=525; IO(0x440001C)=0xC15; IO(0x4400020)=0x0C150C15; IO(0x4400024)=0x6C02EC; IO(0x4400028)=0x2501FF; IO(0x440002C)=0xE0204; IO(0x4400030)=0x200; IO(0x4400034)=0x400;
	IO(0x4500008)=1; IO(0x4500010)=48681812/28800-1; IO(0x4500014)=15; IO(0x430000C)=0xAAA; irqset(0x34000401|0x20000000);
	static const char* const name[4]={"WORLD","CROWD","EFFECTS","SPLIT"}; int part=PART<0?0:PART,cur=-1,b=0,f=0,done=0,sec=-1,inair=0; u32 start=ticks,drawn=0,last=ticks,step=0,e0=0,ep=0,et=0;
	for (;;) { u32 c0=count();
		int show=PART<0&&cur<0&&ticks<INTRO; if (!done&&!show&&(cur<0||(step>=STEPS&&(PART>=0||ticks-start>=SLOT)))) { if (cur>=0&&PART<0&&++part==4) { part=3; done=1; finish(); } if (!done) { cur=part; start=ticks; drawn=0; step=0; sec=-2; rs=7; memset(act,0,sizeof act); memset(sp,0,sizeof sp); actors(part==0?16:part==1?CROWDN:part==2?16:8); nsp=part==2?250:part==1?80:0; for (int i=0;i<nsp;i++) sp[i].life=rn()*.5f; fset=0; seqt=0; memcpy(vo,vo0,sizeof vo); } }
		/* game step; after the last one the scene stands still until its time is over */ u32 t=step*2; if (!show&&step<STEPS) { for (int i=0;i<nact;i++) act[i].think(&act[i]); if (!(step&1)) ways(); flags(t); if (part==WAYS2) ways(); }
		/* pictures: list for this step */ g=dl[b]; mp=mt[b]; vp=dv[b]; shown=0; G* top=g; C(0xDB060000,0); C(0xE7000000,0); C(0xFF10013F,PHYS(fb[f])); C(0xFE000000,PHYS(zb)); C(0xEF300000,0); C(0xED000000,(320*4)<<12|240*4); C(0xFF10013F,PHYS(zb)); C(0xF7000000,0xFFFCFFFC); fill(0,0,319,239); SYNC(); C(0xFF10013F,PHYS(fb[f])); C(0xF7000000,0x7bdd7bdd); fill(0,0,319,239);
		if (show) intro(); else if (done) results(name); else { int views=part==3?4:1; for (int k=0;k<views;k++) { Actor* a=&act[k]; if (views==1) viewport(0,0,0,320,240); else viewport(k,(k&1)*160,(k>>1)*120,159,119); float yaw=views==1?t*.0006f:a->yaw,dist=part==1?620:views==1?700:330,x=(part==1?0:a->x)-fsin(yaw)*dist,z=(part==1?0:a->z)-fcos(yaw)*dist; float h=ground(x,3000,z,0),y=a->y+230; if (part==1) y=ground(0,3000,0,0)+260; if (y<h+90) y=h+90; camera(x,y,z,yaw,.045f,1.333f); float far=views==1?(part==0?8000:part==1?6000:4800):3200; drawsky(); clouds_=part!=3; nstone=STONES; drawland(far,t); trees(part==2?200:part==3?SPLITN:900,far); figures(far); drawflags(far); if (part==2) flames(t,52); if (nsp) sparks(); }
		if (views>1) { C(0xED000000,(320*4)<<12|240*4); } hud(t); { char s[24]; text(20,196,2,0xffffffff,name[part]); num(s,part+1,1); memcpy(s+1," OF 4",6); text(222,196,2,0xffe060ff,s); } }
		SYNC(); C(0xE9000000,0); C(0xDF000000,0); flush(top,(u8*)g-(u8*)top); flush(mt[b],(u8*)mp-(u8*)mt[b]); flush(dv[b],(u8*)vp-(u8*)dv[b]);
		c0=count()-c0; /* sound first, then the picture; both chips report back */ { int due=1; if (part>=0) due=2; for (int k=0;k<due;k++) { int n=sound(); task(2,au_data,0x800,al[ab],n*8); await(M_SP); ab^=1; for (;;) { if (!(IO(0x450000C)&0x80000000)) break; await(M_AI); } IO(0x4500000)=PHYS(pcm[pb]); IO(0x4500004)=480*4; pb=(pb+1)%3; (void)pfull; (void)inair; } }
		task(1,gf_data,0x800,top,(u8*)g-(u8*)top); await(M_SP); await(M_DP); tally(part,step,c0,g-top,vp-dv[b],mp-mt[b]);
		vi_next=PHYS(fb[f]); f=(f+1)%3; b^=1; while (ticks-last<2) await(M_VI); last=ticks;
		if (step<STEPS&&!done&&!show) { drawn++; step++; Result* q=&res[part]; int c=seconds(); if (sec==-2) { *q=(Result){0,0,0,0,999,0}; sec=c; e0=0; }
			else if (c>=0&&c!=sec) { int d=(c-sec+60)%60; sec=c; if (e0) { q->pics+=drawn-ep; q->secs+=d; q->sticks+=ticks-et; if (d==1&&drawn-ep<q->low) q->low=drawn-ep; } e0=1; ep=drawn; et=ticks; }
			if (step==STEPS) { q->ticks=ticks-start; q->check=mixin(mixin(mixin(2166136261u,act,sizeof act),sp,sizeof sp),&seqt,4); if (!q->pics) q->secs=0; if (q->low==999) q->low=0; } }
	}
}
