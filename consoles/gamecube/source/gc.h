/* gc.h : the GameCube's way to do what base.h and the Dreamcast's chips do, under the same names, so that scenes.h needs no change.
   The processor turns and lights every point, as the Dreamcast's does; points then go to the graphics chip with their depth, so pictures on them lie right.
   One picture is kept as a list and drawn in this order: solid things that take shadows, the shadows, the other solid things, then the see-through things from far to near (the Dreamcast's chip sorts those itself). */
#include <gccore.h>
#include <malloc.h>
#include <string.h>
#include <stdlib.h>
typedef volatile unsigned int vu32_; typedef unsigned char u8_;
#include "font.h"
#define APART __attribute__((noinline))

static float fsin(float x) { /* period 1 */
	x-=(int)x; if (x<0) x+=1; float s=1; if (x>=.5f) { x-=.5f; s=-1; } if (x>.25f) x=.5f-x; x*=6.2831853f; float y=x*x;
	return s*x*(1-y*(1/6.f-y*(1/120.f-y/5040.f))); }
static float fcos(float x) { return fsin(x+.25f); }
static float fabsf_(float x) { return x<0?-x:x; }
static float fsqrt_(float x) { if (x<=0) return 0; float e; __asm__("frsqrte %0,%1":"=f"(e):"f"(x)); e=e*(1.5f-.5f*x*e*e); e=e*(1.5f-.5f*x*e*e); e=e*(1.5f-.5f*x*e*e); return x*e; }
static u32 rs=1; static u32 rnd(void) { rs=rs*1103515245u+12345u; return rs>>8; }
static float rn(void) { return (rnd()&0xffff)*(1/65536.f); }
typedef union { u32 u; float f; } U;
static inline float unhi(u32 uv) { U a; a.u=uv&0xffff0000; return a.f; }
static inline float unlo(u32 uv) { U a; a.u=uv<<16; return a.f; }
static void flush(void* p,u32 n) { DCFlushRange(p,n); }

/* ---- textures: all calculated at the start. A "place" is a number times 0x8000, as the Dreamcast's addresses are places ---- */
#define TX(i) ((u32)(i)*0x8000u)
#define TX_SKY(i) TX(i)
#define TX_WALL   TX(4)
#define TX_SKIN(i) TX(8+(i))
#define TX_AMP    TX(16)
#define TX_TONGUE TX(17)
#define TX_FLOOR  TX(18)
#define TX_MAP    TX(19)
#define TX_GLOW   TX(20)
#define TX_FONT   TX(21)
#define TX_FIRE   TX(22)   /* two of 64x128 */
#define TX_LIVE(i) TX(24+(i))
#define TX_SMOKE  TX(28)
#define TX_LID    TX(29)
#define TX_LITTLE TX(30)
#define NTEX 31
#define T565(a) (0x10000u|((a)/0x8000u))
#define T4444(a) (0x20000u|((a)/0x8000u))
typedef struct { int w,h,alpha; u16* px; void* gx; GXTexObj obj[2]; } Tex; static Tex tex[NTEX]; static int tex_dirty;
static void tex_new(int i,int w,int h,int alpha) { Tex* t=tex+i; t->w=w; t->h=h; t->alpha=alpha; t->px=calloc(w*h,2); u32 n=w*h*(alpha?4:2); t->gx=memalign(32,n); memset(t->gx,0,n);
	for (int c=0;c<2;c++) { u8 wrap=c?GX_CLAMP:GX_REPEAT; GX_InitTexObj(&t->obj[c],t->gx,w,h,alpha?GX_TF_RGBA8:GX_TF_RGB565,wrap,wrap,GX_FALSE); } }
