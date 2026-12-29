/* ---- the view ---- */
static float M[12]; /* turn and place of the camera */
static float zoom=560,edge[4]; /* how many points of the screen one step to the side is at depth 1 */
static float VP[12]; /* the same with the size of the screen in it: x and y times depth, depth */
static APART void view(float cx,float cy,float cz,float yaw,float pitch,float roll) { float s=fsin(yaw),c=fcos(yaw),sp=fsin(pitch),cp=fcos(pitch),R=fsin(roll),C=fcos(roll);
	float a[3]={c,0,-s},b[3]={s*sp,cp,c*sp}; for (int i=0;i<3;i++) { M[i]=a[i]*C+b[i]*R; M[4+i]=b[i]*C-a[i]*R; } M[8]=s*cp; M[9]=-sp; M[10]=c*cp;
	for (int i=0;i<12;i+=4) M[i+3]=-(M[i]*cx+M[i+1]*cy+M[i+2]*cz);
	for (int i=0;i<4;i++) { VP[i]=M[i]*zoom+M[8+i]*320; VP[4+i]=M[8+i]*240-M[4+i]*zoom; VP[8+i]=M[8+i]; }
	float a1=1/fsqrt_(zoom*zoom+320*320),b1=1/fsqrt_(zoom*zoom+240*240); edge[0]=zoom*a1; edge[1]=320*a1; edge[2]=zoom*b1; edge[3]=240*b1; }
#define FTRV(x,y,z,w) __asm__ volatile("ftrv xmtrx,fv4":"+f"(x),"+f"(y),"+f"(z),"+f"(w))
#define PREF(q) __asm__ volatile("pref @%0"::"r"(q):"memory")
static vu32* sq2(void) { vu32* q=sq; sq=(vu32*)(0xE0000000|(((u32)sq+32)&0x3f)); return q; } /* the two store queues take turns */
static void xmtrx(const float* p) { __asm__ volatile("frchg\n fmov.s @%0+,fr0\n fmov.s @%0+,fr1\n fmov.s @%0+,fr2\n fmov.s @%0+,fr3\n fmov.s @%0+,fr4\n fmov.s @%0+,fr5\n fmov.s @%0+,fr6\n fmov.s @%0+,fr7\n fmov.s @%0+,fr8\n fmov.s @%0+,fr9\n fmov.s @%0+,fr10\n fmov.s @%0+,fr11\n fmov.s @%0+,fr12\n fmov.s @%0+,fr13\n fmov.s @%0+,fr14\n fmov.s @%0+,fr15\n frchg\n":"+r"(p)::"memory"); }
static u32 shorts(float u,float v) { W a,b; a.f[0]=u; b.f[0]=v; return (a.u[0]&0xffff0000)|b.u[0]>>16; } /* two short floats: saves memory in the console's list of points */

/* ---- light: a color for each of 64 steps from shade to sun, every scene has its own ---- */
static float LX=.48f,LY=.72f,LZ=-.5f; /* where the light comes from */
static u32 lit[64];
static void lights(float r0,float g0,float b0,float r1,float g1,float b1) { for (int i=0;i<64;i++) { float l=i/63.f; int r=(r0+(r1-r0)*l)*255,g=(g0+(g1-g0)*l)*255,b=(b0+(b1-b0)*l)*255; lit[i]=0xff000000|r<<16|g<<8|b; } }

/* ---- poses: three rows of turned x, y, z and the place ---- */
typedef struct { float m[12]; } Pose;
typedef struct { float x,y,z; } P3;
static Pose placed(float x,float y,float z,float turn,float size) { float s=fsin(turn)*size,c=fcos(turn)*size; Pose p={{c,0,s,x, 0,size,0,y, -s,0,c,z}}; return p; }
/* a part that turns around its own point: around z, then x, then y */
static APART void turned(Pose* o,const Pose* p,float x,float y,float z,float rx,float ry,float rz,float size) { float s=fsin(rx),c=fcos(rx),S=fsin(ry),C=fcos(ry),t=fsin(rz),k=fcos(rz); float a[9]={C,S*s,S*c, 0,c,-s, -S,C*s,C*c},q[9]; for (int i=0;i<9;i+=3) { q[i]=(a[i]*k+a[i+1]*t)*size; q[i+1]=(a[i+1]*k-a[i]*t)*size; q[i+2]=a[i+2]*size; }
	Pose r; for (int i=0;i<12;i+=4) { const float* m=p->m+i; for (int e=0;e<3;e++) r.m[i+e]=m[0]*q[e]+m[1]*q[3+e]+m[2]*q[6+e]; r.m[i+3]=m[0]*x+m[1]*y+m[2]*z+m[3]; } *o=r; }
