/* main.c : "3DS Benchmark" and "New 3DS Benchmark": brings the scenes of ../common to both screens. Upper screen: the view of the game.
   Lower screen: the same world once more, seen from above. */
#include <3ds.h>
#include <citro3d.h>
#include <string.h>
#include <stdlib.h>
#include "v_shbin.h"
#define T_TYPES
#define VERSION "VERSION 1"
#ifdef NEW3DS
#define NAME "NEW 3DS BENCHMARK"
#define N_SHIP 110
#define N_CAR 72
#define N_MAN 40
#define N_BALL 260
#define N_SPARK 1500
#define N_FIRE 24
#define N_BEAM 12
#define N_BURN 4
#else
#define NAME "3DS BENCHMARK"
#define N_SHIP 56
#define N_CAR 48
#define N_MAN 27
#define N_BALL 110
#define N_SPARK 700
#define N_FIRE 16
#define N_BEAM 8
#define N_BURN 2
#endif
#define FAR0 (36*ONE)
#define FAR1 (36*ONE)
#define FAR2 (28*ONE)
#define HOUSESTEP 1
#define TREES 2000
#define TREEMAX 2200
#define BAKED
#define TREEQ 4
#define BALLN 10
#define SEEW F(.92)
#define SEEH F(.62)
#include "../common/sim.h"
#include "../common/draw.h"
#include "../common/music.h"
#include "../common/font.h"

/* ---- pictures ---- */
#define T_SKY T_COUNT
#define T_FONT (T_COUNT+1)
#define T_WHITE (T_COUNT+2)
static C3D_Tex tex[T_COUNT+3]; static u32* pix;
static u32 swiz(u32 x,u32 y,u32 w) { u32 m=0; for (int i=0;i<3;i++) m|=((x>>i&1)<<(2*i))|((y>>i&1)<<(2*i+1)); return ((y>>3)*(w>>3)+(x>>3))*64+m; }
static u32 turned(u32 c) { return c<<24|(c&0xff00)<<8|(c>>8&0xff00)|c>>24; }
static void picture(int t,int w,int h) { for (int y=0;y<h;y++) for (int x=0;x<w;x++) { u32 c; if (t==T_SKY) c=skycolour(x*4096/w,y*4096/h); else if (t==T_FONT) { int g=(y/12)*16+x/8; c=y<48&&(font[g][y%12]>>(x&7)&1)?0xffffffffu:0x00ffffffu; } else if (t==T_WHITE) c=0xffffffffu; else c=texel(t,x*4096/w,y*4096/h); pix[swiz((u32)x,(u32)y,(u32)w)]=turned(c); }
	int mip=t<T_GLOW&&t!=T_LEAF; if (mip) C3D_TexInitMipmap(&tex[t],(u16)w,(u16)h,GPU_RGBA8); else C3D_TexInit(&tex[t],(u16)w,(u16)h,GPU_RGBA8); C3D_TexUpload(&tex[t],pix); if (mip) { C3D_TexGenerateMipmap(&tex[t],GPU_TEXFACE_2D); C3D_TexSetFilterMipmap(&tex[t],GPU_LINEAR); } C3D_TexSetFilter(&tex[t],t==T_FONT?GPU_NEAREST:GPU_LINEAR,t==T_FONT?GPU_NEAREST:GPU_LINEAR); C3D_TexSetWrap(&tex[t],t==T_LEAF||t>=T_GLOW?GPU_CLAMP_TO_EDGE:GPU_REPEAT,t==T_LEAF||t>=T_GLOW?GPU_CLAMP_TO_EDGE:GPU_REPEAT); if (t==T_SKY) C3D_TexSetWrap(&tex[t],GPU_REPEAT,GPU_CLAMP_TO_EDGE); C3D_TexFlush(&tex[t]); }
