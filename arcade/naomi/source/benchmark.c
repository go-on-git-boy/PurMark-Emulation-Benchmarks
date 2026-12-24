/* The Dreamcast benchmark for the arcade boards made of the same chips (SYSTEM gives the name). No memory card there, so no clock and nothing is kept.
   "Dreamcast Benchmark": a Dreamcast program that loads the machine like a 3D stage fighting game with 2D fighters:
   a textured 3D stage, big see-through animated sprites that are unpacked and sent to texture memory for every
   animation step, glowing effects over them, bars, music and hit sounds. All pictures and sounds are made by this program.
   Four scenes of 600 steps, one picture a step, 60 a second wanted: STAGE, FIGHT, TEAM, SUPER. Every run is the same.
   Real time comes from the clock of the memory card, which emulators take from the device. */
typedef unsigned u32; typedef volatile unsigned vu32; typedef unsigned short u16; typedef unsigned char u8;
#include "font.h"
#define R(a) (*(vu32*)(a))
#define P(a) R(0xA05F8000+(a))
int main(void);
void* memset(void* d,int c,u32 n) { u8* p=d; while (n--) *p++=c; return d; }
void* memcpy(void* d,const void* s,u32 n) { u8* p=d; const u8* q=s; while (n--) *p++=*q++; return d; }

/* start (numbers are cut off, not rounded: MAME knows no other way, so only then every emulator counts the same), and an interrupt handler that counts vertical blanks and finished pictures like the console's own library */
__asm__(".section .text.start\n.globl _start\n_start:\n mov.l 1f,r15\n mov.l 4f,r0\n ldc r0,sr\n mov.l 2f,r0\n lds r0,fpscr\n mov.l 5f,r0\n ldc r0,vbr\n mov.l 3f,r0\n jmp @r0\n nop\n.align 2\n"
"1: .long 0x8cff0000\n2: .long 0x000c0001\n3: .long main\n4: .long 0x400000f0\n5: .long vbase\n"
".align 8\nvbase:\n .org vbase+0x100\n bra .\n nop\n .org vbase+0x400\n bra .\n nop\n .org vbase+0x600\n"
#ifdef ELAN
" mov.l 10f,r0\n mov.l @r0,r1\n mov.l r1,@r0\n" /* the second picture chip reports the ends of lists as well, else the interrupt never ends */
#endif
" mov.l 6f,r0\n mov.l @r0,r1\n mov.l r1,@r0\n mov.l 7f,r2\n mov.l @r2,r3\n or r1,r3\n mov.l r3,@r2\n mov #8,r3\n tst r3,r1\n bt 8f\n mov.l 9f,r2\n mov.l @r2,r3\n add #1,r3\n mov.l r3,@r2\n8: rte\n nop\n"
".align 2\n6: .long 0xA05F6900\n7: .long irqs\n9: .long ticks\n"
#ifdef ELAN
"10: .long 0xA25F6900\n"
#endif
".text\n");
volatile u32 irqs, ticks;
static vu32* sq = (vu32*)0xE0000000;
typedef union { u32 u[8]; float f[8]; } W;

static float fsin(float x) { /* period 1 */
	float s=1; if (x<0) { x=-x; s=-1; } x-=(int)x; if (x>=.5f) { x-=.5f; s=-s; } if (x>.25f) x=.5f-x; x*=6.2831853f; float y=x*x;
	return s*x*(1-y*(1/6.f-y*(1/120.f-y/5040.f))); }
static float fcos(float x) { return fsin(x+.25f); }
static float fabsf_(float x) { return x<0?-x:x; }
static float fsqrt_(float x) { return __builtin_sqrtf(x); }
static u32 rs=1; static u32 rnd(void) { rs=rs*1103515245u+12345u; return rs>>8; }
static float rn(void) { return (rnd()&0xffff)*(1/65536.f); }

/* ---- tile accelerator ---- */
static u32 npoly; static u32 ending; /* which list ends next */
#ifdef ELAN
static inline void send(const u32* d) { for (int i=0;i<8;i++) sq[i]=d[i]; __asm__ volatile("pref @%0"::"r"(sq)); sq+=8; }
#else
static inline void send(const u32* d) { for (int i=0;i<8;i++) sq[i]=d[i]; __asm__ volatile("pref @%0"::"r"(sq)); sq=(vu32*)(0xE0000000|(((u32)sq+32)&0x3f)); }
#endif
enum { OPAQUE=0, SEETHROUGH=2, CUTOUT=4 };
static void hdr(int list,int src,int dst,int depth,int write,u32 tcw,int us,int vs,int cull) {
	W w; w.u[0]=0x80000002|(list<<24)|(tcw?8:0); w.u[1]=((u32)depth<<29)|(cull<<27)|(write?0:1<<26);
	w.u[2]=((u32)src<<29)|(dst<<26)|(2<<22)|(list!=OPAQUE?1<<20:0)|(1<<13)|((list==OPAQUE?1:3)<<6)|(us<<3)|vs; w.u[3]=tcw; w.u[4]=w.u[5]=w.u[6]=w.u[7]=0; send(w.u); }
static void vtx(float x,float y,float z,float u,float v,u32 c,int end) { W w; w.u[0]=end?0xF0000000:0xE0000000; w.f[1]=x;w.f[2]=y;w.f[3]=z;w.f[4]=u;w.f[5]=v;w.u[6]=c;w.u[7]=0; send(w.u); }
static void quad(float x,float y,float w,float h,float z,float u0,float v0,float u1,float v1,u32 a,u32 b) {
	vtx(x,y+h,z,u0,v1,b,0); vtx(x,y,z,u0,v0,a,0); vtx(x+w,y+h,z,u1,v1,b,0); vtx(x+w,y,z,u1,v0,a,1); npoly+=2; }
static void eol(void) { W w={{0}}; send(w.u);
#ifdef ELAN
	w.u[0]=0x08000E00; w.u[3]=ending; send(w.u); /* the chip waits here until the picture chip has the whole list */
#endif
	}

/* ---- textures ---- */
#define VR 0xA4000000u /* 64-bit area */
#define TX_ROCK 0x600000u
#define TX_WALL 0x620000u
#define TX_SKY  0x640000u
#define TX_GLOW 0x660000u
#define TX_FONT 0x668000u
#define TX_MAN  0x680000u /* 8 of 256x256, 8 bits */
#define TX_PARK(i) ((i)<64?0x400000u+(i)*0x8000u:0x700000u+((i)-64)*0x8000u) /* 88 of 128x128 for the harder levels, 8 more that can be seen through */
#define PIECES 88
#define T565(a) ((1u<<27)|((a)>>3))
#define T4444(a) ((2u<<27)|((a)>>3))
#define T8(a,pal) ((6u<<27)|((pal)<<25)|((a)>>3))
static u16 tw[256]; static u32 twid(int x,int y) { return tw[y]|(tw[x]<<1); }
static float hash(int x,int y) { u32 h=x*374761393u+y*668265263u; h=(h^(h>>13))*1274126177u; return ((h^(h>>16))&0xffff)*(1/65536.f); }
static float noise(float x,float y,int m) { int i=(int)x,j=(int)y; float a=x-i,b=y-j; a=a*a*(3-2*a); b=b*b*(3-2*b);
	#define H(p,q) hash((p)&(m-1),(q)&(m-1))
	return (H(i,j)*(1-a)+H(i+1,j)*a)*(1-b)+(H(i,j+1)*(1-a)+H(i+1,j+1)*a)*b; }