static float LP[12],LL[3]; static const Pose* now_at; static float ambient=24;
static APART void at(const Pose* p) { now_at=p; const float* q=p->m; for (int i=0;i<3;i++) { const float* v=VP+i*4; for (int k=0;k<4;k++) LP[i*4+k]=v[0]*q[k]+v[1]*q[4+k]+v[2]*q[8+k]+(k==3?v[3]:0); } float l=36/fsqrt_(q[0]*q[0]+q[4]*q[4]+q[8]*q[8]); for (int k=0;k<3;k++) LL[k]=(q[k]*LX+q[4+k]*LY+q[8+k]*LZ)*l; }
static void usexf(void) { float m[16]; for (int k=0;k<4;k++) { for (int i=0;i<3;i++) m[k*4+i]=LP[i*4+k]; m[k*4+3]=0; } xmtrx(m); }
static P3 world(P3 a) { const float* m=now_at->m; P3 r={m[0]*a.x+m[1]*a.y+m[2]*a.z+m[3],m[4]*a.x+m[5]*a.y+m[6]*a.z+m[7],m[8]*a.x+m[9]*a.y+m[10]*a.z+m[11]}; return r; }
/* can a ball at this place be seen */
static int seen(float x,float y,float z,float r) { float d=M[8]*x+M[9]*y+M[10]*z+M[11],s=fabsf_(M[0]*x+M[1]*y+M[2]*z+M[3]),h=fabsf_(M[4]*x+M[5]*y+M[6]*z+M[7]); return d>-r+.3f&&s*edge[0]-d*edge[1]<r&&h*edge[2]-d*edge[3]<r; }

typedef struct { float x,y,iz; u32 c,uv; } RP;
static inline RP moved(float X,float Y,float Z) { register float x __asm__("fr4")=X; register float y __asm__("fr5")=Y; register float z __asm__("fr6")=Z; register float w __asm__("fr7")=1; FTRV(x,y,z,w); RP p; float iz=z>.2f?1/z:-1; p.x=x*iz; p.y=y*iz; p.iz=iz; return p; }
/* MAME passes over the bit for packed texture places and takes two whole numbers, so the arcade boards get the second one too */
#ifdef BOARD
#define SECOND(o,uv) o[5]=(uv)<<16
#else
#define SECOND(o,uv) (void)0
#endif
static inline void give(const RP* p,int end) { vu32* w=sq2(); volatile float* f=(volatile float*)w; w[0]=end?0xF0000000:0xE0000000; f[1]=p->x; f[2]=p->y; f[3]=p->iz; w[4]=p->uv; SECOND(w,p->uv); w[6]=p->c; PREF(w); }
static u32 fogged=2u<<22; /* 0: into the haze, 2: never */
/* haze from near to far in one color: the console's own table, by depth */
static void haze(float from,float to,u32 color) { P(0xB0)=color; int e=0; float f=to; while (f>=2) { f*=.5f; e++; } P(0xB8)=((int)(f*128)<<8)|e; P(0xBC)=0xffffffff; P(0xC0)=0; for (int i=0;i<128;i++) { int a[2]; for (int k=0;k<2;k++) { int j=i+k; float d=to/((float)(1<<(j>>4))*(16+(j&15))/16.f),t=(d-from)/(to-from); a[k]=t<0?0:t>1?255:(int)(t*255); } P(0x200+i*4)=a[0]<<8|a[1]; } fogged=0; }
static void solid(u32 tcw,int us,int vs,int shadowed) { vu32* h=sq2(); h[0]=0x8000000B|(shadowed?0x80:0); h[1]=6u<<29; h[2]=1u<<29|fogged|1<<13|1<<6|us<<3|vs; h[3]=tcw; PREF(h); }
/* a strip of n pairs; pairs that are too close are left out */
static void band(const RP* a,const RP* b,int n,int step) { int run=0; for (int i=0;i<n;i+=step) { int ok=a[i].iz>0&&b[i].iz>0; if (!ok) { run=0; continue; } int next=i+step<n&&a[i+step].iz>0&&b[i+step].iz>0; if (!run&&!next) continue; give(b+i,0); give(a+i,!next); npts+=2; if (run) npoly+=2; run++; } }

