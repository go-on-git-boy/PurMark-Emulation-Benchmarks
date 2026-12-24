/* main.m : "iPhone Benchmark": brings the scenes of ../common to the screen of an iPhone, iPod touch or iPad with OpenGL ES 1.1.
   Uses nothing but what the system itself offers; the few names needed of it are written down here. */
typedef signed char BOOL; typedef unsigned long NSUInteger; typedef long NSInteger; typedef struct { float x,y; } CGPoint; typedef struct { float width,height; } CGSize; typedef struct { CGPoint origin; CGSize size; } CGRect;
#define nil ((id)0)
#define YES 1
__attribute__((objc_root_class)) @interface NSObject { Class isa; } + (Class)class; + (id)alloc; - (id)init; - (id)retain; - (void)release; - (void)performSelector:(SEL)s withObject:(id)o afterDelay:(double)t; @end
@interface NSAutoreleasePool : NSObject - (void)drain; @end
@interface NSString : NSObject + (id)stringWithUTF8String:(const char*)s; @end
@interface UIScreen : NSObject + (UIScreen*)mainScreen; - (CGRect)bounds; @end
@interface UIApplication : NSObject + (UIApplication*)sharedApplication; - (void)setIdleTimerDisabled:(BOOL)b; - (void)setStatusBarHidden:(BOOL)b; @end
@interface UIView : NSObject - (id)initWithFrame:(CGRect)r; - (void)addSubview:(UIView*)v; - (id)layer; @end
@interface UIWindow : UIView - (void)makeKeyAndVisible; @end
@interface CAEAGLLayer : NSObject - (void)setOpaque:(BOOL)b; @end
@interface EAGLContext : NSObject + (BOOL)setCurrentContext:(EAGLContext*)c; - (id)initWithAPI:(NSUInteger)a; - (BOOL)renderbufferStorage:(NSUInteger)t fromDrawable:(id)d; - (BOOL)presentRenderbuffer:(NSUInteger)t; @end
extern int UIApplicationMain(int,char**,NSString*,NSString*); extern double CFAbsoluteTimeGetCurrent(void); extern int CFRunLoopRunInMode(const void* mode,double sec,unsigned char once); extern const void* const kCFRunLoopDefaultMode; extern int usleep(unsigned);
#include "../common/gles1.h"
#include "../common/al.h"
extern float sinf(float),cosf(float),sqrtf(float),tanf(float);
#define VERSION "VERSION 1"
#define NAME "iPHONE BENCHMARK"
#ifndef N_SHIP
#define N_SHIP 48
#define N_CAR 40
#define N_MAN 27
#define N_BALL 100
#define N_SPARK 700
#define N_FIRE 16
#define N_BEAM 8
#define N_BURN 2
#endif
#define FAR0 (32*ONE)
#define FAR1 (32*ONE)
#define FAR2 (28*ONE)
#define HOUSESTEP 1
#define TREES 1100
#define TREEMAX 1300
#define BAKED
#define BALLN 10
#define SEEW F(.45)
#define SEEH F(.62)
#include "../common/sim.h"
#include "../common/draw.h"
#include "../common/music.h"
#include "../common/font.h"
#define G(v) ((float)(v)*(1/4096.f))