static u32 c565(float r,float g,float b) { int R=r*31,G=g*63,B=b*31; if (R>31)R=31; if (G>63)G=63; if (B>31)B=31; if(R<0)R=0; if(G<0)G=0; if(B<0)B=0; return (R<<11)|(G<<5)|B; }
static void put16(u32 t,int x,int y,u32 c) { *(volatile u16*)(VR+t+twid(x,y)*2)=c; }
static void textures(void) {
	for (int i=0;i<256;i++) { u32 r=0; for (int b=0;b<8;b++) if (i>>b&1) r|=1<<(2*b); tw[i]=r; }
	for (int y=0;y<256;y++) for (int x=0;x<256;x++) {
		float n=noise(x/16.f,y/16.f,16)*.6f+noise(x/4.f,y/4.f,64)*.4f; int j=((x&63)<2||(y&63)<2); float k=j?.35f:.6f+n*.4f;
		put16(TX_ROCK,x,y,c565(k*.75f,k*.62f,k*.5f));
		int row=y>>5, off=(row&1)*32; j=((y&31)<3||((x+off)&63)<3); k=j?.25f:.45f+n*.5f; put16(TX_WALL,x,y,c565(k*.55f,k*.65f,k*.9f));
		float v=y/256.f; float cl=noise(x/32.f,y/12.f,8)*.6f+noise(x/8.f,y/4.f,32)*.4f; cl=(cl-.45f)*2.2f; if (cl<0) cl=0; cl*=1-v*.6f;
		put16(TX_SKY,x,y,c565(.10f+.75f*v+cl*.4f,.16f+.35f*v+cl*.35f,.45f+.10f*v+cl*.3f)); }
	for (int y=0;y<128;y++) for (int x=0;x<128;x++) { float a=(x-63.5f)/64,b=(y-63.5f)/64,d=1-fsqrt_(a*a+b*b); if (d<0) d=0; d*=d; int i=d*15.9f; put16(TX_GLOW,x,y,(i<<12)|0xfff); }
	for (int y=0;y<128;y++) for (int x=0;x<128;x++) { int g=(y>>4)*8; int on=0; if (x<64&&g+7<64) { int gy=y&15; on=gy<12?font[g+(x>>3)][gy]>>(x&7)&1:0; } put16(TX_FONT,x,y,on?0xffff:0x0fff); } }

/* ---- fighters: drawn once from round limbs, packed, then unpacked for every step like the real thing ---- */
#define FR 12 /* steps of a move */
#define FW 256
#define FH 256
static u8 pack[2][FR][30000]; static u8 big[FW*FH]; static u8 un[FW*FH] __attribute__((aligned(32)));
static void limb(float x0,float y0,float x1,float y1,float r0,float r1,int col) {
	float mr=r0>r1?r0:r1; int ax=(x0<x1?x0:x1)-mr-1,bx=(x0>x1?x0:x1)+mr+1,ay=(y0<y1?y0:y1)-mr-1,by=(y0>y1?y0:y1)+mr+1;
	if (ax<0)ax=0; if (ay<0)ay=0; if (bx>FW-1)bx=FW-1; if (by>FH-1)by=FH-1; float dx=x1-x0,dy=y1-y0,l=dx*dx+dy*dy+.01f; l=1/l;
	for (int y=ay;y<=by;y++) for (int x=ax;x<=bx;x++) { float t=((x-x0)*dx+(y-y0)*dy)*l; if (t<0)t=0; if (t>1)t=1; float px=x-x0-dx*t,py=y-y0-dy*t,r=r0+(r1-r0)*t,d=px*px+py*py; if (d>r*r) continue;
		float q=d/(r*r); int s=q>.80f?0:1+(int)((1-q)*5.f+(-px-py)/r*3.f+4.f); if (s<0)s=1; if (s>14)s=14; big[y*FW+x]=col*16+s+1; } }
static void fighters(void) {
	for (int k=0;k<2;k++) for (int f=0;f<FR;f++) { memset(big,0,sizeof big); float a=f/(float)FR,s=fsin(a),c=fcos(a),p=s>0?s:0,q=s<0?-s:0; float B=k?1.18f:1; float hx=120+c*6,hy=150+fabsf_(s)*5,sx=hx+14+p*12,sy=hy-62;
		limb(hx-8,hy,hx-34-q*10,hy+44,15*B,12*B,2); limb(hx-34-q*10,hy+44,hx-44,hy+90,12*B,9*B,1); limb(hx-46,hy+94,hx-24,hy+97,9*B,7*B,3);
		limb(sx-10,sy+4,sx-34-c*8,sy+26,11*B,9*B,3); limb(sx-34-c*8,sy+26,sx-8+c*10,sy+34+s*8,9*B,8*B,1);
		limb(hx,hy,sx,sy,20*B,26*B,1); limb(hx-2,hy-2,hx+12,hy-2,18*B,17*B,2); limb(sx-6,sy+6,sx+12,sy+20,13*B,10*B,3);
		limb(sx+8,sy-34,sx+10,sy-28,17*B,15*B,0); limb(sx-2,sy-44,sx+20,sy-42,10*B,8*B,3); limb(sx+6,sy-46,sx-26-c*10,sy-34+s*14,7*B,3*B,3); big[(int)(sy-32)*FW+(int)(sx+18)]=1;
		limb(hx+6,hy,hx+34+q*30,hy+38-q*34,15*B,12*B,2); limb(hx+34+q*30,hy+38-q*34,hx+40+q*78,hy+88-q*70,12*B,9*B,1); limb(hx+40+q*78,hy+93-q*72,hx+60+q*76,hy+95-q*80,9*B,7*B,3);
		limb(sx+8,sy+4,sx+34+p*22,sy+20-p*12,12*B,10*B,3); limb(sx+34+p*22,sy+20-p*12,sx+48+p*52,sy-4-p*4,10*B,8*B,1); limb(sx+50+p*54,sy-6-p*4,sx+56+p*54,sy-6-p*4,12*B,11*B,0);
		u8* o=pack[k][f]; int n=0; for (int i=0;i<FW*FH;) { u8 v=big[i]; int r=1; while (r<255&&i+r<FW*FH&&big[i+r]==v) r++; if (n>29996) break; o[n++]=r; o[n++]=v; i+=r; } o[n++]=0; } }
static void palettes(void) { P(0x108)=2; static const u8 base[2][4][3]={{{15,11,8},{3,7,15},{14,13,12},{15,3,3}},{{12,15,9},{15,9,2},{7,3,12},{3,13,9}}};
	for (int k=0;k<2;k++) for (int i=0;i<256;i++) { int c=(i-1)>>4&3,s=(i-1)&15; u32 v=0; if (i) { if (s==0) v=0xE112; else { int l=s*17+20; int q[3]; for (int j=0;j<3;j++) { q[j]=base[k][c][j]*l>>7; if (s>12) q[j]+=(s-12)*2; if (q[j]>15) q[j]=15; } v=0xF000|(q[0]<<8)|(q[1]<<4)|q[2]; } } R(0xA05F9000+(k*256+i)*4)=v; } }
static void unpack(int k,int f,u32 t) { /* unpack, then twiddle into texture memory */
	const u8* s=pack[k][f]; u8* d=un; int r; while ((r=*s++)) { u8 v=*s++; do *d++=v; while (--r); }
	volatile u16* o=(volatile u16*)(VR+t); for (int y=0;y<FH;y+=2) for (int x=0;x<FW;x++) { u32 i=(tw[y]|(tw[x]<<1))>>1; o[i]=un[y*FW+x]|(un[y*FW+FW+x]<<8); } }

/* ---- 3D stage ---- */
typedef struct { float x,y,z,u,v,nx,ny,nz; } V;
typedef struct { float x,y,z,u,v; u32 c; int ok; } O;
static V gv[33*25]; static V cv[14][9*13]; static V sv[17*9]; static V rv[5][13*9]; static O out[33*25];
static float M[12]; static float back=1; /* less: further behind than it is */
static void view(float cx,float cy,float cz,float yaw,float pitch) { float s=fsin(yaw),c=fcos(yaw),sp=fsin(pitch),cp=fcos(pitch);
	float r[3][3]={{c,0,-s},{s*sp,cp,c*sp},{s*cp,-sp,c*cp}}; for (int i=0;i<3;i++) { for (int j=0;j<3;j++) M[i*4+j]=r[i][j]; M[i*4+3]=-(r[i][0]*cx+r[i][1]*cy+r[i][2]*cz); } }
