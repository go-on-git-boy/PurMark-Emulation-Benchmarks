/* main.c : "PS Vita Benchmark": brings the scenes of ../common to the screen of the PS Vita.
   Uses libvita2d (MIT license) for the start of the graphics chip and for its four small ready-made shaders. Every solid thing is drawn in up to
   three layers: its picture times its colour, then the light (which darkens what is there), then the haze (which brightens it). */
#include <vita2d.h>
#include <psp2/display.h>
#include <psp2/audioout.h>
#include <psp2/kernel/threadmgr.h>
#include <psp2/kernel/sysmem.h>
#include <psp2/kernel/processmgr.h>
#include <psp2/power.h>
#include <string.h>
#include <stdlib.h>
#include <math.h>
#define VERSION "VERSION 1"
#define NAME "PS VITA BENCHMARK"
#ifndef N_SHIP
#define N_SHIP 110
#define N_CAR 80
#define N_MAN 72
#define N_BALL 280
#define N_SPARK 2000
#define N_FIRE 28
#define N_BEAM 14
#define N_BURN 4
#endif
#define FAR0 (36*ONE)
#define FAR1 (36*ONE)
#define FAR2 (30*ONE)
#define HOUSESTEP 1
#define TREES 2000
#define TREEMAX 2200
#define BAKED
#define BALLN 10
#define SEEW F(.97)
#define SEEH F(.56)
#include "../common/sim.h"
#include "../common/draw.h"
#include "../common/music.h"
#include "../common/font.h"
#define G(v) ((float)(v)*(1/4096.f))
extern const SceGxmProgram color_v_gxp_start,color_f_gxp_start,texture_v_gxp_start,texture_tint_f_gxp_start;
static SceGxmContext* gx;

/* ---- memory that the graphics chip sees ---- */
static u8* block(const char* name,u32 type,u32 size) { size=(size+0x3ffff)&~0x3ffffu; void* p=0; SceUID id=sceKernelAllocMemBlock(name,type,size,0); sceKernelGetMemBlockBase(id,&p); sceGxmMapMemory(p,size,SCE_GXM_MEMORY_ATTRIB_READ|SCE_GXM_MEMORY_ATTRIB_WRITE); return p; }
#define POOL (6<<20)
static u8 *pool[4],*now; static u32 used; static int turn; static void* part(u32 n) { n=(n+15)&~15u; if (used+n>POOL) return 0; void* p=now+used; used+=n; return p; }

/* ---- pictures, with smaller copies for the distance ---- */
#define T_SKY T_COUNT
#define T_FONT (T_COUNT+1)
#define T_WHITE (T_COUNT+2)
static SceGxmTexture tex[T_COUNT+3],firetex[4]; static u32 flames[256]; static u32* firedata[4]; static u16 fireat[4096];
static u8* store; static u32 stored; static void* keep(u32 n) { n=(n+63)&~63u; void* p=store+stored; stored+=n; return p; }
static u32 swiz(u32 x,u32 y,u32 w,u32 h) { u32 m=0,s=w<h?w:h,b=0; for (u32 k=1;k<s;k<<=1) { m|=(y&k?1u:0u)<<b++; m|=(x&k?1u:0u)<<b++; } u32 l=0; for (u32 k=s;k>1;k>>=1) l++; m|=((w>h?x:y)>>l)<<b; return m; }
static u32 half4(u32 a,u32 b,u32 c,u32 d) { u32 r=0; for (int i=0;i<32;i+=8) r|=(((a>>i&255)+(b>>i&255)+(c>>i&255)+(d>>i&255)+2)>>2)<<i; return r; }
static void picture(int t,int w,int h) { static u32 a[512*512]; for (int y=0;y<h;y++) for (int x=0;x<w;x++) { u32 c; if (t==T_SKY) c=skycolour(x*4096/w,y*4096/h); else if (t==T_FONT) { int g=(y/12)*16+x/8; c=y<48&&(font[g][y%12]>>(x&7)&1)?0xffffffffu:0x00ffffffu; } else if (t==T_WHITE) c=0xffffffffu; else c=texel(t,x*4096/w,y*4096/h); a[y*w+x]=c; }
	int many=1; if (t<T_GLOW) for (int k=w;k>1;k>>=1) many++; u32 all=0; for (int i=0;i<many;i++) all+=(u32)(w>>i)*(u32)(h>>i); u32* d=keep(all*4); sceGxmTextureInitSwizzled(&tex[t],d,SCE_GXM_TEXTURE_FORMAT_U8U8U8U8_ABGR,(u32)w,(u32)h,(u32)many);
	for (int i=0,W=w,H=h;i<many;i++) { for (int y=0;y<H;y++) for (int x=0;x<W;x++) d[swiz((u32)x,(u32)y,(u32)W,(u32)H)]=a[y*W+x]; d+=W*H; if (i+1<many) for (int y=0;y<H/2;y++) for (int x=0;x<W/2;x++) a[y*(W/2)+x]=half4(a[y*2*W+x*2],a[y*2*W+x*2+1],a[(y*2+1)*W+x*2],a[(y*2+1)*W+x*2+1]); W/=2; H/=2; }
	SceGxmTextureFilter f=t==T_FONT?SCE_GXM_TEXTURE_FILTER_POINT:SCE_GXM_TEXTURE_FILTER_LINEAR; sceGxmTextureSetMinFilter(&tex[t],f); sceGxmTextureSetMagFilter(&tex[t],f); if (many>1) sceGxmTextureSetMipFilter(&tex[t],SCE_GXM_TEXTURE_MIP_FILTER_ENABLED); SceGxmTextureAddrMode m=t>=T_GLOW&&t<=T_FIRE&&t!=T_BALL?SCE_GXM_TEXTURE_ADDR_CLAMP:SCE_GXM_TEXTURE_ADDR_REPEAT; sceGxmTextureSetUAddrMode(&tex[t],m); sceGxmTextureSetVAddrMode(&tex[t],t==T_SKY?SCE_GXM_TEXTURE_ADDR_CLAMP:m); }