/* ---- pictures, with smaller copies for the distance ---- */
#define T_SKY T_COUNT
#define T_FONT (T_COUNT+1)
#define T_WHITE (T_COUNT+2)
#define T_BACK (T_COUNT+3)
static GLuint tex[T_COUNT+4]; static u32 flames[256],firepic[4096]; static u32 paper[256*256];
static u32 half4(u32 a,u32 b,u32 c,u32 d) { u32 r=0; for (int i=0;i<32;i+=8) r|=(((a>>i&255)+(b>>i&255)+(c>>i&255)+(d>>i&255)+2)>>2)<<i; return r; }
static void kind(int smooth,int many,int wrap_) { int f=smooth?GL_LINEAR:GL_NEAREST; glTexParameteri(GL_TEXTURE_2D,GL_TEXTURE_MIN_FILTER,many?GL_LINEAR_MIPMAP_NEAREST:f); glTexParameteri(GL_TEXTURE_2D,GL_TEXTURE_MAG_FILTER,f); int w=wrap_?GL_REPEAT:GL_CLAMP_TO_EDGE; glTexParameteri(GL_TEXTURE_2D,GL_TEXTURE_WRAP_S,w); glTexParameteri(GL_TEXTURE_2D,GL_TEXTURE_WRAP_T,w); }
static void picture(int t,int w,int h) { u32* a=paper; for (int y=0;y<h;y++) for (int x=0;x<w;x++) { u32 c; if (t==T_SKY) c=skycolour(x*4096/w,y*4096/h); else if (t==T_FONT) { int g=(y/12)*16+x/8; c=y<48&&(font[g][y%12]>>(x&7)&1)?0xffffffffu:0x00ffffffu; } else if (t==T_WHITE) c=0xffffffffu; else c=texel(t,x*4096/w,y*4096/h); a[y*w+x]=c; }
	glGenTextures(1,&tex[t]); glBindTexture(GL_TEXTURE_2D,tex[t]); int many=t<T_GLOW; kind(t!=T_FONT,many,t!=T_GLOW);
	for (int l=0;;l++) { glTexImage2D(GL_TEXTURE_2D,l,GL_RGBA,w,h,0,GL_RGBA,GL_UNSIGNED_BYTE,a); if (!many||w==1) break; for (int y=0;y<h/2;y++) for (int x=0;x<w/2;x++) a[y*(w/2)+x]=half4(a[y*2*w+x*2],a[y*2*w+x*2+1],a[(y*2+1)*w+x*2],a[(y*2+1)*w+x*2+1]); w/=2; h/=2; } }
static void pictures(void) { for (int t=0;t<T_FIRE;t++) if (t!=T_LEAF) picture(t,t==T_GLOW?64:256,t==T_GLOW?64:256); picture(T_SKY,256,128); for (int i=0;i<256;i++) flames[i]=flame(i);
	glGenTextures(1,&tex[T_FIRE]); glBindTexture(GL_TEXTURE_2D,tex[T_FIRE]); kind(1,0,0); glTexImage2D(GL_TEXTURE_2D,0,GL_RGBA,64,64,0,GL_RGBA,GL_UNSIGNED_BYTE,firepic);
	glGenTextures(1,&tex[T_BACK]); glBindTexture(GL_TEXTURE_2D,tex[T_BACK]); kind(1,0,0); glTexImage2D(GL_TEXTURE_2D,0,GL_RGB,512,512,0,GL_RGB,GL_UNSIGNED_BYTE,0); }
static void newfire(void) { for (int i=0;i<4096;i++) firepic[i]=flames[fire[i]]; glBindTexture(GL_TEXTURE_2D,tex[T_FIRE]); glTexSubImage2D(GL_TEXTURE_2D,0,0,0,64,64,GL_RGBA,GL_UNSIGNED_BYTE,firepic); }

