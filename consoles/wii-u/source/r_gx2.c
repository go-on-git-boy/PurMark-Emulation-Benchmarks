/* r_gx2.c : draws on the Wii U (GX2) and is its platform: picture, clock, sound, Home button */
#include "bench.h"
#include <coreinit/time.h>
#include <coreinit/debug.h>
#include <coreinit/thread.h>
#include <coreinit/semaphore.h>
#include <coreinit/cache.h>
#include <gx2/clear.h>
#include <gx2/context.h>
#include <gx2/draw.h>
#include <gx2/display.h>
#include <gx2/event.h>
#include <gx2/mem.h>
#include <gx2/registers.h>
#include <gx2/sampler.h>
#include <gx2/shaders.h>
#include <gx2/state.h>
#include <gx2/surface.h>
#include <gx2/swap.h>
#include <gx2/texture.h>
#include <gx2/utils.h>
#include <proc_ui/procui.h>
#include <sndcore2/core.h>
#include <sndcore2/voice.h>
#include <sndcore2/device.h>
#include <sndcore2/drcvs.h>
#include <whb/gfx.h>
#include <whb/proc.h>
#include <malloc.h>
#include <math.h>
#include <stdlib.h>
#include <string.h>
#ifndef SHADERS
#define SHADERS "wiiu/shaders.h"
#endif
#include SHADERS
#ifndef SAME
#define SAME "????????"
#endif
#define W 1280
#define H 720
#define SH 2048
#define NB 5
const char p_name[]="WII U BENCHMARK"; const int p_clock=1; const char p_same[]=SAME;
const char* const p_info[]={"1280 BY 720, FULL SPEED IS 60 FPS","","THE FPS ARE MEASURED IN REAL TIME, SO A SLOW","EMULATOR SHOWS LESS THAN 60. LEAVE ITS SPEED","LIMIT ON.",0};
static OSTime t0;
uint64_t p_usec(void) { return OSTicksToMicroseconds(OSGetSystemTime()-t0); }
uint32_t p_vblanks(void) { return (uint32_t)(p_usec()*3/50000); }
void p_text(const char* s) { OSReport("%s\n",s); }
extern void* GfxHeapAllocMEM1(uint32_t size,uint32_t align); /* the fast 32 MB, from the library's own heap */

/* ---- memory for pictures ---- */
static GX2ColorBuffer hdr,bl[NB*2]; static GX2DepthBuffer dep,sdep; static GX2Texture thdr,tbl[NB*2],tsh; static volatile int lost=1;
static void* mem2(uint32_t n,uint32_t a) { void* p=memalign(a<64?64:a,(n+63)&~63u); if (!p) p_text("no memory left"); return p; }
static void surface(GX2Surface* s,int w,int h,GX2SurfaceFormat f,GX2SurfaceUse u) { s->use=u; s->dim=GX2_SURFACE_DIM_TEXTURE_2D; s->width=w; s->height=h; s->depth=1; s->mipLevels=1; s->format=f; s->aa=GX2_AA_MODE1X; s->tileMode=GX2_TILE_MODE_DEFAULT; GX2CalcSurfaceSizeAndAlignment(s); }
static void view(GX2Texture* t,const GX2Surface* s,uint32_t map) { memset(t,0,sizeof *t); t->surface=*s; t->viewNumMips=s->mipLevels; t->viewNumSlices=1; t->compMap=map; GX2InitTextureRegs(t); }
#define RGBA GX2_COMP_MAP(GX2_SQ_SEL_R,GX2_SQ_SEL_G,GX2_SQ_SEL_B,GX2_SQ_SEL_A)
#define ONLYR GX2_COMP_MAP(GX2_SQ_SEL_R,GX2_SQ_SEL_R,GX2_SQ_SEL_R,GX2_SQ_SEL_1)
static void colour(GX2ColorBuffer* c,GX2Texture* t,int w,int h) { void* old=c->surface.image; int first=!c->surface.width; if (first) { surface(&c->surface,w,h,GX2_SURFACE_FORMAT_FLOAT_R16_G16_B16_A16,GX2_SURFACE_USE_TEXTURE|GX2_SURFACE_USE_COLOR_BUFFER); c->viewNumSlices=1; } void* p=GfxHeapAllocMEM1(c->surface.imageSize,c->surface.alignment); if (!p) p=((uint32_t)old>>28)==0xf||!old?mem2(c->surface.imageSize,c->surface.alignment):old; c->surface.image=p; GX2InitColorBufferRegs(c); GX2Invalidate(GX2_INVALIDATE_MODE_CPU|GX2_INVALIDATE_MODE_COLOR_BUFFER,p,c->surface.imageSize); view(t,&c->surface,RGBA); }
static void depth(GX2DepthBuffer* d,int w,int h,int fast) { void* old=d->surface.image; if (!d->surface.width) { surface(&d->surface,w,h,GX2_SURFACE_FORMAT_FLOAT_R32,GX2_SURFACE_USE_DEPTH_BUFFER|GX2_SURFACE_USE_TEXTURE); d->viewNumSlices=1; d->depthClear=1; } void* p=fast?GfxHeapAllocMEM1(d->surface.imageSize,d->surface.alignment):0; if (!p) p=((uint32_t)old>>28)==0xf||!old?mem2(d->surface.imageSize,d->surface.alignment):old; d->surface.image=p; GX2InitDepthBufferRegs(d); GX2Invalidate(GX2_INVALIDATE_MODE_CPU|GX2_INVALIDATE_MODE_DEPTH_BUFFER,p,d->surface.imageSize); }
static void targets(void) { lost=0; colour(&hdr,&thdr,W,H); depth(&dep,W,H,1); for (int i=0;i<NB*2;i++) { int k=1+i/2; colour(&bl[i],&tbl[i],W>>k,H>>k); } if (!sdep.surface.image) { depth(&sdep,SH,SH,0); view(&tsh,&sdep.surface,ONLYR); } }
static uint32_t released(void* x) { (void)x; lost=1; return 0; }