static void pictures(void) { for (int t=0;t<T_FIRE;t++) if (t!=T_LEAF) picture(t,t==T_GLOW?64:512,t==T_GLOW?64:512); picture(T_SKY,512,256); for (int i=0;i<4;i++) { firedata[i]=keep(4096*4); sceGxmTextureInitSwizzled(&firetex[i],firedata[i],SCE_GXM_TEXTURE_FORMAT_U8U8U8U8_ABGR,64,64,1); sceGxmTextureSetMinFilter(&firetex[i],SCE_GXM_TEXTURE_FILTER_LINEAR); sceGxmTextureSetMagFilter(&firetex[i],SCE_GXM_TEXTURE_FILTER_LINEAR); sceGxmTextureSetUAddrMode(&firetex[i],SCE_GXM_TEXTURE_ADDR_CLAMP); sceGxmTextureSetVAddrMode(&firetex[i],SCE_GXM_TEXTURE_ADDR_CLAMP); } for (int i=0;i<256;i++) flames[i]=flame(i); for (int i=0;i<4096;i++) fireat[i]=(u16)swiz((u32)i&63,(u32)i>>6,64,64); }
static void newfire(void) { u32* d=firedata[turn]; for (int i=0;i<4096;i++) d[fireat[i]]=flames[fire[i]]; tex[T_FIRE]=firetex[turn]; }

/* ---- shaders ---- */
enum { B_SOLID,B_LIGHT,B_ADD,B_MIX,B_GLOW,B_DETAIL,B_COUNT }; static SceGxmFragmentProgram *ftex[B_COUNT],*fcol[B_COUNT]; static SceGxmVertexProgram *vtex,*vcol; static const SceGxmProgramParameter *ptex,*pcol,*ptint;
static SceGxmVertexProgram* vertexprogram(SceGxmShaderPatcher* sp,SceGxmShaderPatcherId id,const SceGxmProgram* g,const char* second,int format,int parts,int stride) { SceGxmVertexAttribute a[2]; memset(a,0,sizeof a); a[0].format=SCE_GXM_ATTRIBUTE_FORMAT_F32; a[0].componentCount=3; a[0].regIndex=(u16)sceGxmProgramParameterGetResourceIndex(sceGxmProgramFindParameterByName(g,"aPosition")); a[1].offset=12; a[1].format=(u8)format; a[1].componentCount=(u8)parts; a[1].regIndex=(u16)sceGxmProgramParameterGetResourceIndex(sceGxmProgramFindParameterByName(g,second)); SceGxmVertexStream s={(u16)stride,SCE_GXM_INDEX_SOURCE_INDEX_16BIT}; SceGxmVertexProgram* v=0; sceGxmShaderPatcherCreateVertexProgram(sp,id,a,2,&s,1,&v); return v; }
static void shaders(void) { SceGxmShaderPatcher* sp=vita2d_get_shader_patcher(); SceGxmShaderPatcherId a,b,c,d; sceGxmShaderPatcherRegisterProgram(sp,&texture_v_gxp_start,&a); sceGxmShaderPatcherRegisterProgram(sp,&texture_tint_f_gxp_start,&b); sceGxmShaderPatcherRegisterProgram(sp,&color_v_gxp_start,&c); sceGxmShaderPatcherRegisterProgram(sp,&color_f_gxp_start,&d);
	vtex=vertexprogram(sp,a,&texture_v_gxp_start,"aTexcoord",SCE_GXM_ATTRIBUTE_FORMAT_F32,2,20); vcol=vertexprogram(sp,c,&color_v_gxp_start,"aColor",SCE_GXM_ATTRIBUTE_FORMAT_U8N,4,16); ptex=sceGxmProgramFindParameterByName(&texture_v_gxp_start,"wvp"); pcol=sceGxmProgramFindParameterByName(&color_v_gxp_start,"wvp"); ptint=sceGxmProgramFindParameterByName(&texture_tint_f_gxp_start,"uTintColor");
	static const u8 f[B_COUNT][2]={{SCE_GXM_BLEND_FACTOR_ONE,SCE_GXM_BLEND_FACTOR_ZERO},{SCE_GXM_BLEND_FACTOR_ONE,SCE_GXM_BLEND_FACTOR_SRC_ALPHA},{SCE_GXM_BLEND_FACTOR_ONE,SCE_GXM_BLEND_FACTOR_ONE},{SCE_GXM_BLEND_FACTOR_SRC_ALPHA,SCE_GXM_BLEND_FACTOR_ONE_MINUS_SRC_ALPHA},{SCE_GXM_BLEND_FACTOR_SRC_ALPHA,SCE_GXM_BLEND_FACTOR_ONE},{SCE_GXM_BLEND_FACTOR_DST_COLOR,SCE_GXM_BLEND_FACTOR_SRC_COLOR}};
	for (int i=0;i<B_COUNT;i++) { SceGxmBlendInfo n; memset(&n,0,sizeof n); n.colorMask=SCE_GXM_COLOR_MASK_ALL; n.colorFunc=SCE_GXM_BLEND_FUNC_ADD; n.alphaFunc=SCE_GXM_BLEND_FUNC_ADD; n.colorSrc=f[i][0]; n.colorDst=f[i][1]; n.alphaSrc=i?SCE_GXM_BLEND_FACTOR_ZERO:SCE_GXM_BLEND_FACTOR_ONE; n.alphaDst=i?SCE_GXM_BLEND_FACTOR_ONE:SCE_GXM_BLEND_FACTOR_ZERO; sceGxmShaderPatcherCreateFragmentProgram(sp,b,SCE_GXM_OUTPUT_REGISTER_FORMAT_UCHAR4,SCE_GXM_MULTISAMPLE_NONE,&n,&texture_v_gxp_start,&ftex[i]); sceGxmShaderPatcherCreateFragmentProgram(sp,d,SCE_GXM_OUTPUT_REGISTER_FORMAT_UCHAR4,SCE_GXM_MULTISAMPLE_NONE,&n,&color_v_gxp_start,&fcol[i]); } }