/* ---- points; those that never change lie in buffers of the graphics chip ---- */
typedef struct { float x,y,z; u32 c; float u,v; s8 n[4]; } P;
typedef struct { GLuint b; int n; } Part;
#define ROOM 24000
static P room[ROOM]; static int roomn; static Part models_[M_COUNT],trees[64],built[ROADS],landp[64],roadp[ROADS]; static u16 quadindex[8192/4*6],landindex[8*8*6]; static GLuint qi,li; static int landcount;
static const float sun[3]={.44f,.75f,.49f};
static u32 gray(float v) { if (v>1) v=1; if (v<0) v=0; u32 k=(u32)(v*255); return 0xff000000u|k<<16|k<<8|k; }
static float lit(float d,float a) { float v=a+(d>0?d*.62f:-d*.2f); return v>1?1:v; }
static void store(Part* p) { glGenBuffers(1,&p->b); glBindBuffer(GL_ARRAY_BUFFER,p->b); glBufferData(GL_ARRAY_BUFFER,roomn*(int)sizeof(P),room,GL_STATIC_DRAW); p->n=roomn; roomn=0; }
static u32 times(u32 a,u32 b) { u32 r=0; for (int i=0;i<32;i+=8) r|=((a>>i&255)*(b>>i&255)/255)<<i; return r; }
#define STEP 8
static int cone(int n,const Tree* t,float y0,float y1,float r,int sides,int bark) { float s=G(t->s),X=G(t->x),Y=G(t->y),Z=G(t->z); for (int i=0;i<sides;i++) for (int k=0;k<(bark?6:3);k++) { static const u8 c[6]={0,2,1,1,2,3}; int q=bark?c[k]:k==0?0:k==1?2:1; float a=(i+(q&1))*6.2831853f/sides+t->a*.0001f; if (!bark&&q==2) a=(i+.5f)*6.2831853f/sides+t->a*.0001f;
	float rr=(bark?r:q==2?0:r)*s,sn=sinf(a),cs=cosf(a); /* q: 0 1 below, 2 3 above */ int up=q>>1; float d=(cs*sun[0]+sn*sun[2])*.8f+sun[1]*.45f; P v={X+cs*rr,Y+(up?y1:y0)*s,Z+sn*rr,times(gray(bark?lit(d,.12f):(up?.95f:.45f)*lit(d,.45f)),0xffa0f0c0u),bark?q*.02f+.02f:(cs*r+1)*2,bark?.02f:(up?0:1)*2.f+sn*r,{0,0,0,0}}; room[n++]=v; } return n; }
static u8 treesof[64]; static int treesize;
static int baking; static void r_mesh(int k,const Mat* a,u32 c);
static void corners(void) { for (int i=0;i<8192/4;i++) { static const u8 q[6]={0,1,2,0,2,3}; for (int k=0;k<6;k++) quadindex[i*6+k]=(u16)(i*4+q[k]); } glGenBuffers(1,&qi); glBindBuffer(GL_ELEMENT_ARRAY_BUFFER,qi); glBufferData(GL_ELEMENT_ARRAY_BUFFER,sizeof quadindex,quadindex,GL_STATIC_DRAW); }
static void models_ready(void) {
	for (int j=0;j<STEP;j++) for (int i=0;i<STEP;i++) { int a=j*(STEP+1)+i; const int q[6]={a,a+STEP+1,a+STEP+2,a,a+STEP+2,a+1}; for (int k=0;k<6;k++) landindex[landcount++]=(u16)q[k]; } glGenBuffers(1,&li); glBindBuffer(GL_ELEMENT_ARRAY_BUFFER,li); glBufferData(GL_ELEMENT_ARRAY_BUFFER,sizeof landindex,landindex,GL_STATIC_DRAW);
	for (int k=0;k<M_COUNT;k++) { if (k==M_TREE) continue; const Vert* v=vert+mesh[k].first; int n=mesh[k].quads*4; for (int i=0;i<n;i++) { P p={G(v[i].x),G(v[i].y),G(v[i].z),0xffffffffu,v[i].u*(1/255.f),v[i].v*(1/255.f),{v[i].nx,v[i].ny,v[i].nz,0}}; room[i]=p; } roomn=n; store(&models_[k]); }
	for (int c=0;c<64;c++) { int n=(STEP+1)*(STEP+1); for (int k=0;k<n;k++) { s32 i=(k%(STEP+1))*8*ONE/STEP,j=(k/(STEP+1))*8*ONE/STEP,x=(c&7)*8*ONE+i,z=(c>>3)*8*ONE+j,h=height(x,z),d=ONE/2; float a=G(height(x-d,z)-height(x+d,z)),b=G(height(x,z-d)-height(x,z+d)),l=1/sqrtf(a*a+b*b+1); int t=205+(int)(hash((u32)((x&(64*ONE-1))>>11),(u32)((z&(64*ONE-1))>>11))>>7); if (h<WATER) t=t*2/3; P p={G(i)-4,G(h),G(j)-4,gray(lit((a*sun[0]+sun[1]+b*sun[2])*l,.40f)*t*(1/255.f)),G(i)*.5f,G(j)*.5f,{0,0,0,0}}; room[k]=p; } roomn=n; store(&landp[c]); }
	for (int i=0;i<ROADS;i++) { for (int k=0;k<=4;k++) for (int e=0;e<2;e++) { int q=(i+e)&(ROADS-1); s32 w=(k-2)*ONE*9/10; P p={G(wrap(road[q].x-road[i].x)+fmul(fcos(road[q].a),w)),G(road[q].y-road[i].y),G(wrap(road[q].z-road[i].z)-fmul(fsin(road[q].a),w)),0xffe0e0e0u,k*.25f,(float)((i&1)+e)*.5f,{0,0,0,0}}; room[k*2+e]=p; } roomn=10; store(&roadp[i]); }
	for (int c=0;c<64;c++) { int n=0; treesize=7*3+6*3; for (int i=treeat[c];i<treeat[c+1]&&n<ROOM-treesize;i++) { n=cone(n,&tree[i],.2f,1.5f,.62f,7,0); n=cone(n,&tree[i],1.0f,2.25f,.42f,6,0); } roomn=n; store(&trees[c]); }
	baking=1; for (int i=0;i<ROADS;i++) { roomn=0; if (i%HOUSESTEP==0) for (int k=0;k<2;k++) house(i,k,0,0,0); store(&built[i]); } baking=0; }