/* ---- shaders ---- */
static WHBGfxShaderGroup gm,gs,gp,gb,gf;
static int vo(WHBGfxShaderGroup* g,const char* n) { GX2UniformVar* u=GX2GetVertexUniformVar(g->vertexShader,n); int o=u?(int)u->offset:-1; if (o<0) { p_text("a value of a vertex shader is missing"); p_text(n); } return o; }
static int po(WHBGfxShaderGroup* g,const char* n) { GX2UniformVar* u=GX2GetPixelUniformVar(g->pixelShader,n); int o=u?(int)u->offset:-1; if (o<0) { p_text("a value of a pixel shader is missing"); p_text(n); } return o; }
static int so(WHBGfxShaderGroup* g,const char* n) { int o=-1; for (uint32_t i=0;i<g->pixelShader->samplerVarCount;i++) if (!strcmp(g->pixelShader->samplerVars[i].name,n)) o=g->pixelShader->samplerVars[i].location; if (o<0) { p_text("a texture of a shader is missing"); p_text(n); } return o; }
static void vset(int o,int n,const void* p) { if (o>=0) GX2SetVertexUniformReg(o,n,p); }
static void pset(int o,int n,const void* p) { if (o>=0) GX2SetPixelUniformReg(o,n,p); }
static void use(WHBGfxShaderGroup* g) { GX2SetFetchShader(&g->fetchShader); GX2SetVertexShader(g->vertexShader); GX2SetPixelShader(g->pixelShader); }
static void load(WHBGfxShaderGroup* g,const void* d) { if (!WHBGfxLoadGFDShaderGroup(g,0,d)) p_text("a shader can't be loaded"); }
static struct { int vp,sm,bn,vt,vf,tx,sh,fl,tint,eye,sun,sunc,skyc,grdc,fogc,fogd,ft; } um; static struct { int sm,bn,tx,fl; } us; static struct { int vp,tx; } up; static struct { int tx,dr; } ub; static struct { int tx,b[5],glow; } uf;
static GX2Sampler s_rep,s_clamp,s_shadow;