#define MA(a,b,c) __builtin_fmaf(a,b,c) /* the processor's multiply and add: only for the picture, since some emulators round it differently */
static void grid(const V* v,int w,int h,float px,float py,float pz,float rs_,float rc,u32 tcw,float bright,int lit) {
	O* o=out; for (int i=0;i<w*h;i++,v++,o++) { float X=v->x*rc+v->z*rs_+px,Y=v->y+py,Z=-v->x*rs_+v->z*rc+pz; float x=MA(M[0],X,MA(M[1],Y,MA(M[2],Z,M[3]))),y=MA(M[4],X,MA(M[5],Y,MA(M[6],Z,M[7]))),z=MA(M[8],X,MA(M[9],Y,MA(M[10],Z,M[11])));
		o->ok=z>.3f; if (!o->ok) continue; float iz=1/z; o->x=320+x*iz*560; o->y=240-y*iz*560; o->z=iz*back; o->u=v->u; o->v=v->v; float l=bright;
		if (lit) { float nx=v->nx*rc+v->nz*rs_,nz=-v->nx*rs_+v->nz*rc; float d=nx*.5f+v->ny*.7f-nz*.5f; d=d<0?0:d; float e=nx*-.8f+v->ny*.2f-nz*.55f; e=e<0?0:e; l=bright*(.35f+.6f*d+.2f*e*e); if (l>1) l=1; } int k=l*255; o->c=0xff000000|(k<<16)|(k<<8)|k; }
	hdr(OPAQUE,1,0,6,1,tcw,5,5,0);
	for (int y=0;y<h-1;y++) { const O* a=out+y*w,*b=a+w; int run=0; for (int x=0;x<w;x++) { int ok=a[x].ok&&b[x].ok; if (!ok) { run=0; continue; } int next=x<w-1&&a[x+1].ok&&b[x+1].ok; if (!run&&!next) continue; vtx(b[x].x,b[x].y,b[x].z,b[x].u,b[x].v,b[x].c,0); vtx(a[x].x,a[x].y,a[x].z,a[x].u,a[x].v,a[x].c,!next); run++; npoly+=2; } } }
static void stage(void) {
	for (int y=0;y<25;y++) for (int x=0;x<33;x++) { V* v=&gv[y*33+x]; v->x=(x-16)*1.0f; v->z=y*1.0f-5.5f; v->y=(x>2&&x<30&&y<18)?0:noise(x*.4f+3,y*.4f+3,64)*1.6f-.3f; v->u=x*.5f; v->v=y*.5f; }
	for (int k=0;k<14;k++) for (int y=0;y<13;y++) for (int x=0;x<9;x++) { V* v=&cv[k][y*9+x]; float a=x/8.f,r=.55f-(y>1&&y<11)*.12f; if (y==12) r=.1f; v->nx=fcos(a); v->nz=fsin(a); v->ny=0; v->x=v->nx*r; v->z=v->nz*r; v->y=6-y*.5f; v->u=x*.25f; v->v=y*.25f; }
	for (int y=0;y<9;y++) for (int x=0;x<17;x++) { V* v=&sv[y*17+x]; float a=(x-8)/8.f*.32f+.25f; v->x=fcos(a)*40; v->z=fsin(a)*40; v->y=26-y*3.6f; v->u=x*.25f; v->v=y/8.f*.98f+.01f; }
	for (int k=0;k<5;k++) for (int y=0;y<9;y++) for (int x=0;x<13;x++) { V* v=&rv[k][y*13+x]; float a=x/12.f,b=y/8.f*.5f,r=.8f+hash(x%12+k*17,y)*.35f; v->nx=fsin(b)*fcos(a); v->nz=fsin(b)*fsin(a); v->ny=fcos(b); v->x=v->nx*r; v->y=v->ny*r; v->z=v->nz*r; v->u=x*.25f; v->v=y*.25f; } }


/* ---- levels 2 and 3: a park made of very many small pieces, each one with its own picture and settings, sent one by one like in the games of that time ---- */
#define CELLS 32 /* squares of 4 by 4 from -64 to 64 */
typedef struct { float x,y,z,u,v; u32 c; } PV;
typedef struct { u32 mode,tcw; u16 first,n; } Piece; /* mode: 0 solid, 1 with holes, 2 glass; first: counted from the start of the square */
typedef struct { u32 vert,piece; u16 n[3]; } Cell; /* how many pieces: solid, with holes, glass */
static PV pv[310000]; static Piece pc[72000]; static Cell cell[CELLS*CELLS]; static u32 npv,npc,nsent[3];
static PV hold_[4000]; static Piece holdp[400]; static int nhv,nhp; /* see-through ones wait for the end of their square */
static int pick; static float pa[4]; /* turn and place of the thing that is being built */
static PV* piece(int mode,int n) { Piece* p; PV* v; int tx=rnd()%PIECES; if (mode) { p=&holdp[nhp++]; v=hold_+nhv; p->first=nhv; nhv+=n; p->tcw=PIECES+(mode==1?rnd()&1:2+rnd()%6); } else { p=&pc[npc++]; v=pv+npv; p->first=npv-pick; npv+=n; p->tcw=tx; } p->mode=mode; p->n=n; return v; }
static void pt(PV* v,float x,float y,float z,float u,float w,float l) { v->x=pa[2]+x*pa[1]+z*pa[0]; v->y=y; v->z=pa[3]-x*pa[0]+z*pa[1]; v->u=u; v->v=w; if (l>1) l=1; int k=l*255; v->c=0xff000000|k<<16|k<<8|k; }
/* a wall from a to b, y from lo to hi, in n parts */
static void side(int mode,float ax,float az,float bx,float bz,float lo,float hi,int n,float l) { PV* v=piece(mode,n*2+2); for (int i=0;i<=n;i++) { float t=i/(float)n,x=ax+(bx-ax)*t,z=az+(bz-az)*t; pt(v++,x,lo,z,t*n*.5f,1,l*.8f); pt(v++,x,hi,z,t*n*.5f,0,l); } }
static void top(float ax,float az,float bx,float bz,float y0,float y1,int n,float l) { PV* v=piece(0,n*2+2); for (int i=0;i<=n;i++) { float t=i/(float)n,z=az+(bz-az)*t,y=y0+(y1-y0)*t; pt(v++,ax,y,z,0,t*n*.5f,l); pt(v++,bx,y,z,1,t*n*.5f,l); } }
static void box(float x,float z,float w,float d,float lo,float hi,int n) { side(0,x-w,z-d,x+w,z-d,lo,hi,n,.95f); side(0,x+w,z-d,x+w,z+d,lo,hi,n,.7f); side(0,x+w,z+d,x-w,z+d,lo,hi,n,.55f); side(0,x-w,z+d,x-w,z-d,lo,hi,n,.8f); top(x-w,z-d,x+w,z+d,hi,hi,n,1); }
static void pole(float x,float z,float r,float lo,float hi) { PV* v=piece(0,10); for (int i=0;i<=4;i++) { float a=i/4.f,s=fsin(a)*r,c=fcos(a)*r; pt(v++,x+c,lo,z+s,a*2,1,.6f-s/r*.3f); pt(v++,x+c,hi,z+s,a*2,0,.6f-s/r*.35f); } }
static void thing(int kind) { switch (kind) {
	case 0: { float h=.4f+rn()*.8f; box(0,0,.5f+rn()*.4f,.5f+rn()*.3f,0,h,1); if (rnd()&1) box(.1f,.1f,.35f,.35f,h,h+.5f,1); break; } /* boxes */
	case 1: top(-.8f,-1,.8f,.2f,0,.9f,2,1); top(-.8f,.2f,.8f,.9f,.9f,.9f,2,.95f); side(0,.8f,.9f,-.8f,.9f,0,.9f,2,.5f); { PV* v=piece(0,3); pt(v,-.8f,0,.2f,0,1,.7f); pt(v+1,-.8f,.9f,.2f,0,0,.8f); pt(v+2,-.8f,0,-1,1,1,.7f); v=piece(0,3); pt(v,.8f,0,-1,0,1,.6f); pt(v+1,.8f,.9f,.2f,1,0,.7f); pt(v+2,.8f,0,.2f,1,1,.6f); } side(0,-.8f,.9f,-.8f,.2f,0,.9f,1,.7f); side(0,.8f,.2f,.8f,.9f,0,.9f,1,.6f); break; /* a ramp */
	case 2: for (int k=0;k<3;k++) { PV* v=piece(0,12); for (int i=0;i<6;i++) { float a=i/5.f*.25f,y=(1-fcos(a))*1.3f,z=fsin(a)*1.3f-.6f; pt(v++,-1.2f+k*.8f,y,z,0,i*.4f,.95f-i*.08f); pt(v++,-.4f+k*.8f,y,z,1,i*.4f,.95f-i*.08f); } } top(-1.2f,.7f,1.2f,1.1f,1.3f,1.3f,3,1); side(0,1.2f,1.1f,-1.2f,1.1f,0,1.3f,3,.5f); for (int k=0;k<3;k++) pole(-1.1f+k*1.1f,1.05f,.04f,1.3f,1.9f); break; /* a quarter pipe */
	case 3: { float h=.35f+rn()*.5f; for (int k=0;k<3;k++) pole(-1.2f+k*1.2f,0,.05f,0,h); side(0,-1.4f,-.05f,1.4f,-.05f,h,h+.1f,4,.9f); side(0,1.4f,.05f,-1.4f,.05f,h,h+.1f,4,.6f); top(-1.4f,-.05f,1.4f,.05f,h+.1f,h+.1f,1,1); break; } /* a rail */
	case 4: for (int k=0;k<4;k++) { side(0,-1.4f+k*.7f,0,-.7f+k*.7f,0,0,.8f,1,.8f); side(0,-1.4f+k*.7f,0,-.7f+k*.7f,0,.8f,1.6f,1,.9f); } side(0,1.4f,.2f,-1.4f,.2f,0,1.6f,4,.5f); top(-1.4f,0,1.4f,.2f,1.6f,1.6f,1,1); break; /* a wall of plates */
	case 5: { float h=2+rn()*3; pole(0,0,.18f,0,h); pole(0,0,.28f,0,.25f); pole(0,0,.28f,h-.25f,h); side(2,-.7f,-.2f,.7f,-.2f,h-1.2f,h-.4f,2,1); break; } /* a mast with a sign */
	case 6: for (int k=0;k<3;k++) { side(1,-1.5f+k,0,-.5f+k,0,0,1.5f,1,.9f); pole(-1.5f+k,0,.04f,0,1.6f); } pole(1.5f,0,.04f,0,1.6f); break; /* a fence */
	default: for (int k=0;k<4;k++) { side(0,-.9f,-.6f+k*.35f,.9f,-.6f+k*.35f,k*.22f,k*.22f+.22f,1,.8f); top(-.9f,-.6f+k*.35f,.9f,-.25f+k*.35f,k*.22f+.22f,k*.22f+.22f,1,1); } side(0,.9f,.8f,-.9f,.8f,0,.88f,2,.5f); } } /* steps */