static u32 flames[256]; static u16 fireat[64*64];
static void pictures(void) { for (int t=0;t<T_FIRE;t++) if (t!=T_CLOTH) picture(t,t==T_GLOW?64:256,t==T_GLOW?64:256); picture(T_SKY,256,128); picture(T_WHITE,8,8); C3D_TexInit(&tex[T_FIRE],64,64,GPU_RGBA8); C3D_TexSetFilter(&tex[T_FIRE],GPU_LINEAR,GPU_LINEAR); C3D_TexSetWrap(&tex[T_FIRE],GPU_CLAMP_TO_EDGE,GPU_CLAMP_TO_EDGE); for (int i=0;i<256;i++) flames[i]=turned(flame(i)); for (int i=0;i<4096;i++) fireat[i]=(u16)swiz((u32)i&63,(u32)(i>>6),64); }
static void newfire(void) { u32* d=(u32*)tex[T_FIRE].data; for (int i=0;i<4096;i++) d[fireat[i]]=flames[fire[i]]; C3D_TexFlush(&tex[T_FIRE]); }

/* ---- points: one large store for all models and the land, one for each picture's own ---- */
typedef struct { float x,y,z,u,v; s8 n[4]; u8 c[4]; } P; static P* store; static int stored;
#define OWN 30000
static P* own[2]; static P* o; static int on,frame; static int mfirst[M_COUNT],mcount[M_COUNT],lfirst[64][2],lcount[2],rfirst[ROADS];
static void add(float x,float y,float z,float u,float v,int nx,int ny,int nz,u32 c) { P* p=&store[stored++]; p->x=x; p->y=y; p->z=z; p->u=u; p->v=1-v; p->n[0]=(s8)nx; p->n[1]=(s8)ny; p->n[2]=(s8)nz; p->n[3]=0; memcpy(p->c,&c,4); }
#define G(v) ((float)(v)*(1/4096.f))
static void fromvert(const Vert* v) { add(G(v->x),G(v->y),G(v->z),v->u*(1/255.f),v->v*(1/255.f),v->nx,v->ny,v->nz,0xffffffffu); }
static void ground(int cx,int cz,s32 i,s32 j) { s32 x=cx*8*ONE+i,z=cz*8*ONE+j,h=height(x,z)+(i%ONE||j%ONE?noise(x*4,z*4,256)/24-85:0),d=ONE/2; s32 dx=height(x-d,z)-height(x+d,z),dz=height(x,z-d)-height(x,z+d); float a=G(dx),b=G(dz),l=120/sqrtf(a*a+b*b+1); int k=190+(int)(hash((u32)(x>>11),(u32)(z>>11))>>6); if (h<WATER) k=k*2/3; add(G(i)-4,G(h),G(j)-4,G(i)*.25f,G(j)*.25f,(int)(a*l),(int)l,(int)(b*l),rgba(k,h>6000?k:k-10,k-30,255)); }
static void models_ready(void) { store=linearAlloc(sizeof(P)*230000); for (int k=0;k<M_COUNT;k++) { const Vert* v=vert+mesh[k].first; mfirst[k]=stored; for (int q=0;q<mesh[k].quads;q++,v+=4) { static const u8 t[6]={0,1,2,0,2,3}; for (int i=0;i<6;i++) fromvert(v+t[i]); } for (int q=0;q<mesh[k].tris*3;q++) fromvert(v++); mcount[k]=stored-mfirst[k]; }
	for (int f=0;f<2;f++) for (int c=0;c<64;c++) { s32 s=f?ONE:ONE/2; int n=(int)(8*ONE/s); lfirst[c][f]=stored; for (int j=0;j<n;j++) for (int i=0;i<=n;i++) { if (i==0) ground(c&7,c>>3,0,(j+1)*s); ground(c&7,c>>3,i*s,(j+1)*s); ground(c&7,c>>3,i*s,j*s); if (i==n) ground(c&7,c>>3,i*s,j*s); } lcount[f]=stored-lfirst[c][f]; }
	for (int i=0;i<ROADS;i++) { rfirst[i]=stored; for (int k=0;k<=4;k++) for (int e=0;e<2;e++) { int q=(i+e)&(ROADS-1); s32 w=(k-2)*ONE*9/10; add(G(wrap(road[q].x-road[i].x)+fmul(fcos(road[q].a),w)),G(road[q].y-road[i].y),G(wrap(road[q].z-road[i].z)-fmul(fsin(road[q].a),w)),k*.25f,(float)((i&1)+e)*.5f,0,120,0,0xffffffffu); } }
	GSPGPU_FlushDataCache(store,(u32)stored*sizeof(P)); for (int i=0;i<2;i++) own[i]=linearAlloc(sizeof(P)*OWN); }