static void textures_new(void) { for (int i=0;i<4;i++) tex_new(i,256,256,0); tex_new(4,256,256,0); for (int i=8;i<20;i++) tex_new(i,256,256,0); tex_new(20,128,128,1); tex_new(21,128,128,1); tex_new(22,64,128,1); tex_new(23,64,128,1); for (int i=24;i<28;i++) tex_new(i,256,256,0); tex_new(28,128,128,1); tex_new(29,128,128,1); tex_new(30,128,128,1); }
static u16* pixels(u32 place) { return tex[place/0x8000u].px; }
static void put16(u32 place,int x,int y,u32 c) { Tex* t=tex+place/0x8000u; t->px[y*t->w+x]=c; }
/* into the order the graphics chip reads: blocks of 4 x 4 */
static void changed(u32 place,int y0,int rows) { Tex* t=tex+place/0x8000u; if (!t->alpha) { u16* d=(u16*)t->gx+y0*t->w; for (int y=y0;y<y0+rows;y+=4) { const u16* s=t->px+y*t->w; for (int x=0;x<t->w;x+=4,d+=16) for (int j=0;j<4;j++) memcpy(d+j*4,s+j*t->w+x,8); } flush((u16*)t->gx+y0*t->w,rows*t->w*2); }
	else { u8* d=(u8*)t->gx+y0*t->w*4; for (int y=y0;y<y0+rows;y+=4) for (int x=0;x<t->w;x+=4,d+=64) for (int i=0;i<16;i++) { u32 c=t->px[(y+i/4)*t->w+x+i%4]; d[i*2]=(c>>12)*17; d[i*2+1]=(c>>8&15)*17; d[32+i*2]=(c>>4&15)*17; d[33+i*2]=(c&15)*17; } flush((u8*)t->gx+y0*t->w*4,rows*t->w*4); }
	tex_dirty=1; }
static u16 tw[256]; static float hash(int x,int y) { u32 h=x*374761393u+y*668265263u; h=(h^(h>>13))*1274126177u; return ((h^(h>>16))&0xffff)*(1/65536.f); }
static float noise(float x,float y,int m) { int i=(int)x,j=(int)y; float a=x-i,b=y-j; a=a*a*(3-2*a); b=b*b*(3-2*b);
	#define H(p,q) hash((p)&(m-1),(q)&(m-1))
	return (H(i,j)*(1-a)+H(i+1,j)*a)*(1-b)+(H(i,j+1)*(1-a)+H(i+1,j+1)*a)*b; }
#undef H
static u32 c565(float r,float g,float b) { int R=r*31,G=g*63,B=b*31; if (R>31)R=31; if (G>63)G=63; if (B>31)B=31; if(R<0)R=0; if(G<0)G=0; if(B<0)B=0; return (R<<11)|(G<<5)|B; }

/* ---- the list of one picture ---- */
typedef struct { float x,y,z,u,v; u32 c; } Point;
typedef struct { u32 tex; u8 blend,write,clamp,fog,shadowed,glass; u16 n; u32 first; float far_; } Strip;
#define MAXPOINT 200000
#define MAXSTRIP 40000
#define MAXSHADOW (160*36)
enum { BL_NONE,BL_ALPHA,BL_ADD };
enum { OPAQUE=0, SEETHROUGH=2, CUTOUT=4 };
static Point point[MAXPOINT]; static u32 npoint; static Strip strip_[MAXSTRIP]; static u32 nstrip; static Strip now; static u32 first_; static float fog_from,fog_to; static u32 fog_rgb;
static float sh_[MAXSHADOW][3]; static int nsh;
static u32 npoly,npts;
static void state(u32 t,int blend,int write,int clamp,int fog,int shadowed,int glass_) { now.tex=t; now.blend=blend; now.write=write; now.clamp=clamp; now.fog=fog; now.shadowed=shadowed; now.glass=glass_; }
static void hdr(int list,int src,int dst,int depth,int write,u32 tcw,int us,int vs,int cull) { state(tcw,list==OPAQUE?BL_NONE:dst==1?BL_ADD:BL_ALPHA,write,!!(us&(3<<12)),0,0,list!=OPAQUE); }
/* a point as the Dreamcast gives it: place on a screen of 640 by 480 and 1/depth */
static inline void vert(float x,float y,float iz,float u,float v,u32 c,int end) { if (npoint<MAXPOINT) { Point* p=point+npoint++; p->x=x; p->y=y; p->z=iz; p->u=u; p->v=v; p->c=c<<8|c>>24; }
	if (end) { if (npoint-first_>2&&nstrip<MAXSTRIP) { Strip* s=strip_+nstrip++; *s=now; s->first=first_; s->n=npoint-first_; float d=0; for (u32 i=first_;i<npoint;i++) d+=point[i].z; s->far_=d/s->n; } else npoint=first_; first_=npoint; } }