/* ---- textures and models ---- */
static GX2Texture texs[64]; static int ntex; static struct { void* v; void* i; uint32_t nv,ni; } mesh[2600]; static int nmesh;
typedef struct { float x,y,z,u,v; uint8_t c[4]; } SV; static SV* svs[3]; static SV* qvs[3]; /* glows; letters and boxes. One for each picture that may still be drawn */ static uint32_t* svix; static int svn;
#define SVMAX (MAXSPR>MAXQUAD?MAXSPR:MAXQUAD)
static void setup(void) { static int done; if (done) return; done=1; load(&gm,sh_main); load(&gs,sh_shadow); load(&gp,sh_sprite); load(&gb,sh_blur); load(&gf,sh_final);
	WHBGfxInitShaderAttribute(&gm,"p",0,0,GX2_ATTRIB_FORMAT_FLOAT_32_32_32); WHBGfxInitShaderAttribute(&gm,"nb",0,12,GX2_ATTRIB_FORMAT_SNORM_8_8_8_8); WHBGfxInitShaderAttribute(&gm,"t",0,16,GX2_ATTRIB_FORMAT_FLOAT_32_32); WHBGfxInitShaderAttribute(&gm,"c",0,24,GX2_ATTRIB_FORMAT_UNORM_8_8_8_8); WHBGfxInitFetchShader(&gm);
	WHBGfxInitShaderAttribute(&gs,"p",0,0,GX2_ATTRIB_FORMAT_FLOAT_32_32_32); WHBGfxInitShaderAttribute(&gs,"nb",0,12,GX2_ATTRIB_FORMAT_SNORM_8_8_8_8); WHBGfxInitShaderAttribute(&gs,"t",0,16,GX2_ATTRIB_FORMAT_FLOAT_32_32); WHBGfxInitFetchShader(&gs);
	WHBGfxInitShaderAttribute(&gp,"p",0,0,GX2_ATTRIB_FORMAT_FLOAT_32_32_32); WHBGfxInitShaderAttribute(&gp,"t",0,12,GX2_ATTRIB_FORMAT_FLOAT_32_32); WHBGfxInitShaderAttribute(&gp,"c",0,20,GX2_ATTRIB_FORMAT_UNORM_8_8_8_8); WHBGfxInitFetchShader(&gp); WHBGfxInitFetchShader(&gb); WHBGfxInitFetchShader(&gf);
	um.vp=vo(&gm,"vp"); um.sm=vo(&gm,"sm"); um.bn=vo(&gm,"bn"); um.vt=vo(&gm,"time"); um.vf=vo(&gm,"flags"); um.tx=so(&gm,"tx"); um.sh=so(&gm,"sh"); um.fl=po(&gm,"flags"); um.tint=po(&gm,"tint"); um.eye=po(&gm,"eye"); um.sun=po(&gm,"sun"); um.sunc=po(&gm,"sunc"); um.skyc=po(&gm,"skyc"); um.grdc=po(&gm,"grdc"); um.fogc=po(&gm,"fogc"); um.fogd=po(&gm,"fogd");
	us.sm=vo(&gs,"sm"); us.bn=vo(&gs,"bn"); us.tx=so(&gs,"tx"); us.fl=po(&gs,"flags"); up.vp=vo(&gp,"vp"); up.tx=so(&gp,"tx"); ub.tx=so(&gb,"tx"); ub.dr=po(&gb,"dr"); uf.tx=so(&gf,"tx"); uf.glow=po(&gf,"glow"); static const char* bn[]={"b0","b1","b2","b3","b4"}; for (int i=0;i<NB;i++) uf.b[i]=so(&gf,bn[i]);
	GX2InitSampler(&s_rep,GX2_TEX_CLAMP_MODE_WRAP,GX2_TEX_XY_FILTER_MODE_LINEAR); GX2InitSamplerXYFilter(&s_rep,GX2_TEX_XY_FILTER_MODE_LINEAR,GX2_TEX_XY_FILTER_MODE_LINEAR,GX2_TEX_ANISO_RATIO_4_TO_1); GX2InitSamplerZMFilter(&s_rep,GX2_TEX_Z_FILTER_MODE_NONE,GX2_TEX_MIP_FILTER_MODE_LINEAR); GX2InitSamplerLOD(&s_rep,0,13,0);
	GX2InitSampler(&s_clamp,GX2_TEX_CLAMP_MODE_CLAMP,GX2_TEX_XY_FILTER_MODE_LINEAR); GX2InitSampler(&s_shadow,GX2_TEX_CLAMP_MODE_CLAMP,GX2_TEX_XY_FILTER_MODE_LINEAR); GX2InitSamplerDepthCompare(&s_shadow,GX2_COMPARE_FUNC_LEQUAL);
	for (int i=0;i<3;i++) { svs[i]=mem2(MAXSPR*4*sizeof(SV),64); qvs[i]=mem2(MAXQUAD*4*sizeof(SV),64); } svix=mem2(SVMAX*24,64); for (int i=0;i<SVMAX;i++) { static const int o[6]={0,1,2,0,2,3}; for (int k=0;k<6;k++) svix[i*6+k]=i*4+o[k]; } GX2Invalidate(GX2_INVALIDATE_MODE_CPU_ATTRIBUTE_BUFFER,svix,SVMAX*24); }