/* ---- drawing ---- */
static DVLB_s* dvlb; static shaderProgram_s prog; static int uproj,umv,ul1,ul2,utint,uamb,uhaze; static C3D_RenderTarget *top,*low,*back; static C3D_Tex backtex; static C3D_Mtx pt,pb,flat,flatb;
static int nowtex=-1,detail=-1; static u32 calls,points;
static void setbuf(const P* p) { C3D_BufInfo* b=C3D_GetBufInfo(); BufInfo_Init(b); BufInfo_Add(b,p,sizeof(P),4,0x3210); }
static int batch=-1,batchfrom,batchglow;
static void usetex(int t,int det) { if (t!=nowtex) { C3D_TexBind(0,&tex[t]); nowtex=t; } if (det!=detail) { detail=det; C3D_TexBind(1,&tex[T_CLOTH]); C3D_TexEnv* e=C3D_GetTexEnv(1); C3D_TexEnvInit(e); if (det) { C3D_TexEnvSrc(e,C3D_RGB,GPU_PREVIOUS,GPU_TEXTURE1,0); C3D_TexEnvFunc(e,C3D_RGB,GPU_MODULATE); C3D_TexEnvScale(e,C3D_RGB,GPU_TEVSCALE_2); } } }
static void solid(int cut,int cull) { C3D_AlphaTest(cut,GPU_GREATER,120); C3D_AlphaBlend(GPU_BLEND_ADD,GPU_BLEND_ADD,GPU_ONE,GPU_ZERO,GPU_ONE,GPU_ZERO); C3D_DepthTest(true,GPU_GREATER,GPU_WRITE_ALL); C3D_CullFace(cull?GPU_CULL_BACK_CCW:GPU_CULL_NONE); }
static void unitmv(const C3D_Mtx* m) { C3D_FVUnifMtx3x4(GPU_VERTEX_SHADER,umv,m); }
static C3D_Mtx vm; static float l1[3],l2[3];
static void lights(float a,float d1,float d2) { C3D_FVUnifSet(GPU_VERTEX_SHADER,uamb,a,a,a,1); C3D_FVUnifSet(GPU_VERTEX_SHADER,ul1,l1[0],l1[1],l1[2],d1); C3D_FVUnifSet(GPU_VERTEX_SHADER,ul2,l2[0],l2[1],l2[2],d2); }
static void colour(u32 c) { C3D_FVUnifSet(GPU_VERTEX_SHADER,utint,(c&255)/255.f,(c>>8&255)/255.f,(c>>16&255)/255.f,(c>>24)/255.f); }
static void haze(float s) { C3D_FVUnifSet(GPU_VERTEX_SHADER,uhaze,0,0,s,0); }
static void emit(int first,int n,int prim) { C3D_DrawArrays(prim,first,n); calls++; points+=(u32)n; }
static void ownflush(void) { if (batch<0) return; int n=on-batchfrom; if (n) { setbuf(own[frame]); usetex(batch,0); C3D_AlphaTest(false,GPU_ALWAYS,0); C3D_DepthTest(true,GPU_GREATER,GPU_WRITE_COLOR); C3D_CullFace(GPU_CULL_NONE); C3D_AlphaBlend(GPU_BLEND_ADD,GPU_BLEND_ADD,GPU_SRC_ALPHA,batchglow?GPU_ONE:GPU_ONE_MINUS_SRC_ALPHA,GPU_ONE,GPU_ZERO); unitmv(&vm); lights(1,0,0); colour(0xffffffffu); emit(batchfrom,n,GPU_TRIANGLES); setbuf(store); } batch=-1; }
static void r_view(const Mat* v) { for (int r=0;r<3;r++) { vm.r[r].x=G(v->m[r]); vm.r[r].y=G(v->m[3+r]); vm.r[r].z=G(v->m[6+r]); vm.r[r].w=0; } vm.r[3].x=vm.r[3].y=vm.r[3].z=0; vm.r[3].w=1; static const float a[3]={.44f,.75f,.49f},b[3]={-.6f,.2f,-.77f}; for (int r=0;r<3;r++) { l1[r]=vm.r[r].x*a[0]+vm.r[r].y*a[1]+vm.r[r].z*a[2]; l2[r]=vm.r[r].x*b[0]+vm.r[r].y*b[1]+vm.r[r].z*b[2]; } }
static void place(const s32* m) { C3D_FVec* u=C3D_FVUnifWritePtr(GPU_VERTEX_SHADER,umv,3); for (int r=0;r<3;r++) { float a=vm.r[r].x,b=vm.r[r].y,c=vm.r[r].z; u[r].x=G(m[0])*a+G(m[1])*b+G(m[2])*c; u[r].y=G(m[3])*a+G(m[4])*b+G(m[5])*c; u[r].z=G(m[6])*a+G(m[7])*b+G(m[8])*c; u[r].w=G(m[9])*a+G(m[10])*b+G(m[11])*c; } }
static void moved(s32 x,s32 y,s32 z) { s32 m[12]={ONE,0,0,0,ONE,0,0,0,ONE,x,y,z}; place(m); }
static int state=-1; static void mode(int m) { if (state==m) return; state=m; solid(m==2,m!=2); if (m==0) lights(.42f,.75f,.2f); else lights(.45f,.7f,.3f); }
static int baking; static void bakemesh(int k,const s32* m,u32 c) { for (int i=0;i<mcount[k];i++) { P p=store[mfirst[k]+i]; float n[3],v[3],l=0; for (int j=0;j<3;j++) { v[j]=G(m[j])*p.x+G(m[3+j])*p.y+G(m[6+j])*p.z+G(m[9+j]); n[j]=G(m[j])*p.n[0]+G(m[3+j])*p.n[1]+G(m[6+j])*p.n[2]; l+=n[j]*n[j]; } l=120/sqrtf(l+1); add(v[0],v[1],v[2],p.u,1-p.v,(int)(n[0]*l),(int)(n[1]*l),(int)(n[2]*l),c|0xff000000u); } }
static void r_mesh(int k,const Mat* a,u32 c) { if (baking) { bakemesh(k,a->m,c); return; } ownflush(); mode(mesh[k].cut?2:1); usetex(mesh[k].tex,0); colour(c|0xff000000u); place(a->m); emit(mfirst[k],mcount[k],GPU_TRIANGLES); }
static int tfirst[64],hfirst[ROADS+1];
static void bake(void) { baking=1; Mat m; for (int c=0;c<64;c++) { tfirst[c]=stored; for (int i=treeat[c];i<treeat[c+1];i++) { Tree* t=&tree[i]; stand(&m,t->x,t->y,t->z,t->a,0,t->s,t->s,t->s); r_mesh(M_TREE,&m,0xffffffffu); } } for (int i=0;i<ROADS;i++) { hfirst[i]=stored; if (i%HOUSESTEP==0) for (int k=0;k<2;k++) house(i,k,0,0,0); } hfirst[ROADS]=stored; baking=0; GSPGPU_FlushDataCache(store,(u32)stored*sizeof(P)); }
static void r_trees(int c,s32 x,s32 y,s32 z,int trees) { int n=0; for (int i=treeat[c];i<treeat[c+1]&&tree[i].rare<trees;i++) n++; if (!n) return; ownflush(); mode(2); usetex(T_LEAF,0); colour(0xffffffffu); moved(x,y,z); emit(tfirst[c],n*mcount[M_TREE],GPU_TRIANGLES); }
static void r_houses(int i,s32 x,s32 y,s32 z) { ownflush(); mode(1); usetex((i/HOUSESTEP)&1?T_CLOTH:T_HOUSE,0); colour(0xffffffffu); moved(x,y,z); emit(hfirst[i],hfirst[i+1]-hfirst[i],GPU_TRIANGLES); }
static int wetn; static struct { s32 x,z; } wet[80];
static void r_chunk(int cx,int cz,s32 x,s32 y,s32 z,s32 dist) { ownflush(); mode(0); usetex(T_GRASS,1); haze(1.3f); colour(0xffb8b8b8u); moved(x,y,z); int f=dist>20*ONE; emit(lfirst[cz*8+cx][f],lcount[f],GPU_TRIANGLE_STRIP); if (wetn<80) { int w=0; for (int j=0;j<=8;j+=2) for (int i=0;i<=8;i+=2) w|=hmap[(cz*8+j)&63][(cx*8+i)&63]<WATER; if (w) { wet[wetn].x=x; wet[wetn++].z=z; } } }
static void r_road(int i,s32 x,s32 y,s32 z) { ownflush(); mode(1); C3D_CullFace(GPU_CULL_NONE); state=-1; usetex(T_ROAD,0); colour(0xffffffffu); moved(x,y,z); emit(rfirst[i],10,GPU_TRIANGLE_STRIP); }
static void corner(float x,float y,float z,float u,float v,u32 c) { P* p=&o[on++]; p->x=x; p->y=y; p->z=z; p->u=u; p->v=1-v; *(u32*)p->n=0; *(u32*)p->c=c; }
static void r_quad(int t,const s32 p[4][3],u32 c,int glow) { if (on+6>OWN||!(c>>24)) return; int g=glow&&t==T_GLOW; if (batch!=t||batchglow!=g) { ownflush(); batch=t; batchglow=g; batchfrom=on; state=-1; } static const u8 q[6]={0,1,2,0,2,3}; for (int i=0;i<6;i++) { int k=q[i]; corner(G(p[k][0]),G(p[k][1]),G(p[k][2]),k==1||k==2,k>1,c); } }
static void water(void) { ownflush(); batch=T_WATER; batchglow=0; batchfrom=on; state=-1; float t=step*.004f; for (int i=0;i<wetn&&on+96<OWN;i++) for (int k=0;k<16;k++) { static const u8 q[6]={0,1,2,0,2,3}; float x=G(wet[i].x)-4+(k&3)*2,z=G(wet[i].z)-4+(k>>2)*2; for (int j=0;j<6;j++) { int a=q[j]; float X=x+(a==1||a==2)*2,Z=z+(a>1)*2; s32 wx=(s32)(X*4096)+cam.x,wz=(s32)(Z*4096)+cam.z; corner(X,G(WATER-cam.y+(fsin(wx*5+step*300)+fsin(wz*7+step*220))/28),Z,G(wx&0x7fff)*.25f+t,G(wz&0x7fff)*.25f+t,0xb0ffffffu); } } wetn=0; ownflush(); }
static void sky(void) { usetex(T_SKY,0); solid(0,0); C3D_DepthTest(false,GPU_ALWAYS,GPU_WRITE_COLOR); C3D_FogGasMode(GPU_NO_FOG,GPU_PLAIN_DENSITY,false); state=-1; batch=T_SKY; batchfrom=on; for (int i=0;i<24;i++) for (int k=0;k<6;k++) { static const u8 q[6]={0,1,2,0,2,3}; int c=q[k],r=c==1||c==2,d=c>1; s32 a=(i+r)*65536/24; corner(G(fsin(a))*45,d?-7:26,G(fcos(a))*45,(i+r)*(1/6.f),d,0xffffffffu); }
	setbuf(own[frame]); C3D_AlphaBlend(GPU_BLEND_ADD,GPU_BLEND_ADD,GPU_ONE,GPU_ZERO,GPU_ONE,GPU_ZERO); unitmv(&vm); lights(1,0,0); colour(0xffffffffu); emit(batchfrom,on-batchfrom,GPU_TRIANGLES); batch=-1; setbuf(store); C3D_FogGasMode(GPU_FOG,GPU_PLAIN_DENSITY,false); }