/* ---- drawing ---- */
static float vm[3][3]; static int nowtex=-1,islit=-1,see=-1; static u32 calls,points; static GLuint nowbuf=~0u,nowind=~0u;
static void matrix(float* o,const s32* m) { for (int c=0;c<4;c++) { for (int r=0;r<3;r++) o[c*4+r]=vm[r][0]*G(m[c*3])+vm[r][1]*G(m[c*3+1])+vm[r][2]*G(m[c*3+2]); o[c*4+3]=c==3; } }
static void usetex(int t) { if (t!=nowtex) { glBindTexture(GL_TEXTURE_2D,tex[t]); nowtex=t; } }
static void light(int on) { if (islit!=on) { islit=on; if (on) { glEnable(GL_LIGHTING); glEnableClientState(GL_NORMAL_ARRAY); glDisableClientState(GL_COLOR_ARRAY); } else { glDisable(GL_LIGHTING); glDisableClientState(GL_NORMAL_ARRAY); glEnableClientState(GL_COLOR_ARRAY); } } }
enum { SOLID,MIX,ADD }; static void through(int k) { if (see!=k) { see=k; if (k==SOLID) { glDisable(GL_BLEND); glDepthMask(1); } else { glEnable(GL_BLEND); glDepthMask(0); glBlendFunc(GL_SRC_ALPHA,k==ADD?GL_ONE:GL_ONE_MINUS_SRC_ALPHA); } } }
static void from(GLuint b,const P* p) { if (nowbuf!=b||!b) { nowbuf=b; glBindBuffer(GL_ARRAY_BUFFER,b); glVertexPointer(3,GL_FLOAT,sizeof(P),&p->x); glColorPointer(4,GL_UNSIGNED_BYTE,sizeof(P),&p->c); glTexCoordPointer(2,GL_FLOAT,sizeof(P),&p->u); glNormalPointer(GL_BYTE,sizeof(P),p->n); } }
static void index_(GLuint b) { if (nowind!=b) { nowind=b; glBindBuffer(GL_ELEMENT_ARRAY_BUFFER,b); } }
static void place(s32 x,s32 y,s32 z) { s32 a[12]={ONE,0,0,0,ONE,0,0,0,ONE,x,y,z}; float m[16]; matrix(m,a); glLoadMatrixf(m); }
static void sheet(GLuint i,int n) { index_(i); glDrawElements(GL_TRIANGLES,n,GL_UNSIGNED_SHORT,0); calls++; points+=(u32)n; }
static void r_view(const Mat* v) { for (int r=0;r<3;r++) for (int c=0;c<3;c++) vm[r][c]=G(v->m[c*3+r]); place(0,0,0); static const float d[4]={.44f,.75f,.49f,0}; glLightfv(GL_LIGHT0,GL_POSITION,d); }
/* see-through things, gathered */
#define QUADS 2000
static P qp[QUADS*4]; static int qn,qtex=-1,qglow;
static void flush(void) { if (qtex<0) return; if (qn) { light(0); through(qtex==T_SKY?MIX:qglow?ADD:MIX); usetex(qtex); from(0,qp); place(0,0,0); if (qglow) glDisable(GL_FOG); sheet(qi,qn*6); if (qglow) glEnable(GL_FOG); } qn=0; qtex=-1; }
static P* quad(int t,int glow,u32 c) { if (qtex!=t||qglow!=glow||qn>=QUADS) { flush(); qtex=t; qglow=glow; } P* p=qp+4*qn++; for (int k=0;k<4;k++) p[k].c=c; return p; }
static void r_quad(int t,const s32 p[4][3],u32 c,int glow) { if (!(c>>24)) return; P* q=quad(t,glow,c); for (int k=0;k<4;k++) { q[k].x=G(p[k][0]); q[k].y=G(p[k][1]); q[k].z=G(p[k][2]); q[k].u=k==1||k==2; q[k].v=k>1; } }
static void r_mesh(int k,const Mat* a,u32 c) { if (baking) { float m[12]; for (int i=0;i<12;i++) m[i]=G(a->m[i]); const Vert* v=vert+mesh[k].first; for (int i=0;i<mesh[k].quads*4;i++) { float x=G(v[i].x),y=G(v[i].y),z=G(v[i].z),o[3],n[3],l=0; for (int j=0;j<3;j++) { o[j]=m[j]*x+m[3+j]*y+m[6+j]*z+m[9+j]; n[j]=m[j]*v[i].nx+m[3+j]*v[i].ny+m[6+j]*v[i].nz; l+=n[j]*n[j]; }
		P p={o[0],o[1],o[2],gray(lit((n[0]*sun[0]+n[1]*sun[1]+n[2]*sun[2])/sqrtf(l+.01f),.45f)),v[i].u*(1/255.f),v[i].v*(1/255.f),{0,0,0,0}}; if (roomn<ROOM) room[roomn++]=p; } return; }
	flush(); light(1); through(SOLID); usetex(mesh[k].tex); from(models_[k].b,0); glColor4ub((GLubyte)c,(GLubyte)(c>>8),(GLubyte)(c>>16),255); float m[16]; matrix(m,a->m); glLoadMatrixf(m); sheet(qi,models_[k].n/4*6); }
