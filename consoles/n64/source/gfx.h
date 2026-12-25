/* gfx.h : the Nintendo 64's way to do what shapes.h does on the Dreamcast, under the same names. Models lie ready as orders and points; the graphics chip turns and lights them. What bends (tubes, land, mist) is made of points by the processor in every picture */
#define APART __attribute__((noinline))
typedef struct { s16 i[16]; u16 f[16]; } Mtx; typedef float MF[4][4]; typedef struct { float m[12]; } Pose; typedef struct { float x,y,z; } P3;
#include "dc/colors.h"
#define ORDERS 16000
#define POINTS 13000
#define MATS 700
static Gfx list[ORDERS] ALIGN16; static Gfx* g; static Mtx mt[MATS] ALIGN16; static Mtx* mp; static Vtx dv[POINTS] ALIGN16; static Vtx* vp; /* one of each: the next picture begins when the chips are done with this one */
static u16 fb[3][320*240] __attribute__((aligned(64))),zb[320*240] __attribute__((aligned(64))); static int fbn; static u32 fbb[1];
#define C(x,y) (g->a=(x),g->b=(y),g++)
#define SYNC() C(0xE7000000,0)
#define CALL(l) C(0xDE000000,(u32)(l))
#define VERTS(p,n,at) C(0x01000000|(n)<<12|((at)+(n))<<1,(u32)(p))
#define TRI2(a,b,c,d,e,f) C(0x06000000|(a)<<17|(b)<<9|(c)<<1,(d)<<17|(e)<<9|(f)<<1)
static void tofix(Mtx* o,const MF m) { const float* p=&m[0][0]; for (int i=0;i<16;i++) { s32 v=(s32)(p[i]*65536.f); o->i[i]=v>>16; o->f[i]=v; } }
/* ---- what is set in the chip, so that nothing is set twice ---- */
enum { R_SOLID,R_HOLES,R_GLASS,R_LIGHT }; enum { F_NONE,F_ONE,F_EACH }; /* haze: none, one amount for the whole thing, or one in every point */
#ifdef PROF
static u32 mark_t[16],mark_c; static int mark_n;
#define MARK(n) mark(n)
#else
#define MARK(n)
#endif
static int is_s,is_look,is_mode,is_geo,is_fog,is_lights; static float eyescale=64; static int fogged; static float fog0,fog1; static u32 fogc; static int recording; static u32 scroll_[4];
static int is_key; static void forget(void) { is_key=-1; is_s=is_look=is_mode=is_geo=is_fog=-1; is_lights=0; }
static APART void surface_(int s,int rm,int fog,int lit_) { if (rm>=R_GLASS||!fogged&&!recording) fog=F_NONE; else if (recording) fog=F_ONE; int look=surf[s].look; if (s!=is_s) { CALL(surf[s].d); is_s=s; if (look==L_LIVE) for (int i=0;i<4;i+=2) C(scroll_[i],scroll_[i+1]); } if (look!=is_look) { SYNC(); *g++=looks[look][0]; is_look=look; } int mode=surf[s].pal|rm<<1|fog<<3; if (mode!=is_mode) { is_mode=mode; static const u32 first[3]={0x0C080000u,0xC4000000u,0xC8000000u},second[4]={0x00112078u,0x00113079u,0x00104A50u,0x001249D8u}; SYNC(); C(0xEF000000u|1u<<20|1u<<19|2u<<12|(surf[s].pal?2u<<14:0)|6u<<9|3u<<6|3u<<4,first[fog]|second[rm]); }
	if (lit_!=is_geo) { is_geo=lit_; C(0xD9000000,0x200005|(lit_?0x20000:0)); } }
static inline void surface(int s,int rm,int fog,int lit_) { int k=s<<6|rm<<4|fog<<1|lit_; if (k==is_key) return; surface_(s,rm,fog,lit_); is_key=recording?-1:k; }
static int hazed(float d) { if (!fogged) return 0; float t=(d-fog0)/(fog1-fog0); return t<0?0:t>1?255:(int)(t*255); }
static void haze(float from,float to,u32 color) { is_key=-1; fog0=from; fog1=to; fogc=color<<8; fogged=1; }
static void fog_one(float d) { if (!fogged) return; int a=hazed(d); if (a!=is_fog) { is_fog=a; C(0xF8000000,fogc|a); } }
#ifdef PROF
static u32 mark_last,mark_worst[16]; static u32 count(void); static void mark(int n) { u32 c=count(),d=c-mark_last; mark_last=c; if (mark_n>=0) { mark_t[mark_n]+=d; if (d>mark_worst[mark_n]) mark_worst[mark_n]=d; } mark_n=n; }
#endif
static u32 ticks_(void) { return vtick; } static u32 count(void) { u32 c; __asm__ volatile("mfc0 %0,$9":"=r"(c)); return c; }