static int plaza(float x,float z) { return fabsf_(x)<13&&z<-44&&z>-66; } /* room for the fighters */
static void park(void) { static int done; if (done) return; done=1; rs=11; static float base[128*128];
	/* 88 pictures: 11 patterns in 8 colours */
	for (int q=0;q<11;q++) { for (int y=0;y<128;y++) for (int x=0;x<128;x++) { float n=noise(x/16.f+q*8,y/16.f,8)*.5f+noise(x/4.f,y/4.f+q*3,32)*.5f,k; int a=8<<(q&3),b=q&4?a:a*2-1&127,o=q&8?(y/a&1)*a/2:0; int j=(y%a<2)||((x+o)%(b+1)<2); if (q%3==2) j=((x+y)%a<2)||((x-y&127)%a<2); k=j?.3f:.45f+n*.55f; if (q==5) k=.4f+.5f*n*((y>>3&1)?1:.7f); base[y*128+x]=k; }
		for (int c=0;c<8;c++) { float l=.55f+.4f*((c*5+q)%7)/6,r=l*(1+.18f*((c*3+q)%5-2)/2),g=l*(1+.08f*((c*3+q*2)%5-2)/2),b=l*(1-.18f*((c*3+q)%5-2)/2); u32 t=TX_PARK(q*8+c),lut[64]; for (int i=0;i<64;i++) lut[i]=c565(i/63.f*r,i/63.f*g,i/63.f*b); for (int y=0;y<128;y+=2) for (int x=0;x<128;x+=2) { vu32* d=(vu32*)(VR+t+twid(x,y)*2); const float* f=base+y*128+x; d[0]=lut[(int)(f[0]*63)]|lut[(int)(f[128]*63)]<<16; d[1]=lut[(int)(f[1]*63)]|lut[(int)(f[129]*63)]<<16; } } }
	for (int k=0;k<8;k++) for (int y=0;y<128;y++) for (int x=0;x<128;x++) { u32 c; if (k<2) { int a=k?16:12; c=((x+y)%a<3||(x-y+128)%a<3)?0xf999:0x0999; } else if (k<4) { int e=x<5||y<5||x>122||y>122; c=e?0xfddd:(x+y*2)/24%5<2?0x9fff-(k==3)*0x044:0x7abe; }
		else { float a=(x-63.5f)/64,b=(y-63.5f)/64,n=noise(x/10.f+k*13,y/10.f,64)*.6f+noise(x/4.f,y/4.f+k*7,64)*.4f,e=(1-a*a-b*b)*1.6f+n-1.1f; if (y>90&&fabsf_(a)<.06f) e=1; int o=e<=0?0:e>.4f?15:(int)(e*37); int l=2+(int)(n*9); if (l>15) l=15; c=o<<12|(k&1?l*3/4:l/2)<<8|(k&2?l*3/4:l)<<4|l/4; } put16(TX_PARK(PIECES+k),x,y,c); }
	for (int j=0;j<CELLS;j++) for (int i=0;i<CELLS;i++) { Cell* q=&cell[j*CELLS+i]; float X=(i-CELLS/2)*4+2,Z=(j-CELLS/2)*4+2; pick=npv; q->vert=npv; q->piece=npc; nhv=nhp=0; pa[0]=0; pa[1]=1; pa[2]=X; pa[3]=Z;
		for (int k=0;k<4;k++) top((k&1)*2-2,(k&2)-2,(k&1)*2,(k&2),0,0,1,.75f+rn()*.25f); /* the ground */
		if (i>=14&&i<18&&j>=14&&j<18) { /* the box in the middle, 3 high, that one looks down from */
			for (int k=0;k<4;k++) top((k&1)*2-2,(k&2)-2,(k&1)*2,(k&2),3,3,1,1); if (j==14) for (int k=0;k<4;k++) side(0,-2+k,-2,-1+k,-2,0,3,1,.95f); if (i==14) for (int k=0;k<4;k++) side(0,-2,2-k,-2,1-k,0,3,1,.8f); if (i==17) for (int k=0;k<4;k++) side(0,2,-2+k,2,-1+k,0,3,1,.7f); if (j==17) for (int k=0;k<4;k++) side(0,2-k,2,1-k,2,0,3,1,.5f); }
		else if (!plaza(X,Z)) { for (int k=0;k<4;k++) { float a=(rnd()&7)/8.f; pa[0]=fsin(a); pa[1]=fcos(a); pa[2]=X+((k&1)*2-1)*(.6f+rn()*.5f); pa[3]=Z+k*1.1f-1.65f; thing(rnd()&7); }
			for (int k=0;k<5;k++) { pa[2]=X+rn()*3.6f-1.8f; pa[3]=Z+rn()*3.6f-1.8f; float r=.3f+rn()*.5f,h=.7f+rn()*1.6f,a=rn(); pa[0]=0; pa[1]=1; for (int e=0;e<3;e++,a+=1/6.f) { float c=fcos(a)*r,d=fsin(a)*r; side(2,-c,-d,c,d,0,h,1,1); holdp[nhp-1].tcw=PIECES+4+(k&3); } } } /* bushes from three crossed pictures */
		q->n[0]=npc-q->piece; for (int m=1;m<3;m++) { u32 was=npc; for (int k=0;k<nhp;k++) if (holdp[k].mode==m) { Piece* p=&pc[npc++]; *p=holdp[k]; memcpy(pv+npv,hold_+p->first,p->n*sizeof(PV)); p->first=npv-pick; npv+=p->n; } q->n[m]=npc-was; } } }
/* the matrix goes into the processor's second set of registers, one instruction moves a point */
static void matrix(float wx,float wz) { float m[16]; for (int r=0;r<3;r++) { m[r]=M[r*4]; m[4+r]=M[r*4+1]; m[8+r]=M[r*4+2]; m[12+r]=M[r*4+3]+M[r*4]*wx+M[r*4+2]*wz; } for (int k=0;k<4;k++) { float z=m[k*4+2]; m[k*4]=m[k*4]*560+z*320; m[k*4+1]=z*240-m[k*4+1]*560; m[k*4+3]=0; }
	const float* p=m; __asm__ volatile("frchg\n fmov.s @%0+,fr0\n fmov.s @%0+,fr1\n fmov.s @%0+,fr2\n fmov.s @%0+,fr3\n fmov.s @%0+,fr4\n fmov.s @%0+,fr5\n fmov.s @%0+,fr6\n fmov.s @%0+,fr7\n fmov.s @%0+,fr8\n fmov.s @%0+,fr9\n fmov.s @%0+,fr10\n fmov.s @%0+,fr11\n fmov.s @%0+,fr12\n fmov.s @%0+,fr13\n fmov.s @%0+,fr14\n fmov.s @%0+,fr15\n frchg\n":"+r"(p)::"memory"); }