int r_tex(int s,const uint32_t* px,int fl) { setup(); int cl=fl&F_CLAMP,lv=1; if (!cl) for (int k=s;k>1;k>>=1) lv++; GX2Surface a; memset(&a,0,sizeof a); a.use=GX2_SURFACE_USE_TEXTURE; a.dim=GX2_SURFACE_DIM_TEXTURE_2D; a.width=a.height=s; a.depth=1; a.mipLevels=lv; a.format=GX2_SURFACE_FORMAT_UNORM_R8_G8_B8_A8; a.aa=GX2_AA_MODE1X; GX2Surface b=a; b.tileMode=GX2_TILE_MODE_DEFAULT; a.tileMode=GX2_TILE_MODE_LINEAR_ALIGNED; GX2CalcSurfaceSizeAndAlignment(&a); GX2CalcSurfaceSizeAndAlignment(&b);
	a.image=mem2(a.imageSize,a.alignment); b.image=mem2(b.imageSize,b.alignment); if (lv>1) { a.mipmaps=mem2(a.mipmapSize,a.alignment); b.mipmaps=mem2(b.mipmapSize,b.alignment); }
	uint8_t* q=malloc(s*s*4); memcpy(q,px,s*s*4); for (int l=0,k=s;l<lv;l++,k>>=1) { GX2Surface m=a; m.width=m.height=k; m.mipLevels=1; GX2CalcSurfaceSizeAndAlignment(&m); /* its line length */ uint8_t* d=l==0?a.image:(uint8_t*)a.mipmaps+(l==1?0:a.mipLevelOffset[l-1]); for (int y=0;y<k;y++) memcpy(d+y*m.pitch*4,q+y*k*4,k*4); int h=k/2; for (int y=0;y<h;y++) for (int x=0;x<h;x++) for (int c=0;c<4;c++) { int v=q[(y*2*k+x*2)*4+c]+q[(y*2*k+x*2+1)*4+c]+q[((y*2+1)*k+x*2)*4+c]+q[((y*2+1)*k+x*2+1)*4+c]; q[(y*h+x)*4+c]=(v+2)>>2; } } free(q);
	GX2Invalidate(GX2_INVALIDATE_MODE_CPU_TEXTURE,a.image,a.imageSize); GX2Invalidate(GX2_INVALIDATE_MODE_CPU,b.image,b.imageSize); if (lv>1) { GX2Invalidate(GX2_INVALIDATE_MODE_CPU_TEXTURE,a.mipmaps,a.mipmapSize); GX2Invalidate(GX2_INVALIDATE_MODE_CPU,b.mipmaps,b.mipmapSize); }
	for (int l=0;l<lv;l++) GX2CopySurface(&a,l,0,&b,l,0); GX2DrawDone(); GX2Invalidate(GX2_INVALIDATE_MODE_TEXTURE,b.image,b.imageSize); if (lv>1) GX2Invalidate(GX2_INVALIDATE_MODE_TEXTURE,b.mipmaps,b.mipmapSize); GX2SetContextState(WHBGfxGetTVContextState()); free(a.image); free(a.mipmaps); view(&texs[ntex],&b,RGBA); return ntex++; }
int r_mesh(const BVtx* v,int nv,const uint16_t* ix,int ni) { setup(); if (nmesh>=2600) { p_text("too many models"); return 0; } void* a=mem2(nv*sizeof(BVtx),64); void* b=mem2(ni*2,64); memcpy(a,v,nv*sizeof(BVtx)); memcpy(b,ix,ni*2); GX2Invalidate(GX2_INVALIDATE_MODE_CPU_ATTRIBUTE_BUFFER,a,nv*sizeof(BVtx)); GX2Invalidate(GX2_INVALIDATE_MODE_CPU_ATTRIBUTE_BUFFER,b,ni*2); mesh[nmesh].v=a; mesh[nmesh].i=b; mesh[nmesh].nv=nv; mesh[nmesh].ni=ni; return nmesh++; }