/* ---- the view: as on the Dreamcast, whose picture is 640 by 480 ---- */
static int based; static float M[12],zoom=560,edge[4];
static APART void lens(void) { const float n=.4f*eyescale,f=300*eyescale; MF p={{zoom/320,0,0,0},{0,zoom/240,0,0},{0,0,(f+n)/(f-n),1},{0,0,-2*f*n/(f-n),0}}; tofix(mp,p); C(0xDA380006|1,(u32)mp); mp++; float a1=1/fsqrt_(zoom*zoom+320*320),b1=1/fsqrt_(zoom*zoom+240*240); edge[0]=zoom*a1; edge[1]=320*a1; edge[2]=zoom*b1; edge[3]=240*b1; }
static float eyex,eyez; static APART void view(float cx,float cy,float cz,float yaw,float pitch,float roll) { eyex=cx; eyez=cz; float s=fsin(yaw),c=fcos(yaw),sp=fsin(pitch),cp=fcos(pitch),R=fsin(roll),K=fcos(roll);
	float a[3]={c,0,-s},b[3]={s*sp,cp,c*sp}; for (int i=0;i<3;i++) { M[i]=a[i]*K+b[i]*R; M[4+i]=b[i]*K-a[i]*R; } M[8]=s*cp; M[9]=-sp; M[10]=c*cp; for (int i=0;i<12;i+=4) M[i+3]=-(M[i]*cx+M[i+1]*cy+M[i+2]*cz); lens(); is_lights=based=0; }
static int seen(float x,float y,float z,float r) { float d=M[8]*x+M[9]*y+M[10]*z+M[11],s=fabsf_(M[0]*x+M[1]*y+M[2]*z+M[3]),h=fabsf_(M[4]*x+M[5]*y+M[6]*z+M[7]); return d>-r+.3f&&s*edge[0]-d*edge[1]<r&&h*edge[2]-d*edge[3]<r; }
/* ---- light: a color for each of 64 steps from shade to sun. The chip only knows "none" and "from one side", so its light begins a little darker to come close to the 64 steps ---- */
static float LX=.48f,LY=.72f,LZ=-.5f,ambient=24; static u32 lit[64]; static float shade_[6];
static void lights(float r0,float g0,float b0,float r1,float g1,float b1) { float q[6]={r0,g0,b0,r1,g1,b1}; for (int i=0;i<6;i++) shade_[i]=q[i]; for (int i=0;i<64;i++) { float l=i*(1/63.f); int r=(r0+(r1-r0)*l)*255,k=(g0+(g1-g0)*l)*255,b=(b0+(b1-b0)*l)*255; lit[i]=(u32)r<<24|k<<16|b<<8; } is_lights=0; }
static u32 lamp(float l) { u32 o=0; for (int i=0;i<3;i++) { int v=(shade_[i]+(shade_[3+i]-shade_[i])*l)*255; o|=(u32)(v<0?0:v>255?255:v)<<(24-i*8); } return o; }
static APART void lamps(void) { is_lights=1; u32* q=(u32*)vp; vp+=2; float lo=(ambient-9)/63,hi=(ambient+36)/63; u32 a=lamp(lo<0?0:lo); int r=0; u32 d=0; for (int i=8;i<32;i+=8) { float v=(shade_[6-i/8]-shade_[3-i/8])*(hi-(lo<0?0:lo))*255; d|=(u32)(v<0?0:v>255?255:(int)v)<<i; } float n=127/fsqrt_(LX*LX+LY*LY+LZ*LZ); u32 dir=0; for (int i=0;i<3;i++) { int v=(M[i*4]*LX+M[i*4+1]*LY+M[i*4+2]*LZ)*n; dir|=(u32)(v&255)<<(24-i*8); } (void)r;
	q[0]=q[1]=d; q[2]=dir; q[3]=0; q[4]=q[5]=a; q[6]=q[7]=0; C(0xDB020000,24); C(0xDC08060A,(u32)q); C(0xDC08090A,(u32)(q+4)); }
static u32 grey(float k) { int i=k*63; return lit[i<0?0:i>63?63:i]; }

/* ---- poses: three rows of turned x, y, z and the place ---- */
static P3 v3(float x,float y,float z) { P3 p={x,y,z}; return p; }
static Pose placed(float x,float y,float z,float turn,float size) { float s=fsin(turn)*size,c=fcos(turn)*size; Pose p={{c,0,s,x, 0,size,0,y, -s,0,c,z}}; return p; }
static APART void turned(Pose* o,const Pose* p,float x,float y,float z,float rx,float ry,float rz,float size) { float s=fsin(rx),c=fcos(rx),S=fsin(ry),K=fcos(ry),t=fsin(rz),k=fcos(rz); float a[9]={K,S*s,S*c, 0,c,-s, -S,K*s,K*c},q[9]; for (int i=0;i<9;i+=3) { q[i]=(a[i]*k+a[i+1]*t)*size; q[i+1]=(a[i+1]*k-a[i]*t)*size; q[i+2]=a[i+2]*size; }
	Pose r; for (int i=0;i<12;i+=4) { const float* m=p->m+i; for (int e=0;e<3;e++) r.m[i+e]=m[0]*q[e]+m[1]*q[3+e]+m[2]*q[6+e]; r.m[i+3]=m[0]*x+m[1]*y+m[2]*z+m[3]; } *o=r; }