static u16 shown_[CELLS*CELLS]; static int nshown;
static void pieces(int kind,int every,int pictures) { static const int list[3]={OPAQUE,CUTOUT,SEETHROUGH}; static const u32 how[3]={1u<<29|2<<22|1<<13|1<<6|4<<3|4,4u<<29|5<<26|2<<22|1<<20|1<<13|3<<6|4<<3|4,4u<<29|5<<26|2<<22|1<<20|1<<13|3<<6|4<<3|4}; u32 form=kind?2u<<27:1u<<27;
	for (int k=0;k<nshown;k++) { int i=shown_[k]; const Cell* q=&cell[i&0x7fff]; int close=i>>15; const Piece* p=pc+q->piece+(kind?q->n[0]:0)+(kind>1?q->n[1]:0); for (int n=q->n[kind];n>0;n-=every,p+=every) { const PV* v=pv+q->vert+p->first; W w[14]; W h; int c=p->n,bad=0;
		for (int e=0;e<c;e++) { register float x __asm__("fr4")=v[e].x; register float y __asm__("fr5")=v[e].y; register float z __asm__("fr6")=v[e].z; register float o __asm__("fr7")=1; __asm__ volatile("ftrv xmtrx,fv4":"+f"(x),"+f"(y),"+f"(z),"+f"(o)); if (close&&z<.3f) { bad=1; break; } float iz=1/z; w[e].u[0]=e==c-1?0xF0000000:0xE0000000; w[e].f[1]=x*iz; w[e].f[2]=y*iz; w[e].f[3]=iz; w[e].f[4]=v[e].u; w[e].f[5]=v[e].v; w[e].u[6]=v[e].c; w[e].u[7]=0; }
		if (bad) continue; u32 t=p->tcw; if (t<PIECES&&t>=pictures) t-=pictures; h.u[0]=0x80000002|list[kind]<<24|8; h.u[1]=6u<<29|(kind>1?1<<26:0); h.u[2]=how[kind]; if (kind>1&&t==PIECES+3) h.u[2]=4u<<29|1<<26|(how[2]&0x3ffffff); h.u[3]=form|TX_PARK(t)>>3; h.u[4]=h.u[5]=h.u[6]=h.u[7]=0; send(h.u); for (int e=0;e<c;e++) send(w[e].u); npoly+=c-2; nsent[kind]++; } } }
/* the squares that can be seen, near ones first */
static void look(float wx,float wz,float far) { nshown=0; float cx=-(M[0]*M[3]+M[4]*M[7]+M[8]*M[11])-wx,cz=-(M[2]*M[3]+M[6]*M[7]+M[10]*M[11])-wz; int ci=(int)((cx+64)*.25f),cj=(int)((cz+64)*.25f),r=(int)(far*.25f)+1;
	for (int d=0;d<=r;d++) for (int j=cj-d;j<=cj+d;j++) { if (j<0||j>=CELLS) continue; for (int i=ci-d;i<=ci+d;i+=(j==cj-d||j==cj+d||!d)?1:2*d) { if (i<0||i>=CELLS) continue; float X=(i-CELLS/2)*4+2+wx,Z=(j-CELLS/2)*4+2+wz,x=M[0]*X+M[1]*1.5f+M[2]*Z+M[3],z=M[8]*X+M[9]*1.5f+M[10]*Z+M[11]; if (z<-3.3f||z>far) continue; float side=fabsf_(x)*.868f-z*.496f; if (side>3.3f) continue; shown_[nshown++]=(j*CELLS+i)|(z<3.8f?0x8000:0); } } }

#ifdef ELAN
#include "elan.h"
#endif
static void text(float x,float y,float s,u32 c,const char* t) { for (;*t;t++,x+=7*s) { int g=*t-32; if (g<=0||g>63) continue; float u=(g&7)/16.f,v=(g>>3)/8.f; quad(x,y,7*s,12*s,90,u,v,u+7/128.f,v+12/128.f,c,c); } }
static char* num(char* p,int v,int w) { p+=w; char* e=p; *p=0; do { *--p='0'+v%10; v/=10; w--; } while (v&&w>0); while (w-->0) *--p=' '; return e; }

/* ---- sound: music and hits made of two short waves ---- */
static void sound(int ch,u32 at,int len,int pitch,int vol,int decay,int on) { vu32* c=(vu32*)(0xA0700000+ch*0x80); c[0]=0x8000|(1<<9)|(at>>16); if (!on) return;
	c[1]=at&0xffff; c[2]=0; c[3]=len; c[4]=0x1f|(decay<<6); c[5]=0x1f|(0x1f<<5); int oct=0; while (pitch>=2048) { pitch>>=1; oct++; } while (pitch<1024) { pitch<<=1; oct--; } c[6]=((oct&15)<<11)|(pitch-1024); c[9]=0xF00; c[10]=((255-vol)<<8)|0x24; c[0]=0xC000|(1<<9)|(at>>16); }
static void music(u32 t) { static u32 last=~0u; t/=8; if (t==last) return; last=t; static const u8 bass[16]={0,0,12,0,3,3,15,3,5,5,17,5,7,7,10,7}, lead[16]={12,15,19,15,12,15,20,15,12,17,20,17,14,17,19,22};
	static const u16 semi[24]={1024,1085,1149,1218,1290,1367,1448,1534,1625,1722,1825,1933,2048,2170,2299,2435,2580,2734,2896,3068,3251,3444,3649,3866};
	sound(0,0x20000,100,semi[bass[t&15]]>>1,215,8,1); sound(1,0x20000,100,semi[lead[(t+(t>>4&1)*3)&15]]*2,185,10,1); if ((t&1)==0) sound(2,0x21000,8000,(t&3)?2048:700,(t&3)?170:215,(t&3)?16:12,1); }
static void sounds(void) { R(0xA0702800)=0xF; volatile u32* s=(vu32*)0xA0820000; for (int i=0;i<50;i++) s[i]=(i<25)?0x18001800:0xE800E800; s=(vu32*)0xA0821000; for (int i=0;i<4000;i++) s[i]=((rnd()&0x3fff)-0x2000&0xffff)|(((rnd()&0x3fff)-0x2000)<<16); }

/* waits the way most games do: a loop that calls a small function, which looks at memory set by the interrupt */
static u32 __attribute__((noinline)) happened(u32 bits) { return irqs&bits; }
static void await(u32 bits) { while (!happened(bits)); }

/* ---- memory card: its clock is real time, also in emulators, and the results are kept on it as a normal save file ---- */
static u32 mbuf[512] __attribute__((aligned(32))); /* used only through the uncached address */
#define MB ((vu32*)((u32)mbuf|0xA0000000))
static int card=-1; /* address of the card, -1 without one */
static int maple(int at,int cmd,int n,const u32* d) { /* one question to a device: gives the kind of answer, the answer is at MB+64 */
	vu32* m=MB; while (R(0xA05F6C18)&1); m[0]=0x80000000u|((u32)(at>>6)<<16)|n; m[1]=((u32)mbuf+256)&0x1fffffff; m[2]=cmd|(at<<8)|((at&0xC0)<<16)|((u32)n<<24); for (int i=0;i<n;i++) m[3+i]=d[i]; m[64]=0xffffffff;
	R(0xA05F6C04)=(u32)mbuf&0x1fffffff; R(0xA05F6C18)=1; for (u32 i=0;R(0xA05F6C18)&1;i++) if (i>4000000) return -1; return (int)(signed char)(m[64]&0xff); }