/* ---- a picture ---- */
static void mul44(float* o,const float* a,const float* b) { for (int c=0;c<4;c++) for (int r=0;r<4;r++) { float s=0; for (int k=0;k<4;k++) s+=a[k*4+r]*b[c*4+k]; o[c*4+r]=s; } }
static void blend(int m) { /* 0 off, 1 see-through, 2 add */ GX2SetColorControl(GX2_LOGIC_OP_COPY,m?0xff:0,FALSE,TRUE); if (m) GX2SetBlendControl(GX2_RENDER_TARGET_0,m==1?GX2_BLEND_MODE_SRC_ALPHA:GX2_BLEND_MODE_ONE,m==1?GX2_BLEND_MODE_INV_SRC_ALPHA:GX2_BLEND_MODE_ONE,GX2_BLEND_COMBINE_MODE_ADD,FALSE,GX2_BLEND_MODE_ONE,GX2_BLEND_MODE_ZERO,GX2_BLEND_COMBINE_MODE_ADD); }
static void zset(int test,int write) { GX2SetDepthOnlyControl(test,write,GX2_COMPARE_FUNC_LEQUAL); }
static void area(int w,int h) { GX2SetViewport(0,0,w,h,0,1); GX2SetScissor(0,0,w,h); }
static void cull(int on,int offset) { GX2SetPolygonControl(GX2_FRONT_FACE_CCW,FALSE,on,FALSE,GX2_POLYGON_MODE_TRIANGLE,GX2_POLYGON_MODE_TRIANGLE,offset,offset,FALSE); }
static void list(int pass) { /* 0 shadow, 1 solid, 2 see-through, 3 sky */ int lt=-1,lf=-1,lb=-1; uint32_t lc=0; int first=1; for (int i=0;i<ndraws;i++) { const Draw* d=&draws[i]; int f=d->flags; if (pass==0) { if (!(f&F_CAST)) continue; } else { if (f&F_SHADOWONLY) continue; int want=f&F_NODEPTH?3:f&F_ALPHA?2:1; if (want!=pass) continue; } if (pass==3&&(f&F_ALPHA)!=lb) { lb=f&F_ALPHA; blend(lb?1:0); }
		if (d->tex!=lt&&(pass||f&F_CUT)) { lt=d->tex; GX2SetPixelTexture(&texs[lt],pass?um.tx:us.tx); } int ff=f&0x3ff; if (ff!=lf) { lf=ff; float v[4]={ff,0,0,0}; pset(pass?um.fl:us.fl,4,v); if (pass) vset(um.vf,4,v); cull(!(f&F_CUT),pass==0); } uint32_t c; memcpy(&c,d->tint,4); if (pass&&(first||c!=lc)) { lc=c; first=0; float t[4]={d->tint[0]/255.f,d->tint[1]/255.f,d->tint[2]/255.f,d->tint[3]/255.f}; pset(um.tint,4,t); }
		vset(pass?um.bn:us.bn,d->n*12,mtx[d->first].m[0]); GX2SetAttribBuffer(0,mesh[d->mesh].nv*sizeof(BVtx),sizeof(BVtx),mesh[d->mesh].v); GX2DrawIndexedEx(GX2_PRIMITIVE_MODE_TRIANGLES,mesh[d->mesh].ni,GX2_INDEX_TYPE_U16,mesh[d->mesh].i,0,1); } }