/* ---- points ---- */
typedef struct { float x,y,z,u,v; } P; typedef struct { float x,y,z; u32 c; } L; /* the light is the alpha of c: 0 dark, 255 as the picture is */
typedef struct { P* p; L* l; int n; } Part; /* a part of the world with its light worked out before */
static const u16* line; static u16 *quadindex,*landindex; static int landcount;
#define DIRS 192
static float dirs[DIRS][3]; static P* mp[M_COUNT]; static L* ml[M_COUNT]; static int mn[M_COUNT]; static Part trees[64],built[ROADS]; static P *landp[64],*landd[64]; static u8* landl[64]; static P* roadp[ROADS]; static int treesize;
static const float sun[3]={.44f,.75f,.49f};
static u32 lit(float d,float a) { float v=a+(d>0?d*.62f:-d*.2f); if (v>1) v=1; return (u32)(v*255)<<24; }
static void models_ready(void) { quadindex=keep(65536/4*6*2); for (int i=0;i<65536/4;i++) { static const u8 q[6]={0,1,2,0,2,3}; for (int k=0;k<6;k++) quadindex[i*6+k]=(u16)(i*4+q[k]); }
	for (int i=0;i<DIRS;i++) { float y=1-2*(i+.5f)/DIRS,r=sqrtf(1-y*y),a=i*2.39996f; dirs[i][0]=r*cosf(a); dirs[i][1]=y; dirs[i][2]=r*sinf(a); }
	for (int k=0;k<M_COUNT;k++) { const Vert* v=vert+mesh[k].first; int n=mesh[k].quads*4; mn[k]=n; if (k==M_TREE) continue; mp[k]=keep((u32)n*sizeof(P)); ml[k]=keep((u32)(n*DIRS)*sizeof(L)); for (int i=0;i<n;i++) { P p={G(v[i].x),G(v[i].y),G(v[i].z),v[i].u*(1/255.f),v[i].v*(1/255.f)}; mp[k][i]=p; for (int d=0;d<DIRS;d++) { L l={p.x,p.y,p.z,lit((v[i].nx*dirs[d][0]+v[i].ny*dirs[d][1]+v[i].nz*dirs[d][2])*(1/126.f),.42f)}; ml[k][d*n+i]=l; } } }
#define STEP 16
	landindex=keep(STEP*STEP*6*2); for (int j=0;j<STEP;j++) for (int i=0;i<STEP;i++) { int a=j*(STEP+1)+i; const int q[6]={a,a+STEP+1,a+STEP+2,a,a+STEP+2,a+1}; for (int k=0;k<6;k++) landindex[landcount++]=(u16)q[k]; }
	for (int c=0;c<64;c++) { int n=(STEP+1)*(STEP+1); landp[c]=keep((u32)n*sizeof(P)); landd[c]=keep((u32)n*sizeof(P)); landl[c]=malloc((u32)n); for (int k=0;k<n;k++) { s32 i=(k%(STEP+1))*8*ONE/STEP,j=(k/(STEP+1))*8*ONE/STEP,x=(c&7)*8*ONE+i,z=(c>>3)*8*ONE+j,h=height(x,z)+(i%ONE||j%ONE?noise(x*4,z*4,256)/24-85:0),d=ONE/2; float a=G(height(x-d,z)-height(x+d,z)),b=G(height(x,z-d)-height(x,z+d)),l=1/sqrtf(a*a+b*b+1); int t=205+(int)(hash((u32)(x>>11),(u32)(z>>11))>>7); if (h<WATER) t=t*2/3; P p={G(i)-4,G(h),G(j)-4,G(i)*.25f,G(j)*.25f}; landp[c][k]=p; p.u=G(i)*1.5f; p.v=G(j)*1.5f; landd[c][k]=p; landl[c][k]=(u8)((lit((a*sun[0]+sun[1]+b*sun[2])*l,.40f)>>24)*(u32)t>>8); } }
	for (int i=0;i<ROADS;i++) { roadp[i]=keep(10*sizeof(P)); for (int k=0;k<=4;k++) for (int e=0;e<2;e++) { int q=(i+e)&(ROADS-1); s32 w=(k-2)*ONE*9/10; P p={G(wrap(road[q].x-road[i].x)+fmul(fcos(road[q].a),w)),G(road[q].y-road[i].y),G(wrap(road[q].z-road[i].z)-fmul(fsin(road[q].a),w)),k*.25f,(float)((i&1)+e)*.5f}; roadp[i][k*2+e]=p; } } }