static void still(const Part* p,int t,s32 x,s32 y,s32 z) { flush(); light(0); through(SOLID); usetex(t); from(p->b,0); place(x,y,z); }
static void r_trees(int c,s32 x,s32 y,s32 z,int many) { int n=0; for (int i=treeat[c];i<treeat[c+1]&&tree[i].rare<many;i++) n++; n*=treesize; if (n>trees[c].n) n=trees[c].n; if (!n) return; still(&trees[c],T_GRASS,x,y,z); glDrawArrays(GL_TRIANGLES,0,n); calls++; points+=(u32)n; }
static void r_houses(int i,s32 x,s32 y,s32 z) { if (!built[i].n) return; still(&built[i],(i/HOUSESTEP)&1?T_CLOTH:T_HOUSE,x,y,z); sheet(qi,built[i].n/4*6); }
static int wetn; static struct { s32 x,z; } wet[80];
static void r_chunk(int cx,int cz,s32 x,s32 y,s32 z,s32 dist) { (void)dist; int c=cz*8+cx; still(&landp[c],T_GRASS,x,y,z); sheet(li,landcount);
	if (wetn<80) { int w=0; for (int j=0;j<=8;j+=2) for (int i=0;i<=8;i+=2) w|=hmap[(cz*8+j)&63][(cx*8+i)&63]<WATER; if (w) { wet[wetn].x=x; wet[wetn++].z=z; } } }