static u32 swapped(u32 b) { return (b&255)<<24|(b>>8&255)<<16; }
static int now_(void) { if (card<0) return -1; static const u32 q[2]={0x08000000,0}; if (maple(card,11,2,q)!=8) return -1; u32 b=MB[67]; return (int)((b>>8&255)*60+(b>>16&255)); } /* minutes and seconds */
static int cread(int b,void* to) { u32 q[2]={0x02000000,swapped(b)}; for (int t=0;t<4;t++) if (maple(card,11,2,q)==8) { u32* o=to; for (int i=0;i<128;i++) o[i]=MB[67+i]; return 1; } return 0; }
static int cwrite(int b,const void* from) { for (int ph=0;ph<4;ph++) { u32 q[34]; q[0]=0x02000000; q[1]=swapped(b)|ph<<8; memcpy(q+2,(const u8*)from+ph*128,128); int ok=0; for (int t=0;t<4&&!ok;t++) { ok=maple(card,12,34,q)==7; u32 w=ticks; while (ticks-w<2); } if (!ok) return 0; } u32 q[2]={0x02000000,swapped(b)|4<<8}; maple(card,13,2,q); u32 w=ticks; while (ticks-w<2); return 1; }
typedef struct { u32 magic,version,runs,score,best,check,sum; } Kept; static Kept kept; static u32 lastscore;
static u32 mixin(u32 h,const void* p,u32 n) { const u8* b=p; while (n--) h=(h^*b++)*16777619u; return h; }
#define VERSION 2
static u8 root[512] __attribute__((aligned(4))),fat[512] __attribute__((aligned(4))),dir[512] __attribute__((aligned(4))),file[1024] __attribute__((aligned(4)));
#define H(p,o) (*(u16*)((p)+(o)))
static const char fname[13]="DCBENCHMARK_";
static int fblock[2]={-1,-1};
static int plain(void) { if (!cread(255,root)) return 0; for (int i=0;i<16;i++) if (root[i]!=0x55) return 0; return H(root,0x46)<256&&H(root,0x4a)<256&&H(root,0x4c)<=13&&H(root,0x50)<=240&&cread(H(root,0x46),fat); }
static int locate(void) { int b=H(root,0x4a); for (int k=0;k<H(root,0x4c)&&k<13;k++) { if (!cread(b,dir)) return 0; for (int e=0;e<16;e++) { u8* d=dir+e*32; if (d[0]!=0x33) continue; int same=1; for (int i=0;i<12;i++) if (d[4+i]!=(u8)fname[i]) same=0; if (!same) continue; int f=H(d,2); if (f>255||H(d,24)!=2) return 0; fblock[0]=f; f=H(fat,f*2); if (f>255) return 0; fblock[1]=f; return 1; } b=H(fat,b*2); if (b>255) break; } return 0; }
static void findcard(void) { return; /* these boards have no memory cards */ for (int p=0;p<4&&card<0;p++) for (int u=0;u<2&&card<0;u++) { int at=p<<6|1<<u; if (maple(at,1,0,0)==5&&(MB[65]&0x0A000000)==0x0A000000) card=at; } }
static void load(void) { memset(&kept,0,sizeof kept); if (card>=0&&plain()&&locate()&&cread(fblock[0],file)&&cread(fblock[1],file+512)) memcpy(&kept,file+640,sizeof kept); if (kept.magic!=0x42454E43||kept.version!=VERSION||kept.sum!=mixin(2166136261u,&kept,sizeof kept-4)) memset(&kept,0,sizeof kept); lastscore=kept.score; }
static void save(void) { if (card<0||!plain()) return; int have=locate(); memset(file,0,1024); memcpy(file,"DC BENCHMARK    DREAMCAST BENCHMARK RESULTS     DCBENCHMARK     ",64); H(file,64)=1; *(u32*)(file+72)=384; H(file,96)=0xF125; H(file,98)=0xFFFF; H(file,100)=0xFFB3;
	for (int y=0;y<32;y++) for (int x=0;x<32;x++) { int bar=x/8,h=8+bar*7,v=x%8>0&&x%8<7&&31-y<h&&y<31?1+(bar==3):0; file[128+y*16+x/2]|=v<<(x&1?0:4); } memcpy(file+640,&kept,sizeof kept);
	u32 n=0; for (int i=0;i<1024;i++) { n^=(u32)file[i]<<8; for (int k=0;k<8;k++) n=n&0x8000?(n<<1)^4129:n<<1; } H(file,70)=(u16)n;
	if (have) { cwrite(fblock[0],file); cwrite(fblock[1],file+512); return; }
	int f[2],c=0; for (int b=H(root,0x50)-1;b>=0&&c<2;b--) if (H(fat,b*2)==0xFFFC) f[c++]=b; if (c<2) return; int db=H(root,0x4a),e=-1; for (int k=0;k<H(root,0x4c)&&k<13;k++) { if (!cread(db,dir)) return; for (e=0;e<16&&dir[e*32];e++); if (e<16) break; e=-1; db=H(fat,db*2); if (db>255) return; } if (e<0) return;
	/* first the contents, then the table, the name last: a card pulled out in between keeps everything else */
	if (!cwrite(f[0],file)||!cwrite(f[1],file+512)) return; H(fat,f[0]*2)=(u16)f[1]; H(fat,f[1]*2)=0xFFFA; if (!cwrite(H(root,0x46),fat)) return; u8* d=dir+e*32; memset(d,0,32); d[0]=0x33; H(d,2)=(u16)f[0]; memcpy(d+4,fname,12); static const u8 day[8]={0x20,0x26,0x12,0x23,0x12,0,0,2}; memcpy(d+16,day,8); H(d,24)=2; cwrite(db,dir); }

/* ---- the run ---- */
#ifdef ELAN
#define ROOM 0xC0000
#else
#define ROOM 0x50000
#endif
#define STEPS 600 /* steps of the game a scene, one picture each */
#define SLOT 630 /* time of a scene at full speed, in display pictures */
#define INTRO 240
static const u8 wanted[3]={60,30,30}; /* pictures a second: level 1 is a fighting game, 2 and 3 show the big park like the games of that kind */
#ifndef LEVEL
#define LEVEL 3 /* how heavy the run is: 3 is version 2 of the game, 1 was version 1, 2 lies between them. Only for comparing, the game has no choice */
#endif
#ifndef PART
#define PART -1
#endif
typedef struct { u32 ticks,pics,secs,sticks,low,check; } Result; static Result res[4];
typedef struct { float x,y,vx,vy,life,size; u32 c; } Bit;
static struct { Bit bits[96]; float fx[4],fy[4]; u32 hp[2]; float shake; int frame[4]; } g;
static int step; /* with a sign: MAME turns numbers without one into slightly wrong broken numbers */
enum { lev=LEVEL-1 }; static const char* const name[4]={"STAGE","FIGHT","TEAM","SUPER"}; static const u8 men[4]={0,2,4,4};
static float power(float x,int up) { float l=0,y; if (up) { int n=(int)x; if (x<n) n--; float f=x-n,s=1,b=1.41421356f; for (int i=0;i<20;i++) { f*=2; if (f>=1) { s*=b; f-=1; } b=fsqrt_(b); } while (n>0) { s*=2; n--; } while (n<0) { s*=.5f; n++; } return s; } while (x>=2) { x*=.5f; l+=1; } while (x<1) { x*=2; l-=1; } y=.5f; for (int i=0;i<20;i++) { x*=x; if (x>=2) { x*=.5f; l+=y; } y*=.5f; } return l; }
static void finish(void) { float l=0; u32 h=2166136261u,heavy=lev; int ok=1; if (lev) h=mixin(h,&heavy,4); for (int i=0;i<4;i++) { h=mixin(h,&res[i].check,4); if (res[i].secs) l+=power((float)res[i].pics/res[i].secs/wanted[lev],0); else ok=0; } kept.magic=0x42454E43; kept.version=VERSION; kept.check=h; kept.runs++; kept.score=ok?(u32)(power(l*.25f,1)*1000+.5f):0; if (kept.score>kept.best) kept.best=kept.score; kept.sum=mixin(2166136261u,&kept,sizeof kept-4); }
static void begin(void) { step=0; rs=7; memset(&g,0,sizeof g); g.hp[0]=g.hp[1]=1000; for (int i=0;i<4;i++) g.frame[i]=-1; }
/* one step of the game: positions, sparks that bounce and look for each other. Nothing in it looks at the time */
static void logic(int part) { float T=step/60.f; int n=men[part],super=part==3; for (int i=0;i<4;i++) { g.fx[i]=((i&1)?1:-1)*(1.5f+(i>>1)*1.5f+fsin(T*.31f+i*.4f)*.7f); float j=fsin(T*.45f+i*.27f); g.fy[i]=j>.3f?(j-.3f)*3.f:0; }
	int hit=n&&step%(super?9:26)==0; if (hit) { g.shake=super?1:.5f; sound(3,0x21000,8000,super?500:1100,235,9,1); u32* hp=&g.hp[(step/26)&1]; *hp-=super?18:25; if (*hp>1000) *hp=1000; for (int i=0,m=super?14:7;i<96&&m;i++) if (g.bits[i].life<=0) { m--; Bit* p=&g.bits[i]; p->x=320+(rn()-.5f)*160; p->y=250+(rn()-.5f)*120; p->vx=(rn()-.5f)*16; p->vy=-rn()*12; p->life=1; p->size=24+rn()*(super?90:40); p->c=(rnd()&1)?0xffc040:0x60a0ff; } }
	for (int i=0;i<96;i++) { Bit* p=&g.bits[i]; if (p->life<=0) continue; p->x+=p->vx; p->y+=p->vy; p->vy+=.5f; if (p->y>430) { p->y=430; p->vy*=-.6f; } p->life-=.022f; for (int j=0;j<96;j++) if (j!=i&&g.bits[j].life>0) { float dx=g.bits[j].x-p->x,dy=g.bits[j].y-p->y,d=dx*dx+dy*dy+400; p->vx-=dx/d*2; p->vy-=dy/d*2; } }
	for (int i=0;i<n;i++) { int f=(((step+i)>>2)+i*3)%FR; if (f!=g.frame[i]) { g.frame[i]=f; unpack(i&1,f,TX_MAN+i*0x10000u+((f&1)?0x40000u:0)); } }
	g.shake*=.88f; }