static void v3(int o,const float* p) { float v[4]={p[0],p[1],p[2],0}; pset(o,4,v); }
static void full(GX2ColorBuffer* c,int w,int h) { GX2SetColorBuffer(c,GX2_RENDER_TARGET_0); area(w,h); GX2DrawEx(GX2_PRIMITIVE_MODE_TRIANGLES,3,0,1); GX2Invalidate(GX2_INVALIDATE_MODE_COLOR_BUFFER|GX2_INVALIDATE_MODE_TEXTURE,c->surface.image,c->surface.imageSize); }
static void quit(void);
void r_picture(void) { setup(); if (!WHBProcIsRunning()) quit(); if (lost) targets();
 WHBGfxBeginRender(); /* waits until the last picture is on the screen */
 GX2ColorBuffer* tv=WHBGfxGetTVColourBuffer(); int tw=tv->surface.width,th=tv->surface.height;
 static const uint8_t uv[4][2]={{0,0},{0,1},{1,1},{1,0}}; svn=(svn+1)%3; SV* sv=svs[svn]; SV* qv=qvs[svn]; SV* s=sv;
	for (int i=0;i<nsprs;i++) { const Spr* p=&sprs[i]; for (int k=0;k<4;k++,s++) { float a=(uv[k][0]*2-1)*p->size,b=(1-uv[k][1]*2)*p->size; s->x=p->x+env.right[0]*a+env.up[0]*b; s->y=p->y+env.right[1]*a+env.up[1]*b; s->z=p->z+env.right[2]*a+env.up[2]*b; s->u=uv[k][0]; s->v=uv[k][1]; memcpy(s->c,p->c,4); } }
	if (s>sv) GX2Invalidate(GX2_INVALIDATE_MODE_CPU_ATTRIBUTE_BUFFER,sv,(char*)s-(char*)sv); s=qv;
	float sx=2*.75f/640; for (int i=0;i<nquads;i++) { const Quad* q=&quads[i]; float ax=(q->x-320); int full_=q->w>=640; for (int k=0;k<4;k++,s++) { s->x=full_?uv[k][0]*2.f-1:(ax+uv[k][0]*q->w)*sx; s->y=1-(q->y+uv[k][1]*q->h)/240; s->z=0; s->u=q->u0+(q->u1-q->u0)*uv[k][0]; s->v=q->v0+(q->v1-q->v0)*uv[k][1]; memcpy(s->c,q->c,4); } }
	if (s>qv) GX2Invalidate(GX2_INVALIDATE_MODE_CPU_ATTRIBUTE_BUFFER,qv,(char*)s-(char*)qv);
	if (show3d) { GX2ClearDepthStencilEx(&sdep,1,0,GX2_CLEAR_FLAGS_DEPTH); GX2ClearColor(&hdr,env.fog[0],env.fog[1],env.fog[2],1); GX2ClearDepthStencilEx(&dep,1,0,GX2_CLEAR_FLAGS_DEPTH); } else GX2ClearColor(tv,.063f,.094f,.157f,1);
	GX2SetContextState(WHBGfxGetTVContextState()); GX2SetShaderMode(GX2_SHADER_MODE_UNIFORM_REGISTER); GX2SetTargetChannelMasks(GX2_CHANNEL_MASK_RGBA,0,0,0,0,0,0,0);
	if (show3d) { float f=1/tanf(env.fov_y*.5f),n=env.near_,r=env.far_; float P[16]={f*H/W,0,0,0, 0,f,0,0, 0,0,-(r+n)/(r-n),-1, 0,0,-2*r*n/(r-n),0},V[16],VP[16]; for (int i=0;i<4;i++) for (int j=0;j<4;j++) V[i*4+j]=j<3?env.view.m[j][i]:i==3; mul44(VP,P,V);
		/* the sun's view */ float* L=env.sun; float rx[3]={L[2],0,-L[0]}; float q=1/sqrtf(rx[0]*rx[0]+rx[2]*rx[2]); rx[0]*=q; rx[2]*=q; float u[3]={L[1]*rx[2]-L[2]*rx[1],L[2]*rx[0]-L[0]*rx[2],L[0]*rx[1]-L[1]*rx[0]}; float hs=env.shsize,step=2*hs/SH; float c[3]={env.shx,env.shy,env.shz}; float cx=rx[0]*c[0]+rx[1]*c[1]+rx[2]*c[2],cy=u[0]*c[0]+u[1]*c[1]+u[2]*c[2],cz=L[0]*c[0]+L[1]*c[1]+L[2]*c[2]; cx=floorf(cx/step)*step; cy=floorf(cy/step)*step; float zr=160; float S[16]={rx[0]/hs,u[0]/hs,-L[0]/zr,0, rx[1]/hs,u[1]/hs,-L[1]/zr,0, rx[2]/hs,u[2]/hs,-L[2]/zr,0, -cx/hs,-cy/hs,cz/zr,1};
		GX2SetDepthBuffer(&sdep); GX2SetColorControl(GX2_LOGIC_OP_COPY,0,FALSE,FALSE); area(SH,SH); zset(1,1); GX2SetPolygonOffset(4,2.2f,4,2.2f,0); use(&gs); vset(us.sm,16,S); GX2SetPixelSampler(&s_rep,us.tx); list(0); GX2Invalidate(GX2_INVALIDATE_MODE_DEPTH_BUFFER|GX2_INVALIDATE_MODE_TEXTURE,sdep.surface.image,sdep.surface.imageSize);
		GX2SetColorBuffer(&hdr,GX2_RENDER_TARGET_0); GX2SetDepthBuffer(&dep); area(W,H); use(&gm); float bias[16]={.5f,0,0,0,0,-.5f,0,0,0,0,.5f,0,.5f,.5f,.5f,1},SB[16]; mul44(SB,bias,S); vset(um.vp,16,VP); vset(um.sm,16,SB); float t4[4]={env.time,0,0,0}; vset(um.vt,4,t4); v3(um.eye,env.eye); v3(um.sun,env.sun); v3(um.sunc,env.suncol); v3(um.skyc,env.sky); v3(um.grdc,env.ground); v3(um.fogc,env.fog); float g4[4]={env.fogdens,0,0,0}; pset(um.fogd,4,g4);
		GX2SetPixelTexture(&tsh,um.sh); GX2SetPixelSampler(&s_shadow,um.sh); GX2SetPixelSampler(&s_rep,um.tx); zset(0,0); blend(0); list(3); zset(1,1); blend(0); list(1); zset(1,0); blend(1); list(2);
		use(&gp); vset(up.vp,16,VP); GX2SetPixelTexture(&texs[tex_glow],up.tx); GX2SetPixelSampler(&s_rep,up.tx); blend(2); cull(0,0); GX2SetAttribBuffer(0,MAXSPR*4*sizeof(SV),sizeof(SV),sv); if (nsprs) GX2DrawIndexedEx(GX2_PRIMITIVE_MODE_TRIANGLES,nsprs*6,GX2_INDEX_TYPE_U32,svix,0,1); blend(0); zset(0,0); GX2Invalidate(GX2_INVALIDATE_MODE_COLOR_BUFFER|GX2_INVALIDATE_MODE_TEXTURE,hdr.surface.image,hdr.surface.imageSize);
		use(&gb); GX2SetPixelSampler(&s_clamp,ub.tx); const GX2Texture* src=&thdr; int w=W,h=H; for (int i=0;i<NB;i++) { int w2=w/2,h2=h/2; float a[4]={1.f/w*2,1.f/h*2,i?1:2,0},b[4]={1.f/w2,0,0,0},d[4]={0,1.f/h2,0,0}; GX2SetPixelTexture(src,ub.tx); pset(ub.dr,4,a); full(&bl[i*2],w2,h2); GX2SetPixelTexture(&tbl[i*2],ub.tx); pset(ub.dr,4,b); full(&bl[i*2+1],w2,h2); GX2SetPixelTexture(&tbl[i*2+1],ub.tx); pset(ub.dr,4,d); full(&bl[i*2],w2,h2); src=&tbl[i*2]; w=w2; h=h2; }
		use(&gf); float l4[4]={env.glow,0,0,0}; pset(uf.glow,4,l4); GX2SetPixelTexture(&thdr,uf.tx); GX2SetPixelSampler(&s_clamp,uf.tx); for (int i=0;i<NB;i++) { GX2SetPixelTexture(&tbl[i*2],uf.b[i]); GX2SetPixelSampler(&s_clamp,uf.b[i]); } full(tv,tw,th); }
	GX2SetColorBuffer(tv,GX2_RENDER_TARGET_0); GX2SetDepthBuffer(WHBGfxGetTVDepthBuffer()); area(tw,th); zset(0,0); cull(0,0);
	static const float I[16]={1,0,0,0,0,1,0,0,0,0,1,0,0,0,0,1}; if (nquads) { use(&gp); vset(up.vp,16,I); GX2SetPixelTexture(&texs[tex_font],up.tx); GX2SetPixelSampler(&s_clamp,up.tx); blend(1); GX2SetAttribBuffer(0,MAXQUAD*4*sizeof(SV),sizeof(SV),qv); GX2DrawIndexedEx(GX2_PRIMITIVE_MODE_TRIANGLES,nquads*6,GX2_INDEX_TYPE_U32,svix,0,1); }
	GX2Invalidate(GX2_INVALIDATE_MODE_COLOR_BUFFER,tv->surface.image,tv->surface.imageSize); GX2CopyColorBufferToScanBuffer(tv,GX2_SCAN_TARGET_TV); GX2CopyColorBufferToScanBuffer(tv,GX2_SCAN_TARGET_DRC); GX2SwapScanBuffers(); GX2Flush(); static int on; if (!on) { on=1; GX2DrawDone(); GX2SetTVEnable(TRUE); GX2SetDRCEnable(TRUE); } }