/* a tree of two cones and a stem: triangles, no see-through leaves */
static int cone(P* p,L* l,int n,const Tree* t,float y0,float y1,float r,int sides,int bark) { float s=G(t->s),X=G(t->x),Y=G(t->y),Z=G(t->z); for (int i=0;i<sides;i++) for (int k=0;k<(bark?6:3);k++) { static const u8 c[6]={0,2,1,1,2,3}; int q=bark?c[k]:k==0?0:k==1?2:1; float a=(i+(q&1))*6.2831853f/sides+t->a*.0001f; if (!bark&&q==2) a=(i+.5f)*6.2831853f/sides+t->a*.0001f; float rr=(bark?r:q==2?0:r)*s,sn=sinf(a),cs=cosf(a); /* q: 0 1 below, 2 3 above */ int up=q>>1; float x=X+cs*rr,y=Y+(up?y1:y0)*s,z=Z+sn*rr; P v={x,y,z,bark?q*.02f+.02f:(cs*r+1)*2,bark?.02f:(up?0:1)*2.f+sn*r}; float d=(cs*sun[0]+sn*sun[2])*.8f+sun[1]*.45f; L w={x,y,z,bark?lit(d,.12f):(u32)((up?.95f:.45f)*(float)(lit(d,.45f)>>24))<<24}; p[n]=v; l[n]=w; n++; } return n; }
static void bake(void) { for (int c=0;c<64;c++) { int n=0,k=treeat[c+1]-treeat[c]; treesize=9*3+8*3+3*6; trees[c].p=keep((u32)(k*treesize)*sizeof(P)); trees[c].l=keep((u32)(k*treesize)*sizeof(L)); for (int i=treeat[c];i<treeat[c+1];i++) { const Tree* t=&tree[i]; n=cone(trees[c].p,trees[c].l,n,t,.35f,1.5f,.62f,9,0); n=cone(trees[c].p,trees[c].l,n,t,1.0f,2.25f,.42f,8,0); n=cone(trees[c].p,trees[c].l,n,t,-.1f,.5f,.09f,3,1); } trees[c].n=n; } }
static int baking; static Part* into;
static void r_mesh(int k,const Mat* a,u32 c);
static void bakehouses(void) { baking=1; for (int i=0;i<ROADS;i++) { built[i].p=keep(2*48*sizeof(P)); built[i].l=keep(2*48*sizeof(L)); built[i].n=0; into=&built[i]; if (i%HOUSESTEP==0) for (int k=0;k<2;k++) house(i,k,0,0,0); } baking=0; }