static void vtx(float x,float y,float z,float u,float v,u32 c,int end) { vert(x,y,z,u,v,c,end); }
static void quad(float x,float y,float w,float h,float z,float u0,float v0,float u1,float v1,u32 a,u32 b) {
	vtx(x,y+h,z,u0,v1,b,0); vtx(x,y,z,u0,v0,a,0); vtx(x+w,y+h,z,u1,v1,b,0); vtx(x+w,y,z,u1,v0,a,1); npoly+=2; }
static void shadow_point(float x,float y,float iz) { if (nsh<MAXSHADOW) { sh_[nsh][0]=x; sh_[nsh][1]=y; sh_[nsh][2]=iz; nsh++; } }
static void new_picture(void) { npoint=nstrip=first_=0; nsh=0; }

/* ---- the screen ---- */
static volatile u32 ticks; static void onvb(u32 n) { ticks++; }
static GXRModeObj* rm; static void* xfb[2]; static int cur;
#define NEAR_ .2f
#define FAR_ 6000.f
static void start(void) { VIDEO_Init(); AUDIO_Init(NULL); rm=VIDEO_GetPreferredMode(NULL); if ((rm->viTVMode>>2)==VI_PAL) rm=&TVEurgb60Hz480IntDf; for (int i=0;i<2;i++) { xfb[i]=MEM_K0_TO_K1(SYS_AllocateFramebuffer(rm)); VIDEO_ClearFrameBuffer(rm,xfb[i],COLOR_BLACK); }
	VIDEO_Configure(rm); VIDEO_SetNextFramebuffer(xfb[0]); VIDEO_SetBlack(false); VIDEO_SetPreRetraceCallback(onvb); VIDEO_Flush(); VIDEO_WaitVSync(); if (rm->viTVMode&VI_NON_INTERLACE) VIDEO_WaitVSync();
	void* fifo=memalign(32,1<<20); memset(fifo,0,1<<20); GX_Init(fifo,1<<20); GXColor bg={0,0,0,0}; GX_SetCopyClear(bg,GX_MAX_Z24); f32 ys=GX_GetYScaleFactor(rm->efbHeight,rm->xfbHeight); u32 xh=GX_SetDispCopyYScale(ys); GX_SetDispCopySrc(0,0,rm->fbWidth,rm->efbHeight); GX_SetDispCopyDst(rm->fbWidth,xh); GX_SetCopyFilter(rm->aa,rm->sample_pattern,GX_TRUE,rm->vfilter); GX_SetFieldMode(rm->field_rendering,rm->viHeight==2*rm->xfbHeight?GX_ENABLE:GX_DISABLE);
	GX_SetPixelFmt(GX_PF_RGBA6_Z24,GX_ZC_LINEAR); GX_SetDither(GX_TRUE); GX_SetDispCopyGamma(GX_GM_1_0); GX_InvVtxCache(); GX_InvalidateTexAll();
	GX_SetViewport(0,0,640,rm->efbHeight,0,1); GX_SetScissor(0,0,640,rm->efbHeight); GX_SetCullMode(GX_CULL_NONE); GX_CopyDisp(xfb[0],GX_TRUE);
	GX_ClearVtxDesc(); GX_SetVtxDesc(GX_VA_POS,GX_DIRECT); GX_SetVtxDesc(GX_VA_CLR0,GX_DIRECT); GX_SetVtxDesc(GX_VA_TEX0,GX_DIRECT); GX_SetVtxAttrFmt(0,GX_VA_POS,GX_POS_XYZ,GX_F32,0); GX_SetVtxAttrFmt(0,GX_VA_CLR0,GX_CLR_RGBA,GX_RGBA8,0); GX_SetVtxAttrFmt(0,GX_VA_TEX0,GX_TEX_ST,GX_F32,0);
	GX_SetNumChans(1); GX_SetChanCtrl(GX_COLOR0A0,GX_DISABLE,GX_SRC_REG,GX_SRC_VTX,0,GX_DF_NONE,GX_AF_NONE); GX_SetTexCoordGen(GX_TEXCOORD0,GX_TG_MTX2x4,GX_TG_TEX0,GX_IDENTITY); GX_SetNumTevStages(1); GX_SetAlphaCompare(GX_ALWAYS,0,GX_AOP_AND,GX_ALWAYS,0); GX_SetColorUpdate(GX_TRUE);
	Mtx m; guMtxIdentity(m); GX_LoadPosMtxImm(m,GX_PNMTX0); GX_SetCurrentMtx(GX_PNMTX0); textures_new(); }