static void r_road(int i,s32 x,s32 y,s32 z) { still(&roadp[i],T_ROAD,x,y,z); glDrawArrays(GL_TRIANGLE_STRIP,0,10); calls++; points+=10; }
static void water(void) { flush(); float t=step*.004f; for (int i=0;i<wetn;i++) for (int k=0;k<4;k++) { float x=G(wet[i].x)-4+(k&1)*4,z=G(wet[i].z)-4+(k>>1)*4; P* q=quad(T_WATER,0,0xb8ffffffu); for (int a=0;a<4;a++) { int r=a==1||a==2,d=a>1; float X=x+r*4,Z=z+d*4; s32 wx=(s32)(X*4096)+cam.x,wz=(s32)(Z*4096)+cam.z; q[a].x=X; q[a].y=G(WATER-cam.y+(fsin(wx*5+step*300)+fsin(wz*7+step*220))/28); q[a].z=Z; q[a].u=((k&1)+r)+t; q[a].v=((k>>1)+d)+t; } } wetn=0; flush(); }
static void sky(void) { glDisable(GL_FOG); glDisable(GL_DEPTH_TEST); for (int i=0;i<24;i++) { P* q=quad(T_SKY,0,0xffffffffu); for (int c=0;c<4;c++) { int r=c==1||c==2,d=c>1; s32 a=(i+r)*65536/24; q[c].x=G(fsin(a))*45; q[c].y=d?-7:26; q[c].z=G(fcos(a))*45; q[c].u=(i+r)*(1/6.f); q[c].v=d?.98f:.02f; } } flush(); glEnable(GL_FOG); glEnable(GL_DEPTH_TEST); }
#define SW 320
#define SH 480
static int fbw=SW,fbh=SH;
static void afresh(void) { nowtex=islit=see=-1; nowbuf=nowind=~0u; glEnable(GL_TEXTURE_2D); glEnableClientState(GL_VERTEX_ARRAY); glEnableClientState(GL_TEXTURE_COORD_ARRAY); glEnable(GL_COLOR_MATERIAL); glEnable(GL_NORMALIZE); glEnable(GL_LIGHT0); static const float a[4]={.42f,.42f,.42f,1},w[4]={.62f,.62f,.62f,1},hz[4]={.78f,.88f,.98f,1}; glLightModelfv(GL_LIGHT_MODEL_AMBIENT,a); glLightfv(GL_LIGHT0,GL_DIFFUSE,w); glFogf(GL_FOG_MODE,GL_EXP2); glFogf(GL_FOG_DENSITY,.033f); glFogfv(GL_FOG_COLOR,hz); glTexEnvi(GL_TEXTURE_ENV,GL_TEXTURE_ENV_MODE,GL_MODULATE); glDepthFunc(GL_LEQUAL); glDisable(GL_CULL_FACE); glShadeModel(GL_SMOOTH); }
static void draw3d(void) {
#ifdef NODRAW /* for measuring the steps alone */
	return;
#endif
	glMatrixMode(GL_PROJECTION); glLoadIdentity(); float n=.3f,t=.62f*n; glFrustumf(-t*SW/SH,t*SW/SH,-t,t,n,80); glMatrixMode(GL_MODELVIEW); glEnable(GL_DEPTH_TEST); glEnable(GL_FOG); looking(); r_view(&view); wetn=0; sky(); scenery(); water(); }