/* ---- clay: bent tubes and balls, a bit lumpy as if made by hand. Every ring gets a matrix of its own that also calculates the light ---- */
/* the color picture of a cat and everything around it: fur, eye, the net of the microphone, and 32 cells of one color each */
enum { EYE,PINK,TOOTH,DARK,MOUTH,LIP,TONGUE,GOLD,STRING,FLESH,WINE,NECK,METAL,BLACK,GUM,BONE,WOOD,VELVET,NIGHT,BILE,BRUISE,WHITE,RED,SKIN,WOUND,WOUNDG,COLORS,FUR=64 };
static const u8 clay[COLORS][3]={{240,184,172},{224,112,140},{234,223,190},{58,20,32},{34,6,15},{176,74,92},{216,90,120},{255,208,64},{236,236,244},{224,168,144},{140,18,42},{58,32,22},{208,208,216},{34,30,40},{176,58,84},{240,228,200},{150,96,54},{170,20,50},{30,14,40},{200,208,72},{100,60,130},{255,255,255},{220,40,50},{184,120,136},{232,232,240},{255,208,64}};
static const u8 furs[8][3][3]={{{185,128,63},{110,68,32},{232,184,120}},{{138,132,148},{74,70,86},{196,192,204}},{{230,220,203},{176,164,140},{255,255,255}},{{92,76,90},{40,26,38},{140,120,140}},{{208,138,88},{138,74,36},{240,180,136}},{{168,154,128},{110,98,76},{212,200,176}},{{126,110,132},{70,54,76},{170,154,176}},{{185,128,63},{110,68,32},{232,184,120}}};
#ifdef STAT /* where the time goes */
static struct { char name[8]; u32 pad[2],t[12]; } prof __attribute__((aligned(32)))={"DCPROF##"}; static u32 mark_;
#define MARK(k) { u32 now=0xffffffffu-R(0xFFD8000C); prof.t[k]=now-mark_; mark_=now; }
#else
#define MARK(k)
#endif
static u32 skin; /* which of the pictures */
static u32 cell(int c,float u,float v) { if (c==FUR) return shorts(.008f+.484f*u,.008f+.484f*v); return shorts(((c&7)+.06f+.88f*u)*.125f,.5f+((c>>3)+.06f+.88f*v)*.125f); }
#define RING 9
static float ring_c[8][RING],ring_s[8][RING]; static RP rp[2][RING];
static void clay_start(void) { for (int k=0;k<8;k++) for (int i=0;i<RING;i++) { float r=1+(hash(i&7,k+40)-.5f)*.13f; ring_c[k][i]=fcos(i/8.f)*r; ring_s[k][i]=fsin(i/8.f)*r; } }
typedef struct { float x,y,z; u32 uv; float nx,ny,nz,one; } MV;
static P3 lo; static float ls=1; /* place and size inside the pose */
static int fine=1; /* every point of a ring, or every second */
enum { PLAIN,BALL }; enum { SIDE_X,SIDE_Z,SIDE_Y };
/* a tube from a over b to c. The color changes at ring "change" */
static APART void tube(P3 a,P3 b,P3 c,float ra,float rb,float rc,float flat,int kind,int rings,int c0,int change,int c1,int side) { int now=0,good=0,step=fine?1:2; float inv=1.f/(rings-1); float sx=side==SIDE_X,sy=side==SIDE_Y,sz=side==SIDE_Z; if (!fine&&rings>4) rings=(rings+1)/2,change=(change+1)/2,inv=1.f/(rings-1);
	a.x=a.x*ls+lo.x; a.y=a.y*ls+lo.y; a.z=a.z*ls+lo.z; b.x=b.x*ls+lo.x; b.y=b.y*ls+lo.y; b.z=b.z*ls+lo.z; c.x=c.x*ls+lo.x; c.y=c.y*ls+lo.y; c.z=c.z*ls+lo.z; ra*=ls; rb*=ls; rc*=ls;
	for (int k=0;k<rings;k++) { float t=k*inv,o=1-t,A=o*o,B=2*o*t,C=t*t; float ex=2*(o*(b.x-a.x)+t*(c.x-b.x)),ey=2*(o*(b.y-a.y)+t*(c.y-b.y)),ez=2*(o*(b.z-a.z)+t*(c.z-b.z));
		float e=1/(ex*ex+ey*ey+ez*ez+1e-9f),d=sx*ex+sy*ey+sz*ez,wx=sx-ex*d*e,wy=sy-ey*d*e,wz=sz-ez*d*e,l=1/fsqrt_(wx*wx+wy*wy+wz*wz+1e-9f); wx*=l; wy*=l; wz*=l; l=fsqrt_(e); float ux=(ey*wz-ez*wy)*l,uy=(ez*wx-ex*wz)*l,uz=(ex*wy-ey*wx)*l;
		float r=kind==BALL?rb*fsqrt_(1.002f-(t*2-1)*(t*2-1)):t<.5f?ra+(rb-ra)*t*2:rb+(rc-rb)*(t*2-1),r2=r*flat,px=a.x*A+b.x*B+c.x*C,py=a.y*A+b.y*B+c.y*C,pz=a.z*A+b.z*B+c.z*C; int f=(k*3+rings+c0)&7; const float* cc=ring_c[f],*ss=ring_s[f]; float v0=(k&1)?.9f:.1f; int col=k<=change?c0:c1;
		float m[16]; for (int i=0;i<3;i++) { const float* v=LP+i*4; m[i]=(v[0]*wx+v[1]*wy+v[2]*wz)*r; m[4+i]=(v[0]*ux+v[1]*uy+v[2]*uz)*r2; m[8+i]=0; m[12+i]=v[0]*px+v[1]*py+v[2]*pz+v[3]; }
		if (m[14]<r*1.2f*fsqrt_(LP[8]*LP[8]+LP[9]*LP[9]+LP[10]*LP[10])+.25f) { good=0; continue; } m[3]=wx*LL[0]+wy*LL[1]+wz*LL[2]; m[7]=ux*LL[0]+uy*LL[1]+uz*LL[2]; m[11]=0; m[15]=ambient; xmtrx(m);
		RP* q=rp[now]; for (int i=0;i<RING;i+=step) { register float x __asm__("fr4")=cc[i]; register float y __asm__("fr5")=ss[i]; register float z __asm__("fr6")=0; register float w __asm__("fr7")=1; FTRV(x,y,z,w); float iz=1/z; q[i].x=x*iz; q[i].y=y*iz; q[i].iz=iz; int s=(int)w; q[i].c=lit[s<0?0:s>63?63:s]; }
		if (good) { RP* p=rp[now^1]; for (int i=0;i<RING;i+=step) { float u=fabsf_(i-4.f)*.25f; q[i].uv=cell(col,u,v0); p[i].uv=cell(col,u,1-v0); } band(p,q,RING,step); }
		good=1; now^=1; } }