/* ---- drawing ---- */
typedef struct { float m[16]; } M4; static M4 proj; static float vm[3][3]; static u32 calls,points; static const float hazecolour[3]={.78f,.88f,.98f};
static void matrix(float* o,const s32* m) { float a[4][3]; for (int c=0;c<4;c++) for (int r=0;r<3;r++) a[c][r]=vm[r][0]*G(m[c*3])+vm[r][1]*G(m[c*3+1])+vm[r][2]*G(m[c*3+2]); for (int c=0;c<4;c++) for (int r=0;r<4;r++) o[c*4+r]=proj.m[r]*a[c][0]+proj.m[4+r]*a[c][1]+proj.m[8+r]*a[c][2]+(c==3?proj.m[12+r]:0); }
static int blend=-1,kind=-1,nowtex=-1;
static void layer(int k,int b) { if (kind!=k) sceGxmSetVertexProgram(gx,k?vcol:vtex); if (kind!=k||blend!=b) { sceGxmSetFragmentProgram(gx,k?fcol[b]:ftex[b]); sceGxmSetFrontDepthWriteEnable(gx,b==B_SOLID?SCE_GXM_DEPTH_WRITE_ENABLED:SCE_GXM_DEPTH_WRITE_DISABLED); sceGxmSetFrontDepthBias(gx,0,b==B_LIGHT||b==B_ADD||b==B_DETAIL?-4:0); } kind=k; blend=b; }
static void send(const float* m) { void* u; sceGxmReserveVertexDefaultUniformBuffer(gx,&u); sceGxmSetUniformDataF(u,kind?pcol:ptex,0,16,m); }
static void draw(const void* p,const u16* index,int n,int strip) { sceGxmSetVertexStream(gx,0,p); sceGxmDraw(gx,strip?SCE_GXM_PRIMITIVE_TRIANGLE_STRIP:SCE_GXM_PRIMITIVE_TRIANGLES,SCE_GXM_INDEX_FORMAT_U16,index,(u32)n); calls++; points+=(u32)n; }
static void usetex(int t) { if (t!=nowtex) { sceGxmSetFragmentTexture(gx,0,&tex[t]); nowtex=t; } }
static void tinted(float r,float g,float b,float a) { void* u; sceGxmReserveFragmentDefaultUniformBuffer(gx,&u); float f[4]={r,g,b,a}; sceGxmSetUniformDataF(u,ptint,0,4,f); }
static float hazeat(float d) { d=d*.030f; d*=d; float f=1-1/(1+d+d*d*.5f); return f>.95f?.95f:f; }
static float faraway(const s32* m) { float x=G(m[0]),y=G(m[1]),z=G(m[2]); return sqrtf(x*x+y*y+z*z); }
static void layers(int t,const float* m,const P* p,const L* l,const u16* index,int n,u32 c,float f) { float k=(1-f)*(1/255.f); layer(0,B_SOLID); usetex(t); send(m); tinted((c&255)*k,(c>>8&255)*k,(c>>16&255)*k,1); draw(p,index,n,0); layer(1,B_LIGHT); send(m); draw(l,index,n,0); if (f>.02f) { layer(0,B_ADD); usetex(T_WHITE); send(m); tinted(hazecolour[0]*f,hazecolour[1]*f,hazecolour[2]*f,0); draw(p,index,n,0); } }
static void r_view(const Mat* v) { for (int r=0;r<3;r++) for (int c=0;c<3;c++) vm[r][c]=G(v->m[c*3+r]); }
/* see-through things, gathered; glowing ones are put in order of colour, since their order doesn't matter */
#define QUADS 6000
static P* qp; static int qn,qfrom,qtex=-1,qglow; static u32 qc[QUADS]; static const s32 unit[12]={ONE,0,0,0,ONE,0,0,0,ONE,0,0,0}; static float um[16]; static int flat;
static int bycolour(const void* a,const void* b) { u32 x=qc[*(const u16*)a],y=qc[*(const u16*)b]; return x<y?-1:x>y; }
static void flush(void) { if (qtex<0) return; int n=qn-qfrom; if (n>0&&qp) { layer(0,qglow?B_GLOW:qtex==T_SKY?B_SOLID:B_MIX); if (qtex==T_SKY||flat) sceGxmSetFrontDepthWriteEnable(gx,SCE_GXM_DEPTH_WRITE_DISABLED); usetex(qtex); static u16 o[QUADS]; for (int i=0;i<n;i++) o[i]=(u16)(qfrom+i); if (qglow&&n>8) qsort(o,(u32)n,2,bycolour); u16* x=part((u32)n*12); if (x) for (int i=0;i<n;) { int j=i; u32 c=qc[o[i]]; for (;j<n&&qc[o[j]]==c;j++) for (int k=0;k<6;k++) { static const u8 q[6]={0,1,2,0,2,3}; x[j*6+k]=(u16)(o[j]*4+q[k]); } send(um); tinted((c&255)*(1/255.f),(c>>8&255)*(1/255.f),(c>>16&255)*(1/255.f),(c>>24)*(1/255.f)); draw(qp,x+i*6,(j-i)*6,0); i=j; } blend=-1; kind=-1; } qtex=-1; }
static P* quad(int t,int glow,u32 c) { if (!qp||qn>=QUADS) { static P none[4]; return none; } if (qtex!=t||qglow!=glow) { flush(); qtex=t; qglow=glow; qfrom=qn; } qc[qn]=c; return qp+4*qn++; }
static void r_quad(int t,const s32 p[4][3],u32 c,int glow) { if (!(c>>24)) return; if (t==T_GLOW) c&=0xf8ffffffu; P* q=quad(t,glow&&t==T_GLOW,c); for (int k=0;k<4;k++) { q[k].x=G(p[k][0]); q[k].y=G(p[k][1]); q[k].z=G(p[k][2]); q[k].u=k==1||k==2; q[k].v=k>1; } }
static void r_mesh(int k,const Mat* a,u32 c) { if (baking) { Part* b=into; float m[12]; for (int i=0;i<12;i++) m[i]=G(a->m[i]); const Vert* v=vert+mesh[k].first; for (int i=0;i<mn[k];i++) { P p=mp[k][i]; float o[3],n[3],l=0; for (int j=0;j<3;j++) { o[j]=m[j]*p.x+m[3+j]*p.y+m[6+j]*p.z+m[9+j]; n[j]=m[j]*v[i].nx+m[3+j]*v[i].ny+m[6+j]*v[i].nz; l+=n[j]*n[j]; } p.x=o[0]; p.y=o[1]; p.z=o[2]; float d=(n[0]*sun[0]+n[1]*sun[1]+n[2]*sun[2])/sqrtf(l+.01f); L w={o[0],o[1],o[2],lit(d,.45f)}; b->p[b->n]=p; b->l[b->n++]=w; } return; }
	flush(); float l[3],e=0; for (int j=0;j<3;j++) { l[j]=G(a->m[j*3])*sun[0]+G(a->m[j*3+1])*sun[1]+G(a->m[j*3+2])*sun[2]; } int best=0; e=-9; for (int i=0;i<DIRS;i++) { float d=l[0]*dirs[i][0]+l[1]*dirs[i][1]+l[2]*dirs[i][2]; if (d>e) { e=d; best=i; } } float m[16]; matrix(m,a->m); layers(mesh[k].tex,m,mp[k],ml[k]+best*mn[k],quadindex,mn[k]/4*6,c,hazeat(faraway(a->m+9))); }