static void scene(int part) { float T=step/60.f; int n=men[part],super=part==3; float cx=fsin(T*.11f)*1.6f; view(cx+g.shake*fsin(T*9)*.15f,2.2f+g.shake*fcos(T*11)*.12f,-7.5f,fsin(T*.11f)*-.02f,.012f);
	if (lev) { static const u8 sight[2][4]={{45,36,30,26},{64,52,44,36}}; float X=cx,Z=-7.5f,yaw=0,wz=54; if (!part) { wz=0; if (step<300) { X=0; Z=0; yaw=T*.05f; view(X,4.8f,Z,yaw,.03f); } else { float a=T*.02f; X=fcos(a)*22; Z=fsin(a)*22; yaw=-a+.12f; view(X,2.1f+fabsf_(fsin(T*.2f))*1.5f,Z,yaw,.01f); } }
		back=.02f; grid(sv,17,9,X,0,Z,fsin(yaw),fcos(yaw),T565(TX_SKY),1,0); back=1; 
#ifdef ELAN
		static const u8 far[4]={112,120,110,100}; etime=T; epart=part; elook(wz,far[part]); epieces(0); ending=0x80; eol(); epieces(1); ending=0x200000; }
#else
		matrix(0,wz); look(0,wz,sight[lev-1][part]); pieces(0,1,lev>1?PIECES:44); eol(); pieces(1,1,PIECES); }
#endif

	else { grid(sv,17,9,cx,0,-7.5f,0,1,T565(TX_SKY),1,0); grid(gv,33,25,0,0,0,0,1,T565(TX_ROCK),.9f,0);
	for (int i=0;i<14;i++) { float a=(i-6.5f)*1.9f; grid(cv[i],9,13,a,0,9+(i&1)*2.5f-fabsf_(a)*.35f,0,1,T565(TX_WALL),1,1); }
	for (int i=0;i<5;i++) { float a=T*(.05f+i*.013f); grid(rv[i],13,9,(i-2)*3.6f,4.6f+fsin(T*.13f+i*.2f)*.5f,7,fsin(a),fcos(a),T565(TX_ROCK),1,1); }
	}
	eol(); ending=0x200;
#ifdef ELAN
	epieces(2);
#else
	if (lev) pieces(2,lev>1?1:2,PIECES);
#endif

	for (int i=n-1;i>=0;i--) { float pz=(i>>1)*.8f,iz=1/(M[8]*g.fx[i]+M[10]*pz+M[11]),X=320+(M[0]*g.fx[i]+M[2]*pz+M[3])*iz*560,G=240-(M[4]*g.fx[i]+M[6]*pz+M[7])*iz*560,S=3.4f*iz*560,Y=G-S*.96f-g.fy[i]*iz*560*.6f; float m=(i&1)?1:0;
		hdr(SEETHROUGH,4,5,6,0,T4444(TX_GLOW),4,4,0); quad(X-S*.35f,G-S*.09f,S*.7f,S*.16f,iz,0,0,1,1,0xb0000000,0xb0000000);
		hdr(SEETHROUGH,4,5,6,0,T8(TX_MAN+i*0x10000u+((g.frame[i]&1)?0x40000u:0),i&1),5,5,0);
		if (super) for (int k=3;k>0;k--) quad(X-S/2-(m?-1:1)*k*26,Y,S,S,iz*1.001f,m,0,1-m,1,0x30ffffff+k*0x080000,0x3080c0ff);
		quad(X-S/2,Y,S,S,iz*1.01f,m,0,1-m,1,0xffffffff,0xffffffff);
		if (super||i<2) { hdr(SEETHROUGH,4,1,6,0,T4444(TX_GLOW),4,4,0); float e=S*(.8f+.1f*fsin(T*2+i)); quad(X-e/2,Y+S*.5f-e/2,e,e,iz*1.02f,0,0,1,1,(i&1)?0x60ff8020:0x603080ff,(i&1)?0x60ff3010:0x6020c0ff); } }
	if (n) { hdr(SEETHROUGH,4,1,6,0,T4444(TX_GLOW),4,4,0); for (int i=0;i<96;i++) if (g.bits[i].life>0) { Bit* p=&g.bits[i]; float s=p->size*(1.6f-p->life*.6f); u32 c=((u32)(p->life*230)<<24)|p->c; quad(p->x-s,p->y-s,2*s,2*s,1,0,0,1,1,c,c); }
		if (super) for (int i=0;i<4;i++) { float h=120-i*24+fsin(T*5+i)*14; u32 c=i==3?0xa0ffffff:i&1?0x50ff60a0:0x5040a0ff; quad(-40,250-h/2,720,h,1.01f,.35f,0,.65f,1,c,c); float s=300+i*70+fsin(T*3+i*.3f)*30; quad(320-s/2+fsin(T*.7f)*120,250-s/2,s,s,1.02f,0,0,1,1,c&0x30ffffff,c&0x30ffffff); } }
	hdr(SEETHROUGH,4,5,6,0,0,0,0,0);
	if (n) for (int k=0;k<2;k++) { float w=g.hp[k]*.24f; quad(k?340:60,28,240,18,80,0,0,0,0,0xc0101020,0xc0101020); quad(k?340:300-w,30,w,14,81,0,0,0,0,0xffffe060,0xffff5020); }
	for (int k=0;k<9;k++) quad(28+k*3,420,300,34,80,0,0,0,0,0x18000000,0x18204080);
	hdr(SEETHROUGH,4,5,6,0,T4444(TX_FONT),4,4,0); char s[8]; text(40,425,2,0xffffffff,name[part]); num(s,part+1,1); memcpy(s+1," OF 4",6); text(220,425,2,0xffffe060,s);
#ifdef COUNT
	{ char t[8]; for (int i=0;i<3;i++) { num(t,nsent[i],5); text(180+i*70,2,1.5f,0xffffffff,t); } num(t,npoly,6); text(400,2,1.5f,0xffffffff,t); num(t,npv,6); text(500,2,1.5f,0xffffffff,t); }
#endif
	if (n) { num(s,60-(int)(step/60),2); text(303,24,2.4f,0xffffffff,s); } eol(); }