static C3D_FogLut fog;
static void projection(const C3D_Mtx* m) { C3D_FVUnifMtx4x4(GPU_VERTEX_SHADER,uproj,m); }
static void draw3d(void) { looking(); r_view(&view); state=-1; wetn=0; sky(); scenery(); water(); ownflush(); }

/* ---- letters ---- */
#define LW 8
#define LH 12
#define SW 400
#define SH 240
#define BIG 2
#define LINE 16
#define RATE 5983
#define FULL "60.0 60.0 60.0 60.0"
static void flatmode(const C3D_Mtx* m) { ownflush(); state=-1; C3D_FogGasMode(GPU_NO_FOG,GPU_PLAIN_DENSITY,false); projection(m); static C3D_Mtx id; Mtx_Identity(&id); vm=id; }
static void rect(int t,float x,float y,float w,float h,float u0,float v0,float u1,float v1,u32 c) { if (batch!=t||batchglow) { ownflush(); batch=t; batchglow=0; batchfrom=on; } static const u8 q[6]={0,1,2,0,2,3}; for (int i=0;i<6;i++) { int k=q[i],r=k==1||k==2,d=k>1; corner(x+(r?w:0),y+(d?h:0),.5f,r?u1:u0,d?v1:v0,c); } }
static void text(int x,int y,int size,const char* s,u32 c) { for (;*s;s++,x+=LW*size) { int g=*s-32; if (g>0) rect(T_FONT,(float)x,(float)y,(float)(LW*size),(float)(LH*size),(g&15)/16.f,(g>>4)*12/64.f,((g&15)+1)/16.f,((g>>4)+1)*12/64.f,c); } }
static void startframe(void) { C3D_FrameBegin(C3D_FRAME_SYNCDRAW); frame^=1; o=own[frame]; on=0; nowtex=detail=-1; state=-1; batch=-1; calls=points=0; setbuf(store); }
static void endframe(void) { ownflush(); GSPGPU_FlushDataCache(own[frame],(u32)on*sizeof(P)); C3D_FrameEnd(0); }
static u32 ticks(void) { return C3D_FrameCounter(0); }
static void rest(u32 t) { while (ticks()<t) { aptMainLoop(); gspWaitForVBlank(); } }
static u32 paperc(void) { return turned(0xff241812u); }
static void pagebegin(void) { startframe(); C3D_RenderTargetClear(low,C3D_CLEAR_ALL,paperc(),0); C3D_FrameDrawOn(low); C3D_RenderTargetClear(top,C3D_CLEAR_ALL,paperc(),0); C3D_FrameDrawOn(top); flatmode(&flat); C3D_DepthTest(false,GPU_ALWAYS,GPU_WRITE_COLOR); }
static void pageend(void) { endframe(); }
static float load[4],loadg[4]; static u32 mostcalls[4],mostpoints[4];
static void hook_scene(int sc) { (void)sc; }