static void at(float* m,s32 x,s32 y,s32 z) { s32 a[12]={ONE,0,0,0,ONE,0,0,0,ONE,x,y,z}; matrix(m,a); }
static void r_trees(int c,s32 x,s32 y,s32 z,int many) { int n=0; for (int i=treeat[c];i<treeat[c+1]&&tree[i].rare<many;i++) n++; if (!n) return; flush(); float m[16]; at(m,x,y,z); s32 p[3]={x,y,z}; layers(T_GRASS,m,trees[c].p,trees[c].l,line,n*treesize,0xffa0f0c0u,hazeat(faraway(p))); }
static void r_houses(int i,s32 x,s32 y,s32 z) { flush(); float m[16]; at(m,x,y,z); s32 p[3]={x,y,z}; layers((i/HOUSESTEP)&1?T_CLOTH:T_HOUSE,m,built[i].p,built[i].l,quadindex,built[i].n/4*6,0xffffffffu,hazeat(faraway(p))); }
static int wetn; static struct { s32 x,z; } wet[80];
/* light and haze of the land in one layer, worked out for every point and picture */
HOT static void shaded(L* o,const P* p,const u8* l,int n,float x,float y,float z,int all) { for (int i=0;i<n;i++) { float a=p[i].x+x,b=p[i].y+y,c=p[i].z+z,f=hazeat(sqrtf(a*a+b*b+c*c)); o[i].x=p[i].x; o[i].y=p[i].y; o[i].z=p[i].z; float s=(1-f)*(l?l[i]:all); o[i].c=(u32)(hazecolour[0]*255*f)|(u32)(hazecolour[1]*255*f)<<8|(u32)(hazecolour[2]*255*f)<<16|(u32)s<<24; } }
static void r_chunk(int cx,int cz,s32 x,s32 y,s32 z,s32 dist) { flush(); int c=cz*8+cx,n=(STEP+1)*(STEP+1); float m[16]; at(m,x,y,z); layer(0,B_SOLID); usetex(T_GRASS); send(m); tinted(1,1,1,1); draw(landp[c],landindex,landcount,0); if (dist<20*ONE) { layer(0,B_DETAIL); usetex(T_CLOTH); send(m); tinted(.8f,.8f,.8f,1); draw(landd[c],landindex,landcount,0); } L* l=part((u32)n*sizeof(L)); if (l) { shaded(l,landp[c],landl[c],n,G(x),G(y),G(z),0); layer(1,B_LIGHT); send(m); draw(l,landindex,landcount,0); }
	if (wetn<80) { int w=0; for (int j=0;j<=8;j+=2) for (int i=0;i<=8;i+=2) w|=hmap[(cz*8+j)&63][(cx*8+i)&63]<WATER; if (w) { wet[wetn].x=x; wet[wetn++].z=z; } } }