static float eye_zoom=560;
static inline void corner(float x,float y,float iz,u32 c,float u,float v) { float d=1/iz; if (d<NEAR_*1.001f) d=NEAR_*1.001f; else if (d>FAR_*.98f) d=FAR_*.98f; float k=d/eye_zoom; GX_Position3f32((x-320)*k,(240-y)*k,-d); GX_Color1u32(c); GX_TexCoord2f32(u,v); }
static int l_tex,l_blend,l_write,l_fog; static void forget(void) { l_tex=l_blend=l_write=l_fog=-1; }
static void apply(const Strip* s) { int t=s->tex?(int)((s->tex&0xffff)*2+s->clamp):0; if (t!=l_tex) { l_tex=t; if (s->tex) { GX_SetNumTexGens(1); GX_LoadTexObj(&tex[s->tex&0xffff].obj[s->clamp],GX_TEXMAP0); GX_SetTevOrder(0,GX_TEXCOORD0,GX_TEXMAP0,GX_COLOR0A0); GX_SetTevOp(0,GX_MODULATE); } else { GX_SetNumTexGens(0); GX_SetTevOrder(0,GX_TEXCOORDNULL,GX_TEXMAP_NULL,GX_COLOR0A0); GX_SetTevOp(0,GX_PASSCLR); } }
	if (s->blend!=l_blend) { l_blend=s->blend; if (s->blend==BL_NONE) GX_SetBlendMode(GX_BM_NONE,GX_BL_ONE,GX_BL_ZERO,GX_LO_CLEAR); else GX_SetBlendMode(GX_BM_BLEND,GX_BL_SRCALPHA,s->blend==BL_ADD?GX_BL_ONE:GX_BL_INVSRCALPHA,GX_LO_CLEAR); }
	int w=!s->glass&&s->write; if (w!=l_write) { l_write=w; GX_SetZMode(GX_TRUE,GX_LEQUAL,w?GX_TRUE:GX_FALSE); }
	if (s->fog!=l_fog) { l_fog=s->fog; GXColor f={fog_rgb>>16,fog_rgb>>8,fog_rgb,255}; GX_SetFog(s->fog?GX_FOG_PERSP_LIN:GX_FOG_NONE,fog_from,fog_to,NEAR_,FAR_,f); } }