/* ---- sound ---- */
static ndspWaveBuf wb[VOICES]; static s8* wmem[W_COUNT]; static int snd; static float half[193]; static u8 dummy[0x300]; static int vw[VOICES];
static float tonef(int t) { int o_=0; while (t<0) { t+=192; o_--; } while (t>=192) { t-=192; o_++; } float f=440*half[t]; while (o_<0) { f*=.5f; o_++; } while (o_>0) { f*=2; o_--; } return f; }
static void s_play(int v,int w,int tone,int loud,int side) { if (!snd) return; if (!loud) { ndspChnWaveBufClear(v); vw[v]=-1; return; } float mix[12]={0}; mix[0]=loud*(1/127.f)*(127-side)*(1/125.f); mix[1]=loud*(1/127.f)*side*(1/125.f); ndspChnSetMix(v,mix); ndspChnSetRate(v,w<3?tonef(tone)*LOOPLEN:16384*tonef(tone)/440); if (w<3&&vw[v]==w) return; ndspChnWaveBufClear(v); memset(&wb[v],0,sizeof wb[v]); wb[v].data_vaddr=wmem[w]; wb[v].nsamples=(u32)(w<3?LOOPLEN*32:wlen[w]); wb[v].looping=w<3; ndspChnWaveBufAdd(v,&wb[v]); vw[v]=w<3?w:-1; }
static void soundready(void) { waves(); half[0]=1; for (int i=1;i<193;i++) half[i]=half[i-1]*1.00361640f; for (int i=0;i<W_COUNT;i++) { int n=i<3?32:1; wmem[i]=linearAlloc((u32)(wlen[i]*n)); for (int k=0;k<n;k++) memcpy(wmem[i]+k*wlen[i],wave[i],(u32)wlen[i]); }
	snd=R_SUCCEEDED(ndspInit()); if (!snd) { /* no copy of the console's own sound program on the card: emulators that imitate the sound chip take any */ ndspUseComponent(dummy,sizeof dummy,0xff,0xff); snd=R_SUCCEEDED(ndspInit()); } if (!snd) return; ndspSetOutputMode(NDSP_OUTPUT_STEREO); ndspSetMasterVol(1); for (int i=0;i<W_COUNT;i++) DSP_FlushDataCache(wmem[i],(u32)(wlen[i]*(i<3?32:1))); for (int i=0;i<VOICES;i++) { ndspChnReset(i); ndspChnSetInterp(i,NDSP_INTERP_LINEAR); ndspChnSetFormat(i,NDSP_FORMAT_MONO_PCM8); vw[i]=-1; } }