static P3 v3(float x,float y,float z) { P3 p={x,y,z}; return p; }
static void ball(float x,float y,float z,float rx,float ry,int rings,int c) { tube(v3(x,y-ry,z),v3(x,y,z),v3(x,y+ry,z),0,rx,0,1,BALL,rings,c,99,c,SIDE_X); }
static void clayhead(void) { solid(skin,5,5,0); }
/* a box with flat sides in one color, or with a picture over every side when color is below 0 */
static void box(float x0,float y0,float z0,float x1,float y1,float z1,int col) { usexf(); static const u8 s[5][4]={{0,2,1,3},{5,7,4,6},{4,6,0,2},{1,3,5,7},{2,6,3,7}}; static const signed char n[5][3]={{0,0,-1},{0,0,1},{-1,0,0},{1,0,0},{0,1,0}}; RP p[8]; for (int i=0;i<8;i++) { p[i]=moved(i&1?x1:x0,i&2?y1:y0,i&4?z1:z0); if (p[i].iz<0) return; }
	for (int k=0;k<5;k++) { int l=n[k][0]*LL[0]+n[k][1]*LL[1]+n[k][2]*LL[2]+ambient; u32 c=lit[l<0?0:l>63?63:l]; for (int i=0;i<4;i++) { RP* q=p+s[k][i]; q->c=c; q->uv=col<0?shorts(i>>1,i&1?0:1):cell(col,i>>1,i&1); give(q,i==3); } npoly+=2; npts+=4; } }