static void r_road(int i,s32 x,s32 y,s32 z) { flush(); float m[16]; at(m,x,y,z); layer(0,B_SOLID); usetex(T_ROAD); send(m); tinted(1,1,1,1); draw(roadp[i],line,10,1); L* l=part(10*sizeof(L)); if (l) { shaded(l,roadp[i],0,10,G(x),G(y),G(z),225); layer(1,B_LIGHT); send(m); draw(l,line,10,1); } }
static void water(void) { flush(); float t=step*.004f; for (int i=0;i<wetn;i++) for (int k=0;k<16;k++) { float x=G(wet[i].x)-4+(k&3)*2,z=G(wet[i].z)-4+(k>>2)*2; P* q=quad(T_WATER,0,0xb8ffffffu); for (int a=0;a<4;a++) { float X=x+(a==1||a==2)*2,Z=z+(a>1)*2; s32 wx=(s32)(X*4096)+cam.x,wz=(s32)(Z*4096)+cam.z; q[a].x=X; q[a].y=G(WATER-cam.y+(fsin(wx*5+step*300)+fsin(wz*7+step*220))/28); q[a].z=Z; q[a].u=G(wx&0x7fff)*.25f+t+(((a==1||a==2)&&(wx&0x7fff)<4096)?2:0); q[a].v=G(wz&0x7fff)*.25f+t+((a>1&&(wz&0x7fff)<4096)?2:0); } } wetn=0; flush(); }
static void sky(void) { for (int i=0;i<24;i++) { P* q=quad(T_SKY,0,0xffffffffu); for (int c=0;c<4;c++) { int r=c==1||c==2,d=c>1; s32 a=(i+r)*65536/24; q[c].x=G(fsin(a))*45; q[c].y=d?-7:26; q[c].z=G(fcos(a))*45; q[c].u=(i+r)*(1/6.f); q[c].v=d; } } flush(); }
static void perspective(void) { float n=.3f,f=80,t=1/tanf(28*3.14159265f/180); memset(&proj,0,sizeof proj); proj.m[0]=t*544/960; proj.m[5]=t; proj.m[10]=(f+n)/(n-f); proj.m[11]=-1; proj.m[14]=2*f*n/(n-f); }
static void flatmode(void) { flush(); memset(&proj,0,sizeof proj); proj.m[0]=2/960.f; proj.m[5]=-2/544.f; proj.m[10]=1; proj.m[12]=-1; proj.m[13]=1; proj.m[15]=1; memset(vm,0,sizeof vm); vm[0][0]=vm[1][1]=vm[2][2]=1; matrix(um,unit); flat=1; sceGxmSetFrontDepthFunc(gx,SCE_GXM_DEPTH_FUNC_ALWAYS); }
static void afresh(void) { blend=kind=nowtex=-1; flat=0; sceGxmSetCullMode(gx,SCE_GXM_CULL_NONE); sceGxmSetFrontDepthFunc(gx,SCE_GXM_DEPTH_FUNC_LESS_EQUAL); }
static void draw3d(void) {
#ifdef NODRAW /* for testing the timing alone */
	{ afresh(); return; }
#endif
	afresh(); perspective(); looking(); r_view(&view); matrix(um,unit); wetn=0; sky(); scenery(); water(); }

/* ---- letters and pages ---- */
#define LW 8
#define LH 12
#define SW 960
#define SH 544
#define BIG 4
#define SMALL 2
#define REALCLOCK
#define RATE 5994
#define FULL "60.0 60.0 60.0 60.0"
static void rect(int t,float x,float y,float w,float h,float u0,float v0,float u1,float v1,u32 c) { P* q=quad(t,0,c); for (int k=0;k<4;k++) { int r=k==1||k==2,d=k>1; q[k].x=x+(r?w:0); q[k].y=y+(d?h:0); q[k].z=.5f; q[k].u=r?u1:u0; q[k].v=d?v1:v0; } }
static void text(int x,int y,int size,const char* s,u32 c) { for (;*s;s++,x+=LW*size) { int g=*s-32; if (g>0) rect(T_FONT,(float)x,(float)y,(float)(LW*size),(float)(LH*size),(g&15)/16.f,(g>>4)*12/64.f,((g&15)+1)/16.f,((g>>4)+1)*12/64.f,c); } }
static void startframe(void) { turn=(turn+1)&3; now=pool[turn]; used=0; qp=part(QUADS*4*sizeof(P)); qn=0; qtex=-1; calls=points=0; }
static u32 ticks(void) { return (u32)(sceKernelGetProcessTimeWide()*5994/100000000); }
static void rest(u32 t) { while (ticks()<t) sceDisplayWaitVblankStart(); }
static void pagebegin(void) { startframe(); vita2d_start_drawing(); afresh(); flatmode(); rect(T_WHITE,0,0,960,544,0,0,1,1,0xff241812u); }
static void pageend(void) { flush(); vita2d_end_drawing(); vita2d_swap_buffers(); }
static void hook_scene(int sc) { (void)sc; }