static void one(const Strip* s) { apply(s); GX_Begin(GX_TRIANGLESTRIP,GX_VTXFMT0,s->n); const Point* p=point+s->first; for (int i=0;i<s->n;i++,p++) corner(p->x,p->y,p->z,p->c,p->u,p->v); GX_End(); }
static void cover(u32 c) { float d=1; GX_Begin(GX_QUADS,GX_VTXFMT0,4); for (int i=0;i<4;i++) corner((i==1||i==2)?660:-20,i>1?500:-20,1/d,c,0,0); GX_End(); }
/* shadows, as the Dreamcast makes them with closed solids: the chip counts in its see-through channel where a solid stands around what is there, then darkens those places to 120/256 */
static void shadow_pass(void) { GX_SetNumTexGens(0); GX_SetTevOrder(0,GX_TEXCOORDNULL,GX_TEXMAP_NULL,GX_COLOR0A0); GX_SetTevOp(0,GX_PASSCLR); GX_SetFog(GX_FOG_NONE,0,1,NEAR_,FAR_,(GXColor){0,0,0,0}); GX_SetColorUpdate(GX_FALSE); GX_SetAlphaUpdate(GX_TRUE); GX_SetZMode(GX_TRUE,GX_LEQUAL,GX_FALSE);
	for (int pass=0;pass<2;pass++) { GX_SetCullMode(pass?GX_CULL_FRONT:GX_CULL_BACK); GX_SetBlendMode(pass?GX_BM_SUBTRACT:GX_BM_BLEND,GX_BL_ONE,GX_BL_ONE,GX_LO_CLEAR); for (int i=0;i<nsh;i+=36) { GX_Begin(GX_TRIANGLES,GX_VTXFMT0,36); for (int k=0;k<36;k++) corner(sh_[i+k][0],sh_[i+k][1],sh_[i+k][2],0x40,0,0); GX_End(); } }
	GX_SetCullMode(GX_CULL_NONE); GX_SetZMode(GX_FALSE,GX_ALWAYS,GX_FALSE);
	GX_SetBlendMode(GX_BM_BLEND,GX_BL_DSTALPHA,GX_BL_ONE,GX_LO_CLEAR); cover(0xff); cover(0xff); /* any count becomes full */
	GX_SetBlendMode(GX_BM_BLEND,GX_BL_ZERO,GX_BL_SRCALPHA,GX_LO_CLEAR); cover(135); /* full becomes 135/255 */
	GX_SetColorUpdate(GX_TRUE); GX_SetAlphaUpdate(GX_FALSE); GX_SetBlendMode(GX_BM_BLEND,GX_BL_ZERO,GX_BL_INVDSTALPHA,GX_LO_CLEAR); cover(0xffffffff);
	forget(); }
static u32 order[MAXSTRIP];
static int farther(const void* a,const void* b) { u32 i=*(const u32*)a,j=*(const u32*)b; float p=strip_[i].far_,q=strip_[j].far_; return p<q?-1:p>q?1:i<j?-1:1; }
static void draw_picture(float zoom_) { eye_zoom=zoom_; Mtx44 p; float w=NEAR_*320/eye_zoom,h=NEAR_*240/eye_zoom; guFrustum(p,h,-h,-w,w,NEAR_,FAR_); GX_LoadProjectionMtx(p,GX_PERSPECTIVE); if (tex_dirty) { GX_InvalidateTexAll(); tex_dirty=0; } forget(); GX_SetColorUpdate(GX_TRUE); GX_SetAlphaUpdate(GX_FALSE);
	int ng=0; for (u32 i=0;i<nstrip;i++) if (strip_[i].glass) order[ng++]=i; else if (strip_[i].shadowed) one(strip_+i);
	if (nsh) shadow_pass();
	for (u32 i=0;i<nstrip;i++) if (!strip_[i].glass&&!strip_[i].shadowed) one(strip_+i);
	qsort(order,ng,4,farther); for (int i=0;i<ng;i++) one(strip_+order[i]);
	GX_SetZMode(GX_TRUE,GX_LEQUAL,GX_TRUE); GX_SetAlphaUpdate(GX_TRUE); cur^=1; GX_CopyDisp(xfb[cur],GX_TRUE); GX_DrawDone(); VIDEO_SetNextFramebuffer(xfb[cur]); VIDEO_Flush(); VIDEO_WaitVSync(); }