/* ---- what throws a shadow: from a to b, r wide. Kept until the list for shadows is open ---- */
typedef struct { P3 a,b; float r,ground; } Shadow; static Shadow shadows_[160]; static int nshadow; static float ground;
static void cast(P3 a,P3 b,float r) { if (nshadow<160) shadows_[nshadow++]=(Shadow){world(a),world(b),r,ground-.05f}; }
static void tri3(const float* a,const float* b,const float* c) { vu32* w=sq2(); volatile float* f=(volatile float*)w; w[0]=0xF0000000; f[1]=a[0]; f[2]=a[1]; f[3]=a[2]; f[4]=b[0]; f[5]=b[1]; f[6]=b[2]; f[7]=c[0]; PREF(w); w=sq2(); f=(volatile float*)w; f[0]=c[1]; f[1]=c[2]; w[2]=w[3]=w[4]=w[5]=w[6]=w[7]=0; PREF(w); }
/* each shadow is a closed solid from the limb down to the ground, along the light: 12 triangles */
static APART void shadows(void) { static const u8 t[36]={0,1,2,1,3,2, 4,6,5,5,6,7, 0,4,1,1,4,5, 2,3,6,3,7,6, 0,2,4,2,6,4, 1,5,3,3,5,7}; Pose w=placed(0,0,0,0,1); at(&w); usexf();
	for (int n=0;n<nshadow;n++) { const Shadow* s=shadows_+n; P3 e[2]={s->a,s->b}; float p[8][3],q[8][3]; float dx=e[1].x-e[0].x+(e[1].y-e[0].y)*(-LX/LY),dz=e[1].z-e[0].z+(e[1].y-e[0].y)*(-LZ/LY),l=s->r/fsqrt_(dx*dx+dz*dz+1e-4f),wx=-dz*l,wz=dx*l,gx=dx*l,gz=dz*l; int bad=0;
		for (int i=0;i<2;i++) for (int j=0;j<2;j++) { float S=j?1:-1,E=i?1:-1,X=e[i].x+wx*S+gx*E,Z=e[i].z+wz*S+gz*E,h=e[i].y-s->ground; float* o=p[i*2+j]; o[0]=X; o[1]=e[i].y; o[2]=Z; o=p[4+i*2+j]; o[0]=X-h*(LX/LY); o[1]=s->ground; o[2]=Z-h*(LZ/LY); }
		for (int i=0;i<8;i++) { RP r=moved(p[i][0],p[i][1],p[i][2]); if (r.iz<0) { bad=1; break; } q[i][0]=r.x; q[i][1]=r.y; q[i][2]=r.iz; }
		if (bad) continue; for (int i=0;i<12;i++) { if (i==0||i==11) { vu32* h=sq2(); h[0]=i?0x81000040:0x81000000; h[1]=i?1u<<29:0; h[2]=h[3]=0; PREF(h); } tri3(q[t[i*3]],q[t[i*3+1]],q[t[i*3+2]]); } } }