/* ---- letters and pages ---- */
#define LW 8
#define LH 12
#define BIG 2
#define SMALL 1
#define REALCLOCK
#define RATE 6000
#define FULL "60.0 60.0 60.0 60.0"
static void flatmode(void) { flush(); glMatrixMode(GL_PROJECTION); glLoadIdentity(); glOrthof(0,SW,SH,0,-1,1); glMatrixMode(GL_MODELVIEW); glDisable(GL_DEPTH_TEST); glDisable(GL_FOG); for (int r=0;r<3;r++) for (int c=0;c<3;c++) vm[r][c]=r==c; }
static void rect(int t,float x,float y,float w,float h,float u0,float v0,float u1,float v1,u32 c) { P* q=quad(t,0,c); for (int k=0;k<4;k++) { int r=k==1||k==2,d=k>1; q[k].x=x+(r?w:0); q[k].y=y+(d?h:0); q[k].z=0; q[k].u=r?u1:u0; q[k].v=d?v1:v0; } }
static void text(int x,int y,int size,const char* s,u32 c) { for (;*s;s++,x+=LW*size) { int g=(*s>='a'?*s-32:*s)-32; if (g>0) rect(T_FONT,(float)x,(float)y,(float)(LW*size),(float)(LH*size),(g&15)/16.f,(g>>4)*12/64.f,((g&15)+1)/16.f,((g>>4)+1)*12/64.f,c); } }
static EAGLContext* gl; static GLuint fb,rb,db; static double began;
static u32 ticks(void) { return (u32)((CFAbsoluteTimeGetCurrent()-began)*60); }
static void events(void) { while (CFRunLoopRunInMode(kCFRunLoopDefaultMode,0,1)==4) {} }
static void rest(u32 t) { while (ticks()<t) { events(); usleep(1000); } }
static void frame(void) { glClearColor(.78f,.88f,.98f,1); glBindFramebufferOES(GL_FRAMEBUFFER_OES,fb); glViewport(0,0,fbw,fbh); glDepthMask(1); see=-1; glClear(GL_COLOR_BUFFER_BIT|GL_DEPTH_BUFFER_BIT); calls=points=0; }
static void present(void) { flush(); static u32 last; glBindRenderbufferOES(GL_RENDERBUFFER_OES,rb); [gl presentRenderbuffer:GL_RENDERBUFFER_OES]; events(); while (ticks()==last) usleep(500); last=ticks(); }
static void pagebegin(void) { afresh(); frame(); flatmode(); rect(T_WHITE,0,0,SW,SH,0,0,1,1,0xff241812u); }
static void pageend(void) { present(); }
static void hook_scene(int sc) { (void)sc; }

/* ---- sound: every voice is a source of OpenAL; the repeating waves lie ready for ten octaves ---- */
static ALuint src[VOICES],low[3][10],hit[W_COUNT]; static int vo[VOICES],vl[VOICES]; static float half[193]; static ALuint nowbuffer[VOICES];
static void s_play(int v,int w,int tone,int loud,int side) { if (!loud) { alSourceStop(src[v]); vo[v]=-1; return; } int t=tone,o=5; while (t<0) { t+=192; o--; } while (t>=192) { t-=192; o++; } if (o<0) o=0; if (o>9) o=9; ALuint b=w<3?low[w][o]:hit[w]; float pitch=half[t]; if (w>=3) for (;o>5;o--) pitch*=2; if (w>=3) for (;o<5;o++) pitch*=.5f;
	alSourcef(src[v],AL_GAIN,loud*(1/80.f)>1?1:loud*(1/80.f)); alSourcef(src[v],AL_PITCH,pitch); alSource3f(src[v],AL_POSITION,(side-64)*(1/64.f),0,-1); if (w<3&&vo[v]==w&&nowbuffer[v]==b) return; alSourceStop(src[v]); alSourcei(src[v],AL_BUFFER,(ALint)b); nowbuffer[v]=b; alSourcei(src[v],AL_LOOPING,w<3); alSourcePlay(src[v]); vo[v]=w; }
static void soundready(void) { waves(); ALCdevice* d=alcOpenDevice(0); ALCcontext* c=alcCreateContext(d,0); alcMakeContextCurrent(c); half[0]=1; for (int i=1;i<193;i++) half[i]=half[i-1]*1.00361640f; alGenSources(VOICES,src); static s16 a[6144];
	/* one cycle of 64 points at 440 Hz is 28160 a second; higher octaves leave points out, lower ones have the same points at a lower rate */
	for (int w=0;w<3;w++) for (int o=0;o<10;o++) { int step_=1,rate=28160; for (int k=o;k<5;k++) rate/=2; for (int k=5;k<o;k++) { if (step_<16) step_*=2; } int n=64/step_; for (int i=0;i<n*32;i++) a[i]=(s16)(wave[w][(i*step_)%64]*255); alGenBuffers(1,&low[w][o]); alBufferData(low[w][o],AL_FORMAT_MONO16,a,n*32*2,rate); }
	for (int w=3;w<W_COUNT;w++) { for (int i=0;i<wlen[w];i++) a[i]=(s16)(wave[w][i]*255); alGenBuffers(1,&hit[w]); alBufferData(hit[w],AL_FORMAT_MONO16,a,wlen[w]*2,16384); } for (int i=0;i<VOICES;i++) { vo[i]=-1; alSourcef(src[i],AL_ROLLOFF_FACTOR,0); } }