static void hook_time(int x,int y);
static void shown(int sc);
#include "../common/run.h"
static void hook_time(int x,int y) { char q[16]; for (int i=0;i<4;i++) { num(q,(int)load[i],4); text(x+i*72,y,1,q,YELLOW); num(q,(int)loadg[i],4); text(x+i*72+36,y,1,q,GREEN); num(q,(int)mostcalls[i],5); text(x+i*72,y+12,1,q,YELLOW); num(q,(int)mostpoints[i]/1000,3); text(x+i*72+40,y+12,1,q,GREEN); } }
#ifndef GLOWS
#define GLOWS 6
#endif
/* BATTLE: the finished view is laid over itself several times, larger each time, so that bright things shine */
static void shine(void) { C3D_FrameDrawOn(top); flatmode(&flat); ownflush(); C3D_TexBind(0,&backtex); nowtex=99; C3D_DepthTest(false,GPU_ALWAYS,GPU_WRITE_COLOR); int f0=on; for (int k=0;k<GLOWS;k++) { float g=k*5.f; u32 c=k?0x12ffffffu:0xffffffffu; static const u8 q[6]={0,1,2,0,2,3}; for (int i=0;i<6;i++) { int j=q[i],r=j==1||j==2,d=j>1; /* the picture lies on its side in memory, as the display wants it */ corner(r?400+g:-g,d?240+g:-g,.5f,d?0.f:240/256.f,r?1-400/512.f:1.f,c); } }
	setbuf(own[frame]); usetex(99,0); unitmv(&vm); lights(1,0,0); colour(0xffffffffu); C3D_AlphaTest(false,GPU_ALWAYS,0); C3D_CullFace(GPU_CULL_NONE); C3D_AlphaBlend(GPU_BLEND_ADD,GPU_BLEND_ADD,GPU_ONE,GPU_ZERO,GPU_ONE,GPU_ZERO); emit(f0,6,GPU_TRIANGLES); C3D_AlphaBlend(GPU_BLEND_ADD,GPU_BLEND_ADD,GPU_SRC_ALPHA,GPU_ONE,GPU_ONE,GPU_ZERO); emit(f0+6,6*(GLOWS-1),GPU_TRIANGLES); setbuf(store); }