/* ---- models from lists (model.py, or tubes that were written down): one matrix for the places, the light with one more instruction for each corner ---- */
typedef struct { const MV* v; const u8* s; int n; float at[3]; } Part;
static APART void model(const Part* p,const Pose* o,u32 tcw,int size,int shadowed) { at(o); usexf(); float near=LP[11]; if (near<-3) return; const MV* v=p->v; const u8* s=p->s; solid(tcw,size,size,shadowed);
	register float a __asm__("fr8")=LL[0],b __asm__("fr9")=LL[1],c __asm__("fr10")=LL[2],d __asm__("fr11")=ambient;
	for (int k=p->n;k;k--) { int n=*s++; const MV* e=v+n; if (near<6) { int bad=0; for (const MV* t=v;t<e;t++) if (LP[8]*t->x+LP[9]*t->y+LP[10]*t->z+near<.3f) bad=1; if (bad) { v=e; continue; } } npoly+=n-2; npts+=n;
		for (;v<e;v++) { __asm__ volatile("pref @%0"::"r"(v+2)); register float x __asm__("fr4")=v->x; register float y __asm__("fr5")=v->y; register float z __asm__("fr6")=v->z; register float w __asm__("fr7")=1; FTRV(x,y,z,w); float iz=1/z,X=x*iz,Y=y*iz; vu32* o=sq2(); volatile float* f=(volatile float*)o; o[0]=v==e-1?0xF0000000:0xE0000000; f[1]=X; f[2]=Y; f[3]=iz; o[4]=v->uv; SECOND(o,v->uv);
			x=v->nx; y=v->ny; z=v->nz; w=1; __asm__ volatile("fipr fv8,fv4":"+f"(w):"f"(x),"f"(y),"f"(z),"f"(a),"f"(b),"f"(c),"f"(d)); int i=(int)w; o[6]=lit[i<0?0:i>63?63:i]; PREF(o); } } }

/* ---- pictures that always look at the camera, for the lists of holes and glass ---- */
static int spot(float x,float y,float z,float* X,float* Y,float* iz) { float d=VP[8]*x+VP[9]*y+VP[10]*z+VP[11]; if (d<.4f) return 0; *iz=1/d; *X=(VP[0]*x+VP[1]*y+VP[2]*z+VP[3])**iz; *Y=(VP[4]*x+VP[5]*y+VP[6]*z+VP[7])**iz; return 1; }
static void card3(float x,float y,float z,float w,float h,float u0,float v0,float u1,float v1,u32 a,u32 b) { float X,Y,iz; if (!spot(x,y,z,&X,&Y,&iz)) return; w*=zoom*iz; h*=zoom*iz; if (X+w<0||X-w>640||Y+h<0||Y-h>480) return; quad(X-w,Y-h,2*w,2*h,iz,u0,v0,u1,v1,a,b); npts+=4; }
/* a ray of light from one place to another */
static void ray(P3 a,P3 b,float ra,float rb,u32 c0,u32 c1) { float X,Y,i,U,V,j; if (!spot(a.x,a.y,a.z,&X,&Y,&i)||!spot(b.x,b.y,b.z,&U,&V,&j)) return; float dx=U-X,dy=V-Y,l=1/fsqrt_(dx*dx+dy*dy+1); dx*=l*zoom; dy*=l*zoom; ra*=i; rb*=j; vtx(X-dy*ra,Y+dx*ra,i,0,.5f,c0,0); vtx(X+dy*ra,Y-dx*ra,i,1,.5f,c0,0); vtx(U-dy*rb,V+dx*rb,j,0,.5f,c1,0); vtx(U+dy*rb,V-dx*rb,j,1,.5f,c1,1); npoly+=2; npts+=4; }
static APART void text(float x,float y,float s,u32 c,const char* t) { for (;*t;t++,x+=7*s) { int g=*t-32; if (g<=0||g>95) continue; float u=(g&7)/16.f+(g>>6)*.5f,v=(g>>3&7)/8.f; quad(x,y,7*s,12*s,90,u,v,u+7/128.f,v+12/128.f,c,c); } }
static char* num(char* p,int v,int w) { p+=w; char* e=p; *p=0; do { *--p='0'+v%10; v/=10; w--; } while (v&&w>0); while (w-->0) *--p=' '; return e; }