#define GREY 0xffa0a0a0
#define WHITE 0xffffffff
#define GOLD 0xffffe060
#ifndef EXPECT
#define EXPECT 0xAD7C3860u
#endif
static u32 total; /* length of the run in display pictures */
static void page(void) { ending=0x80; hdr(OPAQUE,1,0,6,1,0,0,0,0); quad(0,0,640,480,1,0,0,0,0,0xff101828,0xff101828); eol(); ending=0x200; hdr(SEETHROUGH,4,5,6,0,T4444(TX_FONT),4,4,0); text(40,40,2.6f,WHITE,SYSTEM " BENCHMARK"); text(40,84,1.5f,GREY,"VERSION 1"); }
static void tenth(char* s,u32 v) { num(s,v/10,4); s[4]='.'; s[5]='0'+v%10; s[6]=0; }
static void intro(void) { page(); text(40,150,1.5f,WHITE,"FOUR SCENES, 42 SECONDS. IT PLAYS BY ITSELF,"); text(40,176,1.5f,WHITE,"NOTHING TO PRESS. THE NUMBERS STAY AT THE END."); text(40,230,1.5f,GOLD,"TAKE THE TIME WITH A WATCH FROM THE FIRST SCENE"); text(40,256,1.5f,GOLD,"TO THE RESULT PAGE."); eol(); }
static void results(void) { char s[40]; page(); text(40,122,1.5f,GREY,"SCENE"); text(190,122,1.5f,GREY,"GAME FPS"); text(340,122,1.5f,GREY,"LOWEST");
	for (int i=0;i<4;i++) { Result* q=&res[i]; float y=150+i*26; text(40,y,1.5f,WHITE,name[i]); tenth(s,q->ticks?(lev?STEPS/2:STEPS)*600/q->ticks:0); text(200,y,1.5f,WHITE,s); num(s,q->low,3); text(354,y,1.5f,WHITE,s); }
	text(40,270,1.5f,GREY,"30 FPS IS FULL SPEED OF THE BOARD. YOUR SPEED BY WATCH:"); num(s,(total*100+30)/60,4); text(40,296,1.5f,GOLD,s); text(90,296,1.5f,GOLD,"/ SECONDS = PER CENT"); text(40,322,1.5f,GREY,"THIS RUN IN THE BOARD'S OWN TIME, SECONDS"); tenth(s,(total+3)/6); text(490,322,1.5f,WHITE,s);
	text(40,362,1.5f,GREY,"SAME RUN CHECK"); for (int i=0;i<8;i++) s[i]="0123456789ABCDEF"[kept.check>>(28-i*4)&15]; s[8]=0; text(210,362,1.5f,WHITE,s); text(320,362,1.5f,kept.check==EXPECT?0xff60ff60:0xffff6060,kept.check==EXPECT?"AS IT SHOULD BE":"NOT AS IT SHOULD BE");
	text(40,412,1.5f,GREY,"FINISHED. THESE NUMBERS STAY HERE."); eol(); }
int main(void) {
	extern char __bss[],__end[]; memset(__bss,0,__end-__bss);
#ifdef ELAN
	const u32 fb[2]={0,0x400000}, prm[2]={0x800000,0xC00000}, opb[2]={0x130000,0x530000}, reg[2]={0x1F0000,0x5F0000}, bkg=0x3FF000; /* 16 MB of picture memory. The pictures of the park fill 0x200000 to 0x3C0000 and 0x600000 to 0x7C0000 */
#else
	const u32 fb[2]={0,0x400000}, prm[2]={0x100000,0x500000}, opb[2]={0xA0000,0x4A0000}, reg[2]={0xF8000,0x4F8000}, bkg=0xFF000;
#endif
	P(8)=0xffffffff; P(8)=0;
	P(0xD0)=0x100; P(0xD8)=0x020C0359; P(0xD4)=0x007E0345; P(0xDC)=0x00280208; P(0xE0)=0x03F1933F; P(0xEC)=0xA8; P(0xF0)=0x00280028; P(0xCC)=0x00150208; P(0xC8)=0x03450000; P(0xE8)=0x00160000; P(0xF4)=0x400; P(0x40)=0;
	P(0x5C)=(1<<20)|(479<<10)|319; P(0x44)=0x00800005; P(0x48)=1; P(0x4C)=160; P(0x68)=639<<16; P(0x6C)=479<<16; P(0x80)=7; P(0x78)=0x3f800000; P(0x84)=0; P(0x98)=0; P(0xE4)=0; P(0x30)=0x101; P(0x7C)=0x0027DF77;
	for (int k=0;k<4;k++) { u32 o=opb[k&1]; vu32* rg=(vu32*)(0xA5000000+reg[k&1]+(k>>1)*0x2000); for (int y=0;y<15;y++) for (int x=0;x<20;x++) { *rg++=(y<<8)|(x<<2)|((x==19&&y==14)?0x80000000:0); *rg++=o+(y*20+x)*64; *rg++=0x80000000; *rg++=o+0x4B00+(y*20+x)*64; *rg++=0x80000000; *rg++=k>1?o+0x9600+(y*20+x)*64:0x80000000; } if (k>1) continue;
		vu32* q=(vu32*)(0xA5000000+prm[k]+bkg); volatile float* qf=(volatile float*)q; q[0]=(7u<<29); q[1]=(1u<<29)|(2<<22); q[2]=0; static const float bx[3][2]={{0,0},{640,0},{0,480}}; for (int i=0;i<3;i++) { qf[3+i*4]=bx[i][0]; qf[4+i*4]=bx[i][1]; qf[5+i*4]=0.0001f; q[6+i*4]=0xff302860; } }
#ifdef ELAN
	R(0xFF000038)=8; R(0xFF00003C)=8; R(0xA8800008)=1; R(0xA8800008)=0;
#else
	R(0xFF000038)=0x10; R(0xFF00003C)=0x10;
#endif
	textures(); palettes(); fighters(); stage(); sounds();
	R(0xA05F6C14)=1; R(0xA05F6C10)=0; R(0xA05F6C80)=0xC3500000; R(0xA05F6C8C)=0x6155404F; R(0xA05F6900)=0xffffffff; R(0xA05F6930)=0x200008|4; /* lists done, vertical blank, picture done: level 6 */
	__asm__ volatile("ldc %0,sr"::"r"(0x40000000));
	findcard(); load(); u32 lastp=0;
	int part=PART<0?0:PART,cur=-1,done=0,b=0,rendering=0,sec=-1,e0=0; u32 zero=ticks,start=0,ep=0,et=0,first=0;
	for (;;) { u32 v=ticks; int show=PART<0&&cur<0&&v-zero<INTRO;
		if (show&&card<0) { findcard(); if (card>=0) load(); }
		if (!done&&!show&&(cur<0||(step>=STEPS&&(PART>=0||v-start>=SLOT)))) { if (cur>=0&&PART<0&&++part==4) { part=3; done=1; total=v-first; finish(); save(); for (int i=0;i<4;i++) sound(i,0x21000,0,1024,0,0,0); } if (!done) { if (cur<0) first=v; cur=part; if (lev) park();
#ifdef ELAN
			if (!egone) ebuild();
#endif
			 begin(); sec=-2; start=ticks; } }
		int move=!show&&!done&&step<STEPS; if (!show&&!done) music(ticks-start); if (move) logic(part); if (move&&lev) { step++; logic(part); }
		/* picture b is made while the last one is being drawn */
		P(0x13C)=(14<<16)|19; P(0x124)=opb[b]; P(0x12C)=opb[b]+ROOM; P(0x128)=prm[b]; P(0x130)=prm[b]+bkg-0x1000; int holes=lev&&!show&&!done; P(0x140)=holes?0x20202:0x202; P(0x164)=opb[b]+(holes?0xE100:0x9600); irqs&=~0x280u; P(0x144)=0x80000000; (void)P(0x144); npoly=nsent[0]=nsent[1]=nsent[2]=0;
#ifdef ELAN
		ebegin(b);
#endif
		if (show) intro(); else if (done) results(); else scene(part);
#ifdef ELAN
		ekick();
#endif
		await(0x200); /* the see-through list has arrived */
		if (rendering) await(4); await(8); if (lev&&move) while (ticks-lastp<2) { irqs&=~8u; await(8); } lastp=ticks; irqs&=~12u; /* the last picture is done, and the display starts a new one */
		if (rendering) P(0x50)=fb[b];
		P(0x20)=prm[b]; P(0x2C)=reg[b]+(holes?0x2000:0); P(0x88)=0x38D1B717; P(0x8C)=0x01000000|(bkg<<1); P(0x60)=fb[b]; P(0x64)=fb[b]; P(0x14)=0xffffffff; rendering=1; b^=1;
		if (move) { step++; Result* q=&res[part]; u32 cv=ticks; if (sec==-2) { *q=(Result){0,0,0,0,999,0}; sec=0; et=start; ep=0; }
			q->pics++; if (++ep==30) { u32 n=(1800+(cv-et)/2)/(cv-et); if (n<q->low) q->low=n; ep=0; et=cv; }
			if (step==STEPS) { q->ticks=ticks-start; q->check=mixin(2166136261u,&g,sizeof g); } } } }