static void hook_time(int x,int y); static void shown(int sc);
#include "../common/run.h"
static void hook_time(int x,int y) { (void)x; (void)y; }
#define GLOWS 5
/* BATTLE: the finished view is laid over itself several times, larger each time, so that bright things shine */
static void shine(void) { flatmode(); usetex(T_BACK); glCopyTexSubImage2D(GL_TEXTURE_2D,0,0,0,0,0,fbw>512?512:fbw,fbh>512?512:fbh); float u=(fbw>512?512:fbw)/512.f,v=(fbh>512?512:fbh)/512.f; for (int k=1;k<GLOWS;k++) { float g=k*7.f; rect(T_BACK,-g,-g*1.5f,SW+2*g,SH+3*g,0,v,u,0,0x14ffffffu); qglow=1; flush(); } }
static void shown(int sc) { afresh(); frame(); if (sc==3) newfire(); nowtex=-1; draw3d(); if (sc==3) shine(); flatmode(); text(12,SH-40,2,names[sc],WHITE); { char q[8]={(char)('1'+sc),' ','O','F',' ','4',0}; text(SW-60,SH-26,1,q,YELLOW); }
#ifdef TIME
	{ char q[12]; num(q,(int)calls,6); text(8,8,1,q,WHITE); num(q,(int)points/3,7); text(80,8,1,q,GREEN); num(q,(int)glGetError(),5); text(160,8,1,q,WHITE); }
#endif
	present(); }

@interface BenchView : UIView @end
@implementation BenchView + (Class)layerClass { return [CAEAGLLayer class]; } @end
@interface BenchDelegate : NSObject { UIWindow* window; BenchView* sheet; } @end
@implementation BenchDelegate
- (void)applicationDidFinishLaunching:(UIApplication*)app { [app setStatusBarHidden:YES]; [app setIdleTimerDisabled:YES]; CGRect r=[[UIScreen mainScreen] bounds]; window=[[UIWindow alloc] initWithFrame:r]; sheet=[[BenchView alloc] initWithFrame:r]; [window addSubview:sheet]; [window makeKeyAndVisible]; CAEAGLLayer* l=[sheet layer]; [l setOpaque:YES];
	fbw=(int)r.size.width; fbh=(int)r.size.height; gl=[[EAGLContext alloc] initWithAPI:1]; [EAGLContext setCurrentContext:gl]; glGenFramebuffersOES(1,&fb); glBindFramebufferOES(GL_FRAMEBUFFER_OES,fb); glGenRenderbuffersOES(1,&rb); glBindRenderbufferOES(GL_RENDERBUFFER_OES,rb); [gl renderbufferStorage:GL_RENDERBUFFER_OES fromDrawable:l]; glFramebufferRenderbufferOES(GL_FRAMEBUFFER_OES,GL_COLOR_ATTACHMENT0_OES,GL_RENDERBUFFER_OES,rb);
	glGenRenderbuffersOES(1,&db); glBindRenderbufferOES(GL_RENDERBUFFER_OES,db); glRenderbufferStorageOES(GL_RENDERBUFFER_OES,GL_DEPTH_COMPONENT16_OES,fbw,fbh); glFramebufferRenderbufferOES(GL_FRAMEBUFFER_OES,GL_DEPTH_ATTACHMENT_OES,GL_RENDERBUFFER_OES,db); [self performSelector:@selector(play) withObject:nil afterDelay:0.05]; }
- (void)play { began=CFAbsoluteTimeGetCurrent(); sines(); models(); world(); forest(); afresh(); picture(T_FONT,128,64); picture(T_WHITE,8,8); corners(); title(); u32 t0=ticks(); models_ready(); pictures(); soundready(); nowbuf=~0u; rest(t0+240); whole(); }
@end
int main(int argc,char** argv) { NSAutoreleasePool* p=[[NSAutoreleasePool alloc] init]; int r=UIApplicationMain(argc,argv,nil,[NSString stringWithUTF8String:"BenchDelegate"]); [p drain]; return r; }