static float MV[12],LL[3]; static const Pose* now_at; static float S_=128,world_=128; /* how many steps of a point's place are 1.0 */
static APART void at(const Pose* p) { now_at=p; const float* q=p->m; for (int j=0;j<12;j+=4) { const float* v=M+j; for (int k=0;k<4;k++) MV[j+k]=v[0]*q[k]+v[1]*q[4+k]+v[2]*q[8+k]; MV[j+3]+=v[3]; } float l=36/fsqrt_(q[0]*q[0]+q[4]*q[4]+q[8]*q[8]); for (int k=0;k<3;k++) LL[k]=(q[k]*LX+q[4+k]*LY+q[8+k]*LZ)*l; }
static void matrix(float S) { S_=S; if (recording) return; based=0; float e=eyescale/S*65536.f; if (mp==mt+MATS) mp--; Mtx* o=mp++; for (int j=0;j<3;j++) { const float* v=MV+j*4; for (int i=0;i<3;i++) { s32 q=(s32)(v[i]*e); o->i[i*4+j]=q>>16; o->f[i*4+j]=q; } s32 q=(s32)(v[3]*eyescale*65536.f); o->i[12+j]=q>>16; o->f[12+j]=q; } o->i[3]=o->i[7]=o->i[11]=0; o->f[3]=o->f[7]=o->f[11]=0; o->i[15]=1; o->f[15]=0; C(0xDA380002|1,(u32)o); }
/* The view alone lies under everything, and the graphics chip multiplies the place of a thing with it. So the processor only writes the thing's own matrix */
static void put16(Mtx* o,int i,float v) { s32 q=(s32)(v*65536.f); o->i[i]=q>>16; o->f[i]=q; }
static Mtx* newm(void) { if (mp==mt+MATS) mp--; return mp++; }
static APART void base_(void) { based=1; Mtx* o=newm(); for (int j=0;j<3;j++) { for (int i=0;i<3;i++) put16(o,i*4+j,M[j*4+i]); put16(o,12+j,M[j*4+3]*eyescale); } o->i[3]=o->i[7]=o->i[11]=0; o->f[3]=o->f[7]=o->f[11]=0; o->i[15]=1; o->f[15]=0; C(0xDA380002|1,(u32)o); }
static inline void base(void) { if (!based) base_(); }
#define PUSH(m) C(0xDA380000u,(u32)(m))
#define THEN(m) C(0xDA380001u,(u32)(m))
#define POP() C(0xD8380002u,64)
/* a pose as a matrix. S: how many steps of a point are 1.0 */
static void posed(Mtx* o,const Pose* p,float S,float place) { const float* q=p->m; float e=65536.f/S; for (int j=0;j<3;j++,q+=4) { s32 a=(s32)(q[0]*e),b=(s32)(q[1]*e),c=(s32)(q[2]*e),d=(s32)(q[3]*place*65536.f); o->i[j]=a>>16; o->f[j]=a; o->i[4+j]=b>>16; o->f[4+j]=b; o->i[8+j]=c>>16; o->f[8+j]=c; o->i[12+j]=d>>16; o->f[12+j]=d; } o->i[3]=o->i[7]=o->i[11]=0; o->f[3]=o->f[7]=o->f[11]=0; o->i[15]=1; o->f[15]=0; }
/* can it be seen? r: its size. Gives how far away it is, or -1 */
static inline float sight(float x,float y,float z,float r) { float d=M[8]*x+M[9]*y+M[10]*z+M[11]; if (d<-r+.3f) return -1; float s=fabsf_(M[0]*x+M[1]*y+M[2]*z+M[3]); if (s*edge[0]-d*edge[1]>r) return -1; float h=fabsf_(M[4]*x+M[5]*y+M[6]*z+M[7]); if (h*edge[2]-d*edge[3]>r) return -1; return d<0?0:d; }
static void usexf(void) { matrix(world_); }
static const Pose here={{1,0,0,0, 0,1,0,0, 0,0,1,0}}; static void in_world(void) { at(&here); matrix(world_); }
/* places right in front of the eye: x to the right, y up, z away */
static void in_eye(void) { for (int i=0;i<12;i++) MV[i]=i%5==0; matrix(128); }
static P3 world(P3 a) { const float* m=now_at->m; P3 r={m[0]*a.x+m[1]*a.y+m[2]*a.z+m[3],m[4]*a.x+m[5]*a.y+m[6]*a.z+m[7],m[8]*a.x+m[9]*a.y+m[10]*a.z+m[11]}; return r; }
static P3 to_eye(float x,float y,float z) { P3 r={M[0]*x+M[1]*y+M[2]*z+M[3],M[4]*x+M[5]*y+M[6]*z+M[7],M[8]*x+M[9]*y+M[10]*z+M[11]}; return r; }