static void shown(int sc) { aptMainLoop(); u64 a=svcGetSystemTick(); startframe(); if (sc==3) newfire(); u32 skyc=0x8fb9eeffu; C3D_RenderTarget* t=sc==3?back:top; C3D_RenderTargetClear(t,C3D_CLEAR_ALL,skyc,0); C3D_FrameDrawOn(t); C3D_FogGasMode(GPU_FOG,GPU_PLAIN_DENSITY,false); C3D_FogColor(0xefc9a7); C3D_FogLutBind(&fog); projection(&pt); draw3d(); if (sc==3) shine();
	flatmode(&flat); C3D_DepthTest(false,GPU_ALWAYS,GPU_WRITE_COLOR); text(12,212,2,names[sc],WHITE); { char q[8]={(char)('1'+sc),' ','O','F',' ','4',0}; text(340,218,1,q,YELLOW); } ownflush();
	/* the lower screen: the same from above */ s32 cx=cam.x,cy=cam.y,cz=cam.z,cp=cam.pitch,cr=cam.roll,cw=cam.yaw; cam.y+=(sc<2?17:12)*ONE; cam.pitch=-13500; cam.roll=0; cam.x-=fsin(cw)*3; cam.z-=fcos(cw)*3; C3D_RenderTargetClear(low,C3D_CLEAR_ALL,skyc,0); C3D_FrameDrawOn(low); nowtex=-1; C3D_FogGasMode(GPU_FOG,GPU_PLAIN_DENSITY,false); projection(&pb); draw3d(); cam.x=cx; cam.y=cy; cam.z=cz; cam.pitch=cp; cam.roll=cr;
	if (calls>mostcalls[sc]) mostcalls[sc]=calls; if (points>mostpoints[sc]) mostpoints[sc]=points; float l=(float)(svcGetSystemTick()-a)*(100/4481000.f);
#ifdef TIME
	{ char q[12]; flatmode(&flatb); C3D_DepthTest(false,GPU_ALWAYS,GPU_WRITE_COLOR); num(q,(int)C3D_GetProcessingTime()*6,5); text(4,4,1,q,YELLOW); num(q,(int)(C3D_GetDrawingTime()*6),5); text(60,4,1,q,YELLOW); num(q,(int)calls,5); text(120,4,1,q,WHITE); num(q,(int)points,6); text(180,4,1,q,WHITE); num(q,(int)on,6); text(240,4,1,q,GREEN); ownflush(); }
#endif
	(void)l; if (C3D_GetProcessingTime()*6>load[sc]&&step>10) load[sc]=C3D_GetProcessingTime()*6; if (C3D_GetDrawingTime()*6>loadg[sc]) loadg[sc]=C3D_GetDrawingTime()*6; endframe(); }