/* ---- sound: two endless voices, filled 144 values (3 thousandths of a second) at a time ---- */
#define BL 144
#define BN 32
static int16_t* ring[2]; static AXVoice* vo_[2]; static OSSemaphore sem; static OSThread th; static uint8_t stack[0x8000] __attribute__((aligned(16))); static volatile int run=1;
static void tick(void) { OSSignalSemaphore(&sem); }
static int feed(int c,void* v) { (void)c; (void)v; int w=BN/2; int16_t b[BL*2]; while (run) { OSWaitSemaphore(&sem); snd_fill(b,BL); for (int k=0;k<2;k++) { int16_t* d=ring[k]+w*BL; for (int i=0;i<BL;i++) d[i]=b[i*2+k]; DCStoreRange(d,BL*2); } w=(w+1)%BN; } return 0; }
static void sound(void) { AXInitParams ip; memset(&ip,0,sizeof ip); ip.renderer=AX_INIT_RENDERER_48KHZ; ip.pipeline=AX_INIT_PIPELINE_SINGLE; AXInitWithParams(&ip); OSInitSemaphore(&sem,0); for (int k=0;k<2;k++) { ring[k]=mem2(BL*BN*2,64); memset(ring[k],0,BL*BN*2); DCStoreRange(ring[k],BL*BN*2); AXVoice* v=vo_[k]=AXAcquireVoice(31,0,0); if (!v) { p_text("no voice"); return; } AXVoiceBegin(v); AXSetVoiceType(v,AX_VOICE_TYPE_UNKNOWN); AXVoiceVeData ve={0x6000,0}; AXSetVoiceVe(v,&ve); AXVoiceDeviceMixData m[6]; for (int dv=0;dv<2;dv++) { memset(m,0,sizeof m); m[k].bus[0].volume=0x8000; AXSetVoiceDeviceMix(v,dv?AX_DEVICE_TYPE_DRC:AX_DEVICE_TYPE_TV,0,m); } AXSetVoiceSrcType(v,AX_VOICE_SRC_TYPE_NONE); AXSetVoiceSrcRatio(v,1.f); AXVoiceOffsets o; memset(&o,0,sizeof o); o.dataType=AX_VOICE_FORMAT_LPCM16; o.loopingEnabled=AX_VOICE_LOOP_ENABLED; o.loopOffset=0; o.endOffset=BL*BN-1; o.currentOffset=0; o.data=ring[k]; AXSetVoiceOffsets(v,&o); AXSetVoiceState(v,AX_VOICE_STATE_PLAYING); AXVoiceEnd(v); }
	OSCreateThread(&th,feed,0,0,stack+sizeof stack,sizeof stack,8,OS_THREAD_ATTRIB_AFFINITY_CPU2); OSResumeThread(&th); AXRegisterAppFrameCallback(tick); }
static void quit(void) { if (vo_[0]) { AXDeregisterAppFrameCallback(tick); run=0; OSSignalSemaphore(&sem); OSJoinThread(&th,0); AXQuit(); } GX2DrawDone(); WHBGfxShutdown(); WHBProcShutdown(); exit(0); }
int main(void) { t0=OSGetSystemTime(); WHBProcInit(); if (!WHBGfxInit()) p_text("no picture"); ProcUIRegisterCallback(PROCUI_CALLBACK_RELEASE,released,0,200); sound(); bench(); }