/* ---- points ---- */
static int full(int n) { return vp+n>dv+POINTS||g+n*2+60>list+ORDERS; }
static inline u32 st(float u,float v,int w,int h) { return (u32)(s32)(u*w*32-16)<<16|((s32)(v*h*32-16)&0xffff); }
static inline void put(Vtx* v,float x,float y,float z,u32 uv,u32 c) { v->x=(s32)(x*S_); v->y=(s32)(y*S_); v->z=(s32)(z*S_); *(u32*)&v->s=uv; *(u32*)v->c=c; }
static inline float depth(float x,float y,float z) { return MV[8]*x+MV[9]*y+MV[10]*z+MV[11]; }
/* the triangles of a field of w by h points that lie one after the other, made once for every size */
static Gfx mesh_[17][120] ALIGN16; static void meshes(void) { for (int w=2;w<=16;w++) { int h=32/w; g=mesh_[w]; for (int j=0;j<h;j++) for (int i=0;i+1<w;i++) { int a=j*w+i,b=(j+1<h?a+w:i); TRI2(a,a+1,b,a+1,b+1,b); } } g=list; }
static void faces(int w,int h) { const Gfx* s=mesh_[w]; for (int n=(w-1)*(h-1);n--;) *g++=*s++; }
/* the chip keeps the last row of points while the next ones come, so no point is sent twice */
static void field(const Vtx* v,int w,int h) { if (w<=16) { int m=32/w,k=h<m?h:m,last=k-1; VERTS(v,k*w,0); faces(w,k); v+=k*w; h-=k; while (h>0) { int n=h<m-1?h:m-1; h-=n; int at=last+1==m?0:last+1,a=n<m-at?n:m-at; VERTS(v,a*w,at*w); v+=a*w; if (n>a) { VERTS(v,(n-a)*w,0); v+=(n-a)*w; } while (n--) { const Gfx* q=mesh_[w]+last*(w-1); for (int i=w-1;i--;) *g++=*q++; if (++last==m) last=0; } } return; }
	for (int i=0;i+1<w;i+=7) { int c=w-i<8?w-i:8; for (int j=0;j+1<h;j+=3) { int k=h-j<4?h-j:4; for (int r=0;r<k;r++) VERTS(v+(j+r)*w+i,c,r*c); faces(c,k); } } }
/* a strip of triangles from points that were put in a row */
static void strip(const Vtx* v,int n) { VERTS(v,n,0); for (int i=0;i+2<n;i+=2) { if (i+3<n) TRI2(i,i+1,i+2,i+1,i+3,i+2); else C(0x05000000|i<<17|(i+1)<<9|(i+2)<<1,0); } }
/* a field of w by h points that a small function places */
static void ground_of(int w,int h,P3 (*f)(int,int),u32 (*c)(int,int),float us,float vs,int s) { if (full(w*h)) return; in_world(); surface(s,R_SOLID,F_EACH,0); fog_one(0); Vtx* v=vp; int tw=s==S_TONGUE||s==S_FLOOR?128:64; for (int j=0;j<h;j++) for (int i=0;i<w;i++,vp++) { P3 p=f(i,j); put(vp,p.x,p.y,p.z,st(i*us,j*vs,tw,64),c(i,j)|hazed(depth(p.x,p.y,p.z))); } field(v,w,h); }
/* the picture laid over itself: both move, each its own way */
static void living(float T,float drift,float bend,int h) { int m=h*4-1,a=(int)(T*drift)&255,w=-(int)(T*drift*.6f)&255,b=(int)(fsin(T*.09f)*bend)&m,e=-(int)(fsin(T*.07f)*bend)&m; scroll_[0]=0xF2000000|a<<12|b; scroll_[1]=(a+252)<<12|(b+h*4-4); scroll_[2]=0xF2000000|w<<12|e; scroll_[3]=1u<<24|(w+252)<<12|(e+h*4-4); is_s=is_key=-1; }