#define XFER (GX_TRANSFER_FLIP_VERT(0)|GX_TRANSFER_OUT_TILED(0)|GX_TRANSFER_RAW_COPY(0)|GX_TRANSFER_IN_FORMAT(GX_TRANSFER_FMT_RGBA8)|GX_TRANSFER_OUT_FORMAT(GX_TRANSFER_FMT_RGB8)|GX_TRANSFER_SCALING(GX_TRANSFER_SCALE_NO))
int main(void) {
	gfxInitDefault();
#ifdef NEW3DS
	osSetSpeedupEnable(true);
#endif
	C3D_Init(0x100000); top=C3D_RenderTargetCreate(240,400,GPU_RB_RGBA8,GPU_RB_DEPTH24_STENCIL8); C3D_RenderTargetSetOutput(top,GFX_TOP,GFX_LEFT,XFER); low=C3D_RenderTargetCreate(240,320,GPU_RB_RGBA8,GPU_RB_DEPTH24_STENCIL8); C3D_RenderTargetSetOutput(low,GFX_BOTTOM,GFX_LEFT,XFER);
	C3D_TexInitVRAM(&backtex,256,512,GPU_RGBA8); C3D_TexSetFilter(&backtex,GPU_LINEAR,GPU_LINEAR); back=C3D_RenderTargetCreateFromTex(&backtex,GPU_TEXFACE_2D,0,GPU_RB_DEPTH24_STENCIL8);
	dvlb=DVLB_ParseFile((u32*)v_shbin,v_shbin_size); shaderProgramInit(&prog); shaderProgramSetVsh(&prog,&dvlb->DVLE[0]); C3D_BindProgram(&prog);
	#define U(n) shaderInstanceGetUniformLocation(prog.vertexShader,n)
	uproj=U("proj"); umv=U("mv"); ul1=U("light1"); ul2=U("light2"); utint=U("tint"); uamb=U("amb"); uhaze=U("haze"); haze(1);
	C3D_AttrInfo* at=C3D_GetAttrInfo(); AttrInfo_Init(at); AttrInfo_AddLoader(at,0,GPU_FLOAT,3); AttrInfo_AddLoader(at,1,GPU_FLOAT,2); AttrInfo_AddLoader(at,2,GPU_BYTE,4); AttrInfo_AddLoader(at,3,GPU_UNSIGNED_BYTE,4);
	C3D_TexEnv* e=C3D_GetTexEnv(0); C3D_TexEnvInit(e); C3D_TexEnvSrc(e,C3D_Both,GPU_TEXTURE0,GPU_PRIMARY_COLOR,0); C3D_TexEnvFunc(e,C3D_Both,GPU_MODULATE);
	Mtx_PerspTilt(&pt,C3D_AngleFromDegrees(56),400/240.f,.3f,70,false); Mtx_PerspTilt(&pb,C3D_AngleFromDegrees(60),320/240.f,.3f,70,false); Mtx_OrthoTilt(&flat,0,400,240,0,0,1,true); Mtx_OrthoTilt(&flatb,0,320,240,0,0,1,true); FogLut_Exp(&fog,.032f,2.2f,.3f,70);
	sines(); models(); world(); forest(); models_ready(); bake(); pix=linearAlloc(256*256*4); picture(T_FONT,128,64); picture(T_CLOTH,256,256); title(); u32 t0=ticks(); pictures(); soundready(); rest(t0+240); whole(); for (;;) { if (!aptMainLoop()) break; gspWaitForVBlank(); } return 0; }