/* ---- sound: an own mixer in its own thread ---- */
static struct { const s8* w; u32 at,add,len; int loop,l,r,wave; } vo[VOICES]; static float half[193]; static SceUID soundlock;
static float tonef(int t) { int o=0; while (t<0) { t+=192; o--; } while (t>=192) { t-=192; o++; } float f=440*half[t]; while (o<0) { f*=.5f; o++; } while (o>0) { f*=2; o--; } return f; }
static void s_play(int v,int w,int tone,int loud,int side) { sceKernelLockMutex(soundlock,1,0); if (!loud) { vo[v].w=0; vo[v].wave=-1; } else { u32 add=(u32)((w<3?tonef(tone)*LOOPLEN:16384*tonef(tone)/440)*(65536/48000.f)); vo[v].l=loud*(127-side)/40; vo[v].r=loud*side/40; vo[v].add=add; if (!(w<3&&vo[v].wave==w&&vo[v].w)) { vo[v].at=0; vo[v].len=(u32)wlen[w]<<16; vo[v].loop=w<3; vo[v].wave=w; vo[v].w=wave[w]; } } sceKernelUnlockMutex(soundlock,1); }
static int sounds(SceSize n,void* a) { (void)n; (void)a; static s16 out[2][512*2]; int port=sceAudioOutOpenPort(SCE_AUDIO_OUT_PORT_TYPE_MAIN,512,48000,SCE_AUDIO_OUT_MODE_STEREO),k=0; for (;;) { static s32 m[1024]; memset(m,0,sizeof m); sceKernelLockMutex(soundlock,1,0); for (int v=0;v<VOICES;v++) if (vo[v].w) for (int i=0;i<512;i++) { u32 p=vo[v].at>>16,f=vo[v].at>>8&255,q=p+1; if (q>=vo[v].len>>16) q=vo[v].loop?0:p; s32 s=vo[v].w[p]*(s32)(256-f)+vo[v].w[q]*(s32)f; m[i*2]+=(s*vo[v].l)>>8; m[i*2+1]+=(s*vo[v].r)>>8; vo[v].at+=vo[v].add; if (vo[v].at>=vo[v].len) { if (vo[v].loop) vo[v].at%=vo[v].len; else { vo[v].w=0; break; } } } sceKernelUnlockMutex(soundlock,1); for (int i=0;i<1024;i++) { s32 s=m[i]>>1; out[k][i]=(s16)(s>32767?32767:s<-32768?-32768:s); } sceAudioOutOutput(port,out[k]); k^=1; } return 0; }
static void soundready(void) { waves(); half[0]=1; for (int i=1;i<193;i++) half[i]=half[i-1]*1.00361640f; for (int i=0;i<VOICES;i++) vo[i].wave=-1; soundlock=sceKernelCreateMutex("sound",0,0,0); SceUID t=sceKernelCreateThread("sound",sounds,0x10000100-32,0x4000,0,0,0); sceKernelStartThread(t,0,0); }

static void hook_time(int x,int y); static void shown(int sc);
#include "../common/run.h"
static u32 mostcalls[4],mostpoints[4],mostused[4]; static void hook_time(int x,int y) { char q[16]; for (int i=0;i<4;i++) { num(q,(int)mostcalls[i],5); text(x+i*170,y,2,q,YELLOW); num(q,(int)mostpoints[i]/1000,5); text(x+i*170+80,y,2,q,GREEN); num(q,(int)mostused[i]>>10,5); text(x+i*170,y+26,2,q,WHITE); } }
#define GLOWS 6
static vita2d_texture* back;
/* BATTLE: the finished view is laid over itself several times, larger each time, so that bright things shine */
static void shine(void) { flatmode(); for (int k=0;k<GLOWS;k++) { float g=k*11.f; tex[T_LEAF]=back->gxm_tex; rect(T_LEAF,-g,-g*.57f,960+2*g,544+2*g*.57f,0,0,1,1,0xffffffffu); if (k) { qglow=1; qc[qn-1]=0x12ffffffu; } flush(); } }
static void shown(int sc) { startframe(); if (sc==3) { newfire(); vita2d_start_drawing_advanced(back,1); draw3d(); flush(); vita2d_end_drawing(); vita2d_start_drawing_advanced(0,2); afresh(); shine(); } else { vita2d_start_drawing_advanced(0,0); draw3d(); }
	flatmode(); text(28,480,4,names[sc],WHITE); { char q[8]={(char)('1'+sc),' ','O','F',' ','4',0}; text(840,496,2,q,YELLOW); }
#ifdef TIME
	{ char q[12]; num(q,(int)calls,6); text(8,8,2,q,WHITE); num(q,(int)points,7); text(120,8,2,q,GREEN); }
#endif
	flush(); vita2d_end_drawing(); vita2d_swap_buffers(); if (calls>mostcalls[sc]) mostcalls[sc]=calls; if (points>mostpoints[sc]) mostpoints[sc]=points; if (used>mostused[sc]) mostused[sc]=used; }
int main(void) {
	scePowerSetArmClockFrequency(444); scePowerSetBusClockFrequency(222); scePowerSetGpuClockFrequency(222); vita2d_init(); vita2d_set_clear_color(0xff241812u); gx=vita2d_get_context(); line=vita2d_get_linear_indices(); shaders(); store=block("store",SCE_KERNEL_MEMBLOCK_TYPE_USER_RW_UNCACHE,64<<20); for (int i=0;i<4;i++) pool[i]=block("pool",SCE_KERNEL_MEMBLOCK_TYPE_USER_RW_UNCACHE,POOL); back=vita2d_create_empty_texture_rendertarget(960,544,SCE_GXM_TEXTURE_FORMAT_A8B8G8R8); vita2d_texture_set_filters(back,SCE_GXM_TEXTURE_FILTER_LINEAR,SCE_GXM_TEXTURE_FILTER_LINEAR);
	sines(); models(); world(); forest(); picture(T_FONT,128,64); picture(T_WHITE,8,8); title(); u32 t0=ticks(); models_ready(); bake(); bakehouses(); pictures(); soundready(); rest(t0+240); whole(); for (;;) sceKernelDelayThread(100000); return 0; }