/* ---- clay: bent tubes and balls, a bit lumpy as if made by hand ---- */
static int skin; enum { FURRY=0 };
static int surface_of(int c) { return c==FUR?S_FUR+skin:c==EYE?S_WHITE:c==WOUND||c==WOUNDG?S_WOUND:S_CELLS; }
static u32 cell(int c,float u,float v) { if (c==FUR) return st(.016f+.968f*u,.016f+.968f*v,64,64); if (c==EYE) return st(.06f+.88f*u,.06f+.88f*v,32,32); if (c==WOUND||c==WOUNDG) return st((c-WOUND+.06f+.88f*u)*.5f,.06f+.88f*v,64,32); return st(((c&7)+.06f+.88f*u)*.125f,((c>>3)+.06f+.88f*v)*.25f,64,32); }
static u32 cells_[COLORS+1][2][9]; static const u32* cell_row(int c,int k) { return cells_[c==FUR?COLORS:c][k]; }
#define RING 9
static float ring_c[8][RING],ring_s[8][RING];
static void clay_start(void) { for (int c=0;c<=COLORS;c++) for (int k=0;k<2;k++) for (int i=0;i<9;i++) cells_[c][k][i]=cell(c==COLORS?FUR:c,fabsf_(i-4.f)*.25f,k?.9f:.1f); for (int k=0;k<8;k++) for (int i=0;i<RING;i++) { float r=1+(hash(i&7,k+40)-.5f)*.13f; ring_c[k][i]=fcos(i/8.f)*r; ring_s[k][i]=fsin(i/8.f)*r; } }
static int fine=1; enum { PLAIN,BALL }; enum { SIDE_X,SIDE_Z,SIDE_Y };
static void clayhead(void) { usexf(); }
static APART void tube(P3 a,P3 b,P3 c,float ra,float rb,float rc,float flat,int kind,int rings,int c0,int change,int c1,int side) { int step=fine?1:2,n=fine?9:5; float sx=side==SIDE_X,sy=side==SIDE_Y,sz=side==SIDE_Z; if (!fine&&rings>4) rings=(rings+1)/2,change=(change+1)/2; float inv=1.f/(rings-1); if (full((rings+1)*n)) return;
	Vtx* run=vp; int have=0,col=c0; float big=fsqrt_(MV[8]*MV[8]+MV[9]*MV[9]+MV[10]*MV[10]); const u32* tex[2]={cell_row(c0,0),cell_row(c0,1)}; const float m8=MV[8],m9=MV[9],m10=MV[10],m11=MV[11],l0=LL[0],l1=LL[1],l2=LL[2],S=S_,amb=ambient; const int geo=recording;
	for (int k=0;k<rings;k++) { float t=k*inv,o=1-t,A=o*o,B=2*o*t,D=t*t; float ex=2*(o*(b.x-a.x)+t*(c.x-b.x)),ey=2*(o*(b.y-a.y)+t*(c.y-b.y)),ez=2*(o*(b.z-a.z)+t*(c.z-b.z));
		float e=1/(ex*ex+ey*ey+ez*ez+1e-9f),d=sx*ex+sy*ey+sz*ez,wx=sx-ex*d*e,wy=sy-ey*d*e,wz=sz-ez*d*e,l=1/fsqrt_(wx*wx+wy*wy+wz*wz+1e-9f); wx*=l; wy*=l; wz*=l; l=fsqrt_(e); float ux=(ey*wz-ez*wy)*l,uy=(ez*wx-ex*wz)*l,uz=(ex*wy-ey*wx)*l;
		float r=kind==BALL?rb*fsqrt_(1.002f-(t*2-1)*(t*2-1)):t<.5f?ra+(rb-ra)*t*2:rb+(rc-rb)*(t*2-1),r2=r*flat,px=a.x*A+b.x*B+c.x*D,py=a.y*A+b.y*B+c.y*D,pz=a.z*A+b.z*B+c.z*D; const float* cc=ring_c[(k*3+rings+c0)&7],*ss=ring_s[(k*3+rings+c0)&7];
		float dep=m8*px+m9*py+m10*pz+m11; if (k==change+1&&have) { surface(surface_of(col),R_SOLID,F_EACH,0); field(run,n,have); Vtx* q=vp-n; run=vp; col=c1; tex[0]=cell_row(c1,0); tex[1]=cell_row(c1,1); for (int i=0;i<n;i++,vp++) { *vp=q[i]; *(u32*)&vp->s=tex[k&1^1][i*step]; } have=1; }
		if (!recording&&dep<r*1.2f*big+.25f) { if (have>1) { surface(surface_of(col),R_SOLID,F_EACH,0); field(run,n,have); } have=0; run=vp; continue; } float la=(wx*l0+wy*l1+wz*l2),lb=(ux*l0+uy*l1+uz*l2); u32 fog=geo?255:hazed(dep); const u32* tx=tex[k&1]; float rs_=r*S,rt=r2*S; wx*=rs_; wy*=rs_; wz*=rs_; ux*=rt; uy*=rt; uz*=rt; px*=S; py*=S; pz*=S;
		Vtx* v=vp; for (int i=0;i<n;i++,v++,cc+=step,ss+=step,tx+=step) { float x=*cc,y=*ss; s32 X=(s32)(px+wx*x+ux*y),Y=(s32)(py+wy*x+uy*y),Z=(s32)(pz+wz*x+uz*y),q=(s32)(la*x+lb*y+amb); ((u32*)v)[0]=(u32)X<<16|Y&0xffff; v->z=Z; ((u32*)v)[2]=*tx; if ((u32)q>63) q=q<0?0:63; ((u32*)v)[3]=lit[q]|fog; } vp=v; have++; }
	if (have>1) { surface(surface_of(col),R_SOLID,F_EACH,0); fog_one(0); field(run,n,have); } }
static void ball(float x,float y,float z,float rx,float ry,int rings,int c) { tube(v3(x,y-ry,z),v3(x,y,z),v3(x,y+ry,z),0,rx,0,1,BALL,rings,c,99,c,SIDE_X); }
static APART void box(float x0,float y0,float z0,float x1,float y1,float z1,int col) { if (full(20)) return; static const u8 s[5][4]={{0,2,1,3},{5,7,4,6},{4,6,0,2},{1,3,5,7},{2,6,3,7}}; static const signed char nn[5][3]={{0,0,-1},{0,0,1},{-1,0,0},{1,0,0},{0,1,0}}; surface(surface_of(col),R_SOLID,F_EACH,0); u32 fog=recording?255:hazed(depth((x0+x1)*.5f,(y0+y1)*.5f,(z0+z1)*.5f)); VERTS(vp,20,0);
	for (int k=0;k<5;k++) { int l=nn[k][0]*LL[0]+nn[k][1]*LL[1]+nn[k][2]*LL[2]+ambient; u32 c=lit[l<0?0:l>63?63:l]|fog; for (int i=0;i<4;i++) { int q=s[k][i]; put(vp++,q&1?x1:x0,q&2?y1:y0,q&4?z1:z0,cell(col,i>>1,i&1),c); } int a=k*4; TRI2(a,a+1,a+2,a+1,a+3,a+2); } }

/* ---- things that never bend are written down once, when the program starts, and later only placed. Their light is that of the scene ---- */
#define STILLS 24000
 static Gfx still_g[STILLS] ALIGN16; static Vtx still_v[STILLS] ALIGN16; static Gfx* sg=still_g; static Vtx* sv=still_v; static Vtx* keep_v; static Gfx* keep_g;
static void record(float scale) { keep_g=g; keep_v=vp; recording=1; forget(); at(&here); S_=scale; g=sg; surface(S_CELLS,R_SOLID,F_ONE,0); g=sg; vp=sv; }
#undef full
static Gfx* recorded(void) { surface(S_CELLS,R_SOLID,F_ONE,0); C(0xDF000000,0); Gfx* d=sg; sg=g; sv=vp; g=keep_g; vp=keep_v; recording=0; forget(); return d; }
static void still(const Gfx* d,const Pose* p,float scale) { base(); Mtx* t=newm(); posed(t,p,scale/eyescale,eyescale); surface(S_CELLS,R_SOLID,F_ONE,0); fog_one(M[8]*p->m[3]+M[9]*p->m[7]+M[10]*p->m[11]+M[11]); PUSH(t); CALL(d); POP(); }

/* ---- what throws a shadow: from a to b, r wide. It lies on the ground as a dark shape; the console has no shadows of its own ---- */
typedef struct { P3 a,b; float r,ground; } Shadow; static Shadow shadows_[160]; static int nshadow; static float (*bent)(float,float); /* a ground that isn't flat */ static float wall; /* a wall that shadows fall on, too: its z, or 0 */ static float ground;
static void cast(P3 a,P3 b,float r) { if (nshadow<160) shadows_[nshadow++]=(Shadow){world(a),world(b),r,ground}; }
static APART void shadows(void) { if (!nshadow) return; in_world(); surface(S_NONE,R_GLASS,F_NONE,0); for (int n=0;n<nshadow;n++) { if (full(4)) break; const Shadow* s=shadows_+n; P3 e[2]={s->a,s->b}; Vtx* v=vp; float dx=e[1].x-e[0].x+(e[1].y-e[0].y)*(-LX/LY),dz=e[1].z-e[0].z+(e[1].y-e[0].y)*(-LZ/LY),l=s->r/fsqrt_(dx*dx+dz*dz+1e-4f),wx=-dz*l,wz=dx*l,gx=dx*l,gz=dz*l;
		for (int i=0;i<2;i++) for (int j=0;j<2;j++) { float K=j?1:-1,E=i?1:-1,X=e[i].x+wx*K+gx*E,Z=e[i].z+wz*K+gz*E,h=e[i].y-s->ground; X-=h*(LX/LY); Z-=h*(LZ/LY); put(vp++,X,bent?bent(X,Z):s->ground+.05f,Z,0,0x00000078); } VERTS(v,4,0); TRI2(0,1,2,1,3,2); if (!wall||full(4)) continue; float t0=(wall-e[0].z)/LZ,t1=(wall-e[1].z)/LZ,y0=e[0].y+LY*t0,y1=e[1].y+LY*t1,x0=e[0].x+LX*t0,x1=e[1].x+LX*t1; if (y0>y1) { float q=y0; y0=y1; y1=q; q=x0; x0=x1; x1=q; } y1+=s->r*.7f; y0-=s->r*.7f; if (y1<=s->ground) continue; if (y0<s->ground) y0=s->ground; v=vp; put(vp++,x0-s->r,y0,wall,0,0x00000078); put(vp++,x0+s->r,y0,wall,0,0x00000078); put(vp++,x1-s->r*.7f,y1,wall,0,0x00000078); put(vp++,x1+s->r*.7f,y1,wall,0,0x00000078); VERTS(v,4,0); TRI2(0,1,2,1,3,2); } }

/* the whole screen, one colour above and one below */
static void behind(u32 a,u32 b) { in_eye(); surface(S_NONE,R_SOLID,F_NONE,0); const float z=245,x=z*325/zoom,y=z*245/zoom; put(vp,-x,y,z,0,a); put(vp+1,x,y,z,0,a); put(vp+2,-x,-y,z,0,b); put(vp+3,x,-y,z,0,b); VERTS(vp,4,0); TRI2(0,1,2,1,3,2); vp+=4; }
/* ---- models ---- */
/* between later() and now(): eyeballs, whiskers and small colours of all things wait, so that their pictures are loaded once for all and not once for each */
static struct { const Gfx* d; const Mtx* m; float far; u8 kind; } wait_[260]; static int nwait,waits; static void later(void) { waits=1; nwait=0; }
static void now(void) { waits=0; static const u8 s[3]={S_WHITE,S_WOUND,S_CELLS}; for (int k=0;k<3;k++) for (int i=0;i<nwait;i++) if (wait_[i].kind==k) { surface(s[k],R_SOLID,F_ONE,1); fog_one(wait_[i].far); PUSH(wait_[i].m); CALL(wait_[i].d); POP(); } }
static void groups(const Part* p,int sk,const Mtx* m,float d) { static const u8 s[7]={S_FUR,S_IRIS,S_GRID,S_WHITE,S_WOUND,S_CELLS,S_CAR}; int in=0; const Group* q=p->g; for (int i=p->n;i--;q++) { int k=q->kind; if (waits&&k>=3&&k<=5&&nwait<260) { wait_[nwait].d=q->d; wait_[nwait].m=m; wait_[nwait].far=d; wait_[nwait++].kind=k-3; continue; } surface(k==0?S_FUR+sk:k==1?S_IRIS+(sk==7?3:sk==1?1:sk&3):s[k],R_SOLID,F_ONE,1); if (!in) { in=1; fog_one(d); PUSH(m); } CALL(q->d); } if (in) POP(); }
static APART void model(const Part* p,const Pose* o,int sk) { const float* m=o->m; float d=sight(m[3],m[7],m[11],p->reach*fsqrt_(m[0]*m[0]+m[4]*m[4]+m[8]*m[8])); if (d<0||g+80>list+ORDERS) return; if (!is_lights) lamps(); base(); Mtx* t=newm(); posed(t,o,p->scale/eyescale,eyescale); groups(p,sk,t,d); }

/* ---- see-through things, right in front of the eye ---- */
static u32 argb(u32 c) { return c<<8|c>>24; } /* the scenes write colours as the Dreamcast does: how much, red, green, blue */
static int sheet_w=64,sheet_h=64; static void see(int s,int rm,int w,int h) { in_eye(); surface(s,rm,F_NONE,0); sheet_w=w; sheet_h=h; }
static void card3(float x,float y,float z,float w,float h,float u0,float v0,float u1,float v1,u32 a,u32 b) { float pz=M[8]*x+M[9]*y+M[10]*z+M[11]; if (pz<.45f) return; float px=M[0]*x+M[1]*y+M[2]*z+M[3]; if ((fabsf_(px)-w)*zoom>pz*320) return; float py=M[4]*x+M[5]*y+M[6]*z+M[7]; if ((fabsf_(py)-h)*zoom>pz*240||full(4)) return; a=argb(a); b=argb(b); float S=S_; s32 X=(s32)(px*S),Y=(s32)(py*S),W=(s32)(w*S),H=(s32)(h*S); u32 Z=(u32)(s32)(pz*S)<<16; int sw=sheet_w*32,sh=sheet_h*32; s32 U0=(s32)(u0*sw)-16,U1=(s32)(u1*sw)-16,V0=(s32)(v0*sh)-16&0xffff,V1=(s32)(v1*sh)-16&0xffff; u32* q=(u32*)vp;
	u32 L=(u32)(X-W)<<16,R=(u32)(X+W)<<16,A=Y+H&0xffff,B=Y-H&0xffff; q[0]=L|A; q[1]=Z; q[2]=(u32)U0<<16|V0; q[3]=a; q[4]=R|A; q[5]=Z; q[6]=(u32)U1<<16|V0; q[7]=a; q[8]=L|B; q[9]=Z; q[10]=(u32)U0<<16|V1; q[11]=b; q[12]=R|B; q[13]=Z; q[14]=(u32)U1<<16|V1; q[15]=b; VERTS(vp,4,0); TRI2(0,1,2,1,3,2); vp+=4; }
static void ray(P3 a,P3 b,float ra,float rb,u32 c0,u32 c1) { P3 p=to_eye(a.x,a.y,a.z),q=to_eye(b.x,b.y,b.z); if (p.z<.45f||q.z<.45f||full(4)) return; float dx=q.x/q.z-p.x/p.z,dy=q.y/q.z-p.y/p.z,l=1/fsqrt_(dx*dx+dy*dy+1e-6f); dx*=l; dy*=l; c0=argb(c0); c1=argb(c1); put(vp,p.x-dy*ra,p.y+dx*ra,p.z,st(0,.5f,64,64),c0); put(vp+1,p.x+dy*ra,p.y-dx*ra,p.z,st(1,.5f,64,64),c0); put(vp+2,q.x-dy*rb,q.y+dx*rb,q.z,st(0,.5f,64,64),c1); put(vp+3,q.x+dy*rb,q.y-dx*rb,q.z,st(1,.5f,64,64),c1); VERTS(vp,4,0); TRI2(0,1,2,1,3,2); vp+=4; }

/* ---- flat on the screen, in points of 320 by 240 ---- */
static void flat_mode(void) { SYNC(); C(0xEF000000u|6u<<9|3u<<6|3u<<4,0x00504240u); is_mode=is_key=-1; }
static void rectangle(int x0,int y0,int x1,int y1,u32 c) { flat_mode(); { static const Gfx k=COMB(ZERO,ZERO,ZERO,PRIM,7,7,7,PRIM,ZERO,ZERO,ZERO,PRIM,7,7,7,PRIM); *g++=k; is_look=is_key=-1; } C(0xFA000000,c); is_s=is_key=-1; C(0xF6000000|(x1*4)<<12|y1*4,(x0*4)<<12|y0*4); }
static void letters(int thin) { flat_mode(); { static const Gfx k=COMB(ZERO,ZERO,ZERO,PRIM,T0,7,PRIM,7,ZERO,ZERO,ZERO,PRIM,T0,7,PRIM,7); *g++=k; is_look=is_key=-1; } CALL(thin?t_thin:t_font); is_s=thin?S_THIN:S_FONT; is_key=-1; }
/* one letter: 7 by 10 points of the picture, "size" points of the screen for each, in quarters */
static void letter(int x4,int y4,int size4,int c) { int k=c-32; if (k<=0||k>95) return; C(0xE4000000|(x4+size4*7)<<12|(y4+size4*10),x4<<12|y4); C(0xE1000000,((k&15)*8*32)<<16|(k>>4)*10*32); C(0xF1000000,(4096/size4)<<16|(4096/size4)); }
/* step: from one letter to the next, in quarter points */
static void text(int x,int y,int size4,int step4,u32 c,const char* t) { C(0xE7000000,0); C(0xFA000000,c); for (x*=4;*t;t++,x+=step4) letter(x,y*4,size4,*t); }
static void middle(int y,int size4,int step4,u32 c,const char* t) { int n=0; while (t[n]) n++; int x=160-n*step4/8; text(x+1,y+1,size4,step4,0x000000A0,t); text(x,y,size4,step4,c,t); }
static char* num(char* p,int v,int w) { p+=w; char* e=p; *p=0; do { *--p='0'+v%10; v/=10; w--; } while (v&&w>0); while (w-->0) *--p=' '; return e; }

/* ---- a picture ---- */
static s16 vport[8] ALIGN16={640,480,511,0,640,480,511,0}; static u32 c0,busy,last_pic; static void music_step(void);
volatile struct { char mark[8]; u32 v[40]; } stat ALIGN16={"HARDSTAT"};
static void begin(void) { MARK(0); c0=count(); g=list; mp=mt; vp=dv; forget(); C(0xDB060000,0); SYNC(); C(0xFF10013F,(u32)zb); C(0xFE000000,(u32)zb); C(0xEF300000,0); C(0xED000000,(320*4)<<12|240*4); C(0xF7000000,0xFFFCFFFC); C(0xF6000000|(319*4)<<12|239*4,0); SYNC(); C(0xFF10013F,(u32)fb[fbn]); C(0xF7000000,0x00010001); C(0xF6000000|(319*4)<<12|239*4,0); SYNC(); C(0xDC080008,(u32)vport); C(0xDB0E0000,0x19); C(0xD7000002u,0xFFFFFFFFu); C(0xD9000000,0x200005); C(0xDB040004,2); }
static void end(int part) { SYNC(); C(0xE9000000,0); C(0xDF000000,0); MARK(11); flush(list,(u8*)g-(u8*)list); flush(mt,(u8*)mp-(u8*)mt); flush(dv,(u8*)vp-(u8*)dv); busy=(count()-c0)/811; MARK(15);
	if (part>=0) { volatile u32* s=stat.v+part*8; if (busy>s[0]) s[0]=busy; s[1]+=busy; s[2]++; u32 a=g-list,b=vp-dv,m=mp-mt; if (a>s[3]) s[3]=a; if (b>s[4]) s[4]=b; if (m>s[5]) s[5]=m; if (nshadow>s[6]) s[6]=nshadow; s[7]=sv-still_v; }
	music_step(); MARK(12); task(1,gf_data,0x800,list,(u8*)g-(u8*)list); await(M_SP); MARK(13); await(M_DP); MARK(14); vi_next=PHYS(fb[fbn]); fbn=(fbn+1)%3; while (vtick==last_pic) await(M_VI); MARK(7); last_pic=vtick; flush(&stat,sizeof stat); }
