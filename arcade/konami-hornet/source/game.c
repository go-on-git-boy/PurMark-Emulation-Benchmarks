/* The game of our PC 3D benchmark for Konami's Hornet board: a signal processor turns, lights and cuts whatever is in the ROM with models and hands the triangles to a 3dfx Voodoo chip; all models and pictures are made by host.h with this same file. The main processor has no broken numbers: here they are whole ones with the point in the middle (fixed.h). Four scenes that always play the same, laid out in 640 by 480 points. The rules of the scenes use whole numbers only */
#include "g.h"
#include "keys.h"
#ifdef HOST
#include "font.h"
#include <math.h>
#endif
#if defined(HOST) || !defined(PART)
#undef PART
#define PART -1
#endif
#define VERSION 1
#define WAVES 64
#ifndef EXPECT
#define EXPECT 0xC76EED17u
#endif
#define STEPS 300
#define RATE 30
#define FULL 292 /* 58.4 pictures a second, two for each step */
#ifndef HOST
extern "C" void* memset(void* d,int c,__SIZE_TYPE__ n) { u8* p=(u8*)d; while (n--) *p++=c; return d; }
extern "C" void* memcpy(void* d,const void* s,__SIZE_TYPE__ n) { u8* p=(u8*)d; const u8* q=(const u8*)s; while (n--) *p++=*q++; return d; }
#endif
/* ---- numbers */
#ifdef HOST
static s16 SINE[1024]; static float fs[1024];
static float fsn(float a) { return fs[(s32)floorf(a*F(1024.))&1023]; }
#else
#define SINE ((const s16*)(DATA+AT_SINE12))
#define fs ((const Fx*)(DATA+AT_SINE))
static inline Fx fsn(Fx a) { return fs[a.v>>6&1023]; }
#endif
#define sn(a) (SINE[(a)&1023])
#define cs(a) (SINE[((a)+256)&1023])
static float fcs(float a) { return fsn(a+F(.25)); }
static u32 rs; static u32 rnd(void) { rs=rs*1664525+1013904223; return rs>>16&0x7FFF; }
static u32 hash(s32 x,s32 y) { u32 h=(u32)x*374761393u+(u32)y*668265263u; h=(h^(h>>13))*1274126177u; return (h^(h>>16))&255; }
/* soft chance: 0 to 255, repeats after m squares of 1<<k points */
static s32 noise(s32 x,s32 y,s32 k,s32 m) { s32 i=x>>k,j=y>>k,n=1<<k,a=((x&(n-1))<<8)>>k,b=((y&(n-1))<<8)>>k,p,q; a=a*a*(768-2*a)>>16; b=b*b*(768-2*b)>>16; m--; p=hash(i&m,j&m)*(256-a)+hash((i+1)&m,j&m)*a; q=hash(i&m,(j+1)&m)*(256-a)+hash((i+1)&m,(j+1)&m)*a; return ((p>>8)*(256-b)+(q>>8)*b)>>8; }
#define RGB(r,g,b) ((u32)(r)|(u32)(g)<<8|(u32)(b)<<16|0xFF000000u)
static s32 cut(s32 v,s32 a,s32 b) { return v<a?a:v>b?b:v; }

/* ---- pictures, made at the start */
enum { T_GROUND,T_ROAD,T_WALL,T_PLATE,T_TREE,T_SKY,T_SKIN,T_WATER,T_SMOKE,T_SIGNS,T_HOUSE };
#ifdef HOST
static u32 pic[256*256];
#define send(id,kind) host_picture(id,pic)
#define EACH for (y=0;y<256;++y) for (x=0;x<256;++x)
#define P pic[y*256+x]
static u32 mix(u32 a,u32 b,s32 k) { s32 i; u32 r=0; for (i=0;i<32;i+=8) { s32 p=a>>i&255,q=b>>i&255; r|=(u32)cut(p+((q-p)*k>>8),0,255)<<i; } return r; }
static s32 rough(s32 x,s32 y) { return (noise(x,y,5,8)*4+noise(x,y,3,32)*3+noise(x,y,1,128)*2+hash(x,y))/10; }
static void pictures(void) { s32 x,y,n,d;
	EACH { n=rough(x,y); P=mix(RGB(60,84,40),RGB(210,216,150),n); } send(T_GROUND,0);
	EACH { n=rough(x*2,y); d=x<128?x:255-x; P=mix(RGB(58,58,64),RGB(110,110,116),n); if (d<10) P=(y>>5&1)?RGB(220,40,40):RGB(236,236,236); else if (d<16) P=RGB(230,230,226); if (d>124&&(y&127)<70) P=RGB(230,230,220); } send(T_ROAD,0);
	EACH { s32 r=y>>5,c=(x+(r&1)*32); n=rough(x,y); d=hash(c>>6,r); P=mix(RGB(96,40,26),RGB(226,124,84),(n+d)/2); if ((y&31)<3||(c&63)<3) P=mix(RGB(60,54,50),RGB(140,130,120),n); else if ((y&31)<5||(c&63)<5) P=mix(P,RGB(255,200,160),90); } send(T_WALL,0);
	EACH { n=rough(x,y); d=((x&63)<3||(y&63)<3); P=mix(RGB(90,96,110),RGB(190,198,212),n); if (d) P=RGB(40,44,54); { s32 a=(x&63)-9,b=(y&63)-9; if (a*a+b*b<14) P=RGB(230,234,240); } if (((x>>6)+(y>>6)*3)%7==2&&(x&63)>12&&(x&63)<52&&(y&63)>12&&(y&63)<52) P=((x+y)&15)<8?RGB(230,190,40):RGB(40,36,30); } send(T_PLATE,0);
	EACH { s32 u=x-128,v=y<224?((y&63)*(38+y/4)>>6)+10+y/12:0; u=u<0?-u:u; n=(noise(x,y,3,32)+hash(x>>1,y>>1))/2; P=mix(RGB(16,60,20),RGB(120,190,70),n); if (u>v-n/12) P=(y>200&&u<11)?RGB(104,70,40):P&0xFFFFFF; } send(T_TREE,1);
	EACH { n=(noise(x,y*2,6,4)*5+noise(x,y*2,4,16)*3+noise(x,y*2,2,64)*2)/10; d=cut((n-118)*5,0,230)*(y<200?256:(256-y)*4)>>8; P=mix(mix(RGB(40,86,176),RGB(178,206,240),y),RGB(255,255,255),d); } send(T_SKY,0);
	EACH { n=rough(x,y); P=mix(RGB(150,150,150),RGB(255,255,255),n); if (((x>>5)+(y>>5))&1) P=mix(P,RGB(120,120,130),60); } send(T_SKIN,0);
	EACH { n=(noise(x+noise(x,y,4,16)/16,y,4,16)+noise(x,y,3,32))/2; P=mix(RGB(24,80,140),RGB(130,190,226),cut(n*2-140,0,255))&0xFFFFFF|0xB0000000u; } send(T_WATER,1);
	EACH { s32 a=x-128,b=y-128; d=255-(a*a+b*b)/62; n=noise(x,y,5,8); P=RGB(cut(150+d*2/3,0,255),cut(150+d*2/3,0,255),cut(150+d*2/3,0,255))&0xFFFFFFu; d=d<0?0:d*(n+200)>>8; P|=(u32)cut(d,0,255)<<24; if (d<0) P=0; } send(T_SMOKE,1);
	for (n=0;n<65536;++n) pic[n]=0xFFFFFF; for (n=0;n<64;++n) for (y=0;y<24;++y) for (x=0;x<16;++x) if (font[n][y>>1]>>(x>>1)&1) pic[(n>>4)*32*256+(y+4)*256+(n&15)*16+x]=0xFFFFFFFFu; /* a square with nothing but white for plain areas */ for (y=192;y<256;++y) for (x=0;x<64;++x) pic[y*256+x]=0xFFFFFFFFu; send(T_SIGNS,1);
	EACH { n=rough(x,y); P=mix(RGB(170,150,120),RGB(236,222,196),n); { s32 a=x&63,b=y&63; if (a>14&&a<50&&b>12&&b<52) P=(a<18||a>46||b<16||b>48||(a>30&&a<34))?RGB(110,70,40):mix(RGB(30,44,70),RGB(70,96,130),(a+b)*2); } if (y>246) P=RGB(90,80,72); } send(T_HOUSE,0); }

#undef P
#undef EACH
#endif
/* ---- points through matrices */
typedef struct { float m[12]; } Mat; /* right, up, forward, place, three numbers each */

 static Mat eye; static float ex,ey,ez;
enum { SKY=1,SHIP,CRYSTAL,HOUSE,ROOF,CELL,WALL_A,WALL_B,WALL_C,ROBOT,ALL_MODELS=ROBOT+16 }; /* the robots with 16 places of their arms */
enum { LAND=0,WATER=1024,YARD=WATER+WAVES,YARDWALL=YARD+36,STREET=YARDWALL+4,GROUNDS=STREET+48,CARMODEL=GROUNDS+48,FIGURE=CARMODEL+6,SHADOW=FIGURE+160,ALL_LANDS }; /* figures: 5 colours, on the ground or jumping, 16 places of arms and legs */
#ifdef HOST
static V out[4800]; static float root(float x) { return sqrtf(x); }
#endif
static void put(Mat* m,float x,float y,float z,float yaw,float pitch,float roll,float s) { float a=fsn(yaw),b=fcs(yaw),c=fsn(pitch),d=fcs(pitch),e=fsn(roll),f=fcs(roll); float r[3]={b,0,-a},u[3]={a*c,d,b*c},w[3]={a*d,-c,b*d}; int i; for (i=0;i<3;++i) { m->m[i]=(r[i]*f+u[i]*e)*s; m->m[3+i]=(u[i]*f-r[i]*e)*s; m->m[6+i]=w[i]*s; } m->m[9]=x; m->m[10]=y; m->m[11]=z; }
static void stood(Mat* m,float x,float y,float z,float yaw,float s) { float a=fsn(yaw)*s,b=fcs(yaw)*s; m->m[0]=b; m->m[1]=0; m->m[2]=-a; m->m[3]=0; m->m[4]=s; m->m[5]=0; m->m[6]=a; m->m[7]=0; m->m[8]=b; m->m[9]=x; m->m[10]=y; m->m[11]=z; }
static s32 E[9]; static void look(float x,float y,float z,float yaw,float pitch,float roll) { ex=x; ey=y; ez=z; int k; put(&eye,x,y,z,yaw,pitch,roll,1); for (k=0;k<9;++k) E[k]=RAW(eye.m[k])>>2; stage_eye(eye.m); stage_light(0); }
static void over(Mat* r,const Mat* a,const Mat* b) { int i,k; Mat t; for (i=0;i<4;++i) for (k=0;k<3;++k) t.m[i*3+k]=a->m[i*3]*b->m[k]+a->m[i*3+1]*b->m[3+k]+a->m[i*3+2]*b->m[6+k]+(i==3?b->m[9+k]:0); *r=t; } /* a first, then b */
static void view(float* o,float x,float y,float z) { x-=ex; y-=ey; z-=ez; o[0]=x*eye.m[0]+y*eye.m[1]+z*eye.m[2]; o[1]=x*eye.m[3]+y*eye.m[4]+z*eye.m[5]; o[2]=x*eye.m[6]+y*eye.m[7]+z*eye.m[8]; }
/* could anything of a ball be on the screen? In 64ths of a pace */
#define W(a,k) ((s32)(s16)(a)*(s16)E[k])
static int seen(float x,float y,float z,float r) { s32 X=RAW(x-ex)>>10,Y=RAW(y-ey)>>10,Z=RAW(z-ez)>>10,q=RAW(r)>>10,a=(W(X,6)+W(Y,7)+W(Z,8))>>14,b; if (a<-q) return 0; b=(W(X,0)+W(Y,1)+W(Z,2))>>14; if (b<0) b=-b; if (b-(q*5>>2)>=((s32)(s16)a*788)>>10) return 0; b=(W(X,3)+W(Y,4)+W(Z,5))>>14; if (b<0) b=-b; return b-(q*19>>4)<((s32)(s16)a*594)>>10; }
static void mesh(int id,const Mat* w,u32 tint,int bright) { stage_mesh(id,w->m,tint,bright); }
/* ---- models: only the maker has them, the game knows their numbers */
#ifdef HOST
typedef struct { P3* p; u16* i; int np,ni,id; } Mesh; static P3 store[60000]; static u16 istore[240000]; static int nstore,nistore;
static void open_mesh(Mesh* q) { q->p=store+nstore; q->i=istore+nistore; q->np=q->ni=q->id=0; } static void close_mesh(Mesh* q) { nstore+=q->np; nistore+=q->ni; }
static int point(Mesh* q,float x,float y,float z,float nx,float ny,float nz,float s,float t) { float l=1/root(nx*nx+ny*ny+nz*nz+1e-6f); q->p[q->np]=(P3){x,y,z,nx*l,ny*l,nz*l,s,t}; return q->np++; }
static void three(Mesh* q,int a,int b,int c) { u16* i=q->i+q->ni; i[0]=a; i[1]=b; i[2]=c; q->ni+=3; } static void four(Mesh* q,int a,int b,int c,int d) { three(q,a,b,c); three(q,a,c,d); }
/* a box that may be narrower above (k), its faces in clock order seen from outside */
static void box(Mesh* q,float x,float y,float z,float w,float h,float d,float k,float kd,float u) { static const s8 F[6][5]={{0,1,5,4,0},{1,3,7,5,1},{3,2,6,7,2},{2,0,4,6,3},{4,5,7,6,4},{2,3,1,0,5}}; static const s8 N[6][3]={{0,0,-1},{1,0,0},{0,0,1},{-1,0,0},{0,1,0},{0,-1,0}}; int f,j; for (f=0;f<6;++f) { int a[4]; for (j=0;j<4;++j) { int c=F[f][j]; float top=c&4?1:0,kx=top?k:1,kz=top?kd:1; a[j]=point(q,x+(c&1?w:-w)*kx,y+top*h,z+(c&2?d:-d)*kz,N[f][0],N[f][1]+(f<4?(1-k)*F(.5):0),N[f][2],(j==1||j==2)?u:0,j<2?u:0); } four(q,a[0],a[3],a[2],a[1]); } }
/* a round thing along y: n rings of given size, m sides */
static void lathe(Mesh* q,float x,float z,const float* yr,int n,int m,float u) { int i,j,b=q->np; for (i=0;i<n;++i) for (j=0;j<=m;++j) { float a=j/(float)m,s=fsn(a),c=fcs(a),r=yr[i*2+1],e=i?yr[i*2]-yr[i*2-2]:yr[2]-yr[0],g=i?yr[i*2-1]-r:r-yr[3]; point(q,x+s*r,yr[i*2],z+c*r,s*e,g,c*e,a*u,yr[i*2]*u*F(.5)); } for (i=0;i<n-1;++i) for (j=0;j<m;++j) { int p=b+i*(m+1)+j; four(q,p,p+1,p+m+2,p+m+1); } }
static Mesh mSHIP,mCAR,mWHEELS,mGLASSES,mTREE,mHOUSE,mROOF,mBODY,mHEAD,mLIMB,mCRYSTAL,mROBOT,mARM;
/* another model added to one, turned and moved */
static void join(Mesh* q,const Mesh* b,const Mat* a) { int i,k=q->np; for (i=0;i<b->np;++i) { P3 p=b->p[i],o=p; if (a) { o.x=p.x*a->m[0]+p.y*a->m[3]+p.z*a->m[6]+a->m[9]; o.y=p.x*a->m[1]+p.y*a->m[4]+p.z*a->m[7]+a->m[10]; o.z=p.x*a->m[2]+p.y*a->m[5]+p.z*a->m[8]+a->m[11]; } q->p[q->np++]=o; } for (i=0;i<b->ni;++i) q->i[q->ni++]=b->i[i]+k; }
static void check_number(int a,int b) { if (a!=b) { __builtin_printf("model %d got number %d\n",a,b); __builtin_exit(1); } }
static void made(int id,Mesh* q,int t,int how) { stage_state(t,how); check_number(id,stage_model(q->p,q->i,q->ni,255)); }
static Mesh cell,side,joint;
static void models(void) { int i; Mesh* q;
	open_mesh(q=&mSHIP); { static const float P[][3]={{0,0,F(3.2)},{F(.7),F(.1),F(.4)},{0,F(.9),-F(.6)},{-F(.7),F(.1),F(.4)},{0,-F(.35),0},{F(3.4),-F(.1),-F(1.6)},{F(.8),F(.1),-F(1.9)},{-F(3.4),-F(.1),-F(1.6)},{-F(.8),F(.1),-F(1.9)},{0,F(.5),-F(2.2)},{0,F(1.9),-F(2.6)},{0,-F(.3),-F(2.)}}; static const u8 T[][3]={{0,2,1},{0,3,2},{0,1,4},{0,4,3},{1,5,4},{1,6,5},{3,4,7},{3,7,8},{1,2,6},{3,8,2},{2,9,6},{2,8,9},{4,5,11},{5,6,11},{4,11,7},{7,11,8},{6,9,11},{8,11,9},{2,10,9},{2,9,10}}; for (i=0;i<20;++i) { const float *a=P[T[i][0]],*b=P[T[i][1]],*c=P[T[i][2]]; float ux=b[0]-a[0],uy=b[1]-a[1],uz=b[2]-a[2],wx=c[0]-a[0],wy=c[1]-a[1],wz=c[2]-a[2],nx=uy*wz-uz*wy,ny=uz*wx-ux*wz,nz=ux*wy-uy*wx; int k=point(q,a[0],a[1],a[2],nx,ny,nz,a[0]*F(.3),a[2]*F(.3)); point(q,b[0],b[1],b[2],nx,ny,nz,b[0]*F(.3),b[2]*F(.3)); point(q,c[0],c[1],c[2],nx,ny,nz,c[0]*F(.3),c[2]*F(.3)); three(q,k,k+1,k+2); } } close_mesh(q);
	open_mesh(q=&mCAR); box(q,0,F(.35),0,F(.95),F(.5),F(2.1),F(.94),F(.96),1); box(q,0,F(.85),-F(.25),F(.86),F(.12),F(1.25),F(.95),F(.95),F(.5)); box(q,0,F(1.32),-F(.35),F(.66),F(.1),F(.7),F(.9),F(.9),F(.5)); box(q,0,F(.95),-F(2.05),F(.9),F(.1),F(.2),1,1,F(.3)); close_mesh(q);
	open_mesh(q=&mGLASSES); box(q,0,F(.93),-F(.3),F(.82),F(.42),F(1.1),F(.8),F(.62),F(.3)); close_mesh(q);
	open_mesh(q=&mWHEELS); for (i=0;i<4;++i) { int j,b=q->np; float x=i&1?F(.9):-F(.9),z=i&2?F(1.35):-F(1.35); for (j=0;j<10;++j) { float a=j*F(.1),s=fsn(a)*F(.4),c=fcs(a)*F(.4); point(q,x-F(.14),F(.4)+s,z+c,0,s,c,0,a*4); point(q,x+F(.14),F(.4)+s,z+c,0,s,c,F(.2),a*4); } for (j=0;j<10;++j) { int k=(j+1)%10; four(q,b+j*2,b+j*2+1,b+k*2+1,b+k*2); } for (j=1;j<9;++j) { three(q,b,b+j*2,b+j*2+2); three(q,b+1,b+j*2+3,b+j*2+1); } } close_mesh(q);
	open_mesh(q=&mHOUSE); box(q,0,0,0,4,5,F(3.4),1,1,1); close_mesh(q); open_mesh(q=&mROOF); box(q,0,5,0,F(4.6),F(2.6),4,F(.55),F(.05),2); close_mesh(q);
	{ static const float A[]={-F(.1),F(.22),F(.25),F(.42),F(.6),F(.46),F(1.),F(.36),F(1.15),F(.14)},B[]={0,F(.12),F(.12),F(.34),F(.34),F(.42),F(.58),F(.34),F(.7),F(.05)},C[]={F(.06),F(.12),-F(.4),F(.1),-F(.8),F(.13),-F(.92),F(.03)}; open_mesh(q=&mBODY); lathe(q,0,0,A,5,7,1); close_mesh(q); open_mesh(q=&mHEAD); lathe(q,0,0,B,5,7,1); box(q,-F(.24),F(.55),0,F(.1),F(.34),F(.06),F(.2),F(.5),F(.2)); box(q,F(.24),F(.55),0,F(.1),F(.34),F(.06),F(.2),F(.5),F(.2)); close_mesh(q); open_mesh(q=&mLIMB); lathe(q,0,0,C,4,4,F(.6)); /* made downward, so its inside is out */ for (i=0;i<q->ni;i+=3) { u16 t=q->i[i]; q->i[i]=q->i[i+1]; q->i[i+1]=t; } for (i=0;i<q->np;++i) { q->p[i].nx=-q->p[i].nx; q->p[i].nz=-q->p[i].nz; } close_mesh(q); }
	{ static const float A[]={-1,F(.02),0,F(.55),1,F(.02)}; open_mesh(q=&mCRYSTAL); lathe(q,0,0,A,3,6,1); close_mesh(q); }
	open_mesh(q=&mROBOT); box(q,0,F(1.1),0,F(.62),F(.95),F(.4),F(1.12),F(1.05),1); box(q,0,F(2.12),0,F(.34),F(.42),F(.32),F(.85),F(.85),F(.5)); box(q,-F(.34),0,0,F(.2),F(1.1),F(.26),F(.8),F(.8),F(.5)); box(q,F(.34),0,0,F(.2),F(1.1),F(.26),F(.8),F(.8),F(.5)); box(q,0,F(2.5),0,F(.03),F(.45),F(.03),1,1,F(.1)); box(q,0,F(1.35),F(.44),F(.3),F(.34),F(.06),1,1,F(.3)); close_mesh(q); open_mesh(q=&mARM); box(q,0,-F(.75),0,F(.13),F(.85),F(.15),F(1.2),F(1.2),F(.4)); box(q,0,-F(.95),F(.1),F(.17),F(.24),F(.36),1,1,F(.3)); close_mesh(q); 
	/* the sky, all around */ open_mesh(q=&cell); { int j; for (j=0;j<3;++j) for (i=0;i<=24;++i) { static const float H[3]={-20,22,95},R[3]={100,100,40}; float a=i/F(24.); point(q,fsn(a)*R[j],H[j],fcs(a)*R[j],0,1,0,a*3,j==0?F(.98):j==1?F(.72):F(.02)); } for (j=0;j<2;++j) for (i=0;i<24;++i) { int p=j*25+i; four(q,p,p+1,p+26,p+25); } } close_mesh(q); made(SKY,q,T_SKY,NOFOG|NODEPTH|BOTHSIDES);
	made(SHIP,&mSHIP,T_PLATE,0); made(CRYSTAL,&mCRYSTAL,T_PLATE,0); made(HOUSE,&mHOUSE,T_HOUSE,0); made(ROOF,&mROOF,T_WALL,0);
	/* the maze: a floor with its ceiling, and walls 4 paces wide and high, each cut in 2 by 2 */ open_mesh(q=&cell); for (i=0;i<8;++i) { float x=(i&1)*2-2,z=(i>>1&1)*2-2,y=i<4?0:4; int k=q->np,j; for (j=0;j<4;++j) { int a=i<4?j:3-j; float X=x+(a==2||a==3?2:0),Z=z+(a==1||a==2?2:0); point(q,X,y,Z,0,i<4?1:-1,0,(X+2)*F(.25),(Z+2)*F(.25)); } four(q,k,k+1,k+2,k+3); } close_mesh(q); made(CELL,q,T_PLATE,0);
	open_mesh(q=&side); for (i=0;i<4;++i) { float x=(i&1)*2-2,y=(i>>1)*2; int k=q->np,j; for (j=0;j<4;++j) { float X=x+(j==2||j==3?2:0),Y=y+(j==1||j==2?2:0); point(q,X,Y,0,0,0,-1,(X+2)*F(.25),1-Y*F(.25)); } four(q,k,k+1,k+2,k+3); } close_mesh(q); made(WALL_A,q,T_WALL,0); made(WALL_B,q,T_PLATE,0); made(WALL_C,q,T_HOUSE,0);
	for (i=0;i<16;++i) { float s=fsn(i/F(16.)); Mat a; open_mesh(q=&joint); join(q,&mROBOT,0); put(&a,F(.84),F(1.9),0,0,s*F(.08),0,1); join(q,&mARM,&a); put(&a,-F(.84),F(1.9),0,0,-s*F(.08),0,1); join(q,&mARM,&a); close_mesh(q); made(ROBOT+i,q,T_PLATE,0); } }

#endif
/* ---- things that always face the eye are sprites */
static void card(float x,float y,float z,float w,float h,int mirrored,u32 c) { float m[3]; view(m,x,y,z); if (m[2]<NEAR*2||m[2]>140) return; stage_card(m[0],m[1],m[2],w,h,mirrored,c); }
/* a glow that never covers more than a part of the picture, however near it is */
static void glow(float x,float y,float z,float r,u32 c) { float m[3]; if (!seen(x,y,z,r)) return; view(m,x,y,z); if (m[2]<NEAR*2) return; if (r>m[2]*F(.2)) r=m[2]*F(.2); stage_card(m[0],m[1],m[2],r,r,0,c); }
/* flat things on the glass, in points of the screen */
static void text(int x,int y,const char* t,u32 c,int k) { for (;*t;++t,x+=16*k) { u32 n=(u32)(*t-32)&63; if (n) stage_letter(n,x,y,k,c); } }
static void number(int x,int y,u32 v,int point,u32 c) { char b[14]; int n=13,k=0; b[13]=0; do { b[--n]='0'+v%10; v/=10; if (++k==point) b[--n]='.'; } while (v||k<=point); text(x-(13-n)*16,y,b+n,c,1); }
static void hex(int x,int y,u32 v,u32 c) { char b[9]; int i=8; b[8]=0; while (i) { b[--i]="0123456789ABCDEF"[v&15]; v>>=4; } text(x,y,b,c,1); }
static void signs(void) { stage_state(T_SIGNS,NOFOG|NODEPTH); }
static const char* const NAME[4]={"FLIGHT","RACE","CROWD","BATTLE"}; static u32 step;
#ifdef COUNT
int printf(const char*,...);
#endif
static void hud(int n) { int i; signs(); stage_area(16,436,132,30,0xA0281810u); text(24,435,NAME[n],0xFFFFFFFFu,1); for (i=0;i<10;++i) stage_area(440+i*18,444,14,14,step>=(u32)i*STEPS/10?0xFF40D0FFu:0xA0705040u); }
static void sky(u32 c) { Mat m; int k; stage_clear(RGB(178,206,240)); stage_state(T_SKY,NOFOG|NODEPTH|BOTHSIDES); for (k=0;k<9;++k) m.m[k]=0; m.m[0]=m.m[4]=m.m[8]=1; m.m[9]=ex; m.m[10]=ey; m.m[11]=ez; stage_light(1); stage_mesh(SKY,m.m,c,16); stage_light(0); stage_state(T_GROUND,0); }

/* ---- the players */
#ifndef SHIPS
#define SHIPS 96
#endif
#ifndef CLOUDS
#define CLOUDS 30
#endif
#ifndef CARS
#define CARS 31
#endif
#ifndef BESIDE
#define BESIDE 164
#endif
#ifndef FOLK
#define FOLK 25
#endif
#ifndef BITS
#define BITS 120
#endif
#ifndef BLOW
#define BLOW F(.75)
#endif
#ifndef MAX
#define MAX 700
#endif
static s32 ax[MAX],ay[MAX],az[MAX],vx[MAX],vy[MAX],vz[MAX],px,py,pz,yaw,bend; static u32 kind[MAX],timer[MAX],hit[MAX],nact,turn; static volatile u32 fx;
#define U (1/F(256.))

/* FLIGHT: over mountains and water. The land is 128 by 128 squares of 4 paces and repeats */
#define HM(x,z) hmap[((z)&127)<<7|((x)&127)]
#ifdef HOST
static s16 hmap[128*128];
#else
#define hmap ((const s16*)(DATA+AT_HEIGHTS))
#endif
static s32 ground(s32 x,s32 z) { s32 i=x>>10,j=z>>10,a=x&1023,b=z&1023; return ((HM(i,j)*(1024-a)+HM(i+1,j)*a>>10)*(1024-b)+(HM(i,j+1)*(1024-a)+HM(i+1,j+1)*a>>10)*b)>>10; }
#ifdef HOST
static void land_make(void) { s32 x,y; for (y=0;y<128;++y) for (x=0;x<128;++x) { s32 n=noise(x,y,5,4)*6+noise(x,y,4,8)*5+noise(x,y,3,16)*2+noise(x,y,2,32); n-=1640; hmap[y*128+x]=n<0?n*2:n*n/90+n*3; }
}
static u32 lit[128][128]; static u16 gi[8*8*6];
/* the land and the water of a block of 4 by 4 squares, around its middle; squares wholly under water are left out */
static u16 some[4*4*6],all[4*4*6]; static void land_models(void) { s32 b,x,z,y; int n; V* o;
	for (y=0;y<128;++y) for (x=0;x<128;++x) { s32 h=HM(x,y),a=HM(x-1,y)-HM(x+1,y),b=HM(x,y-1)-HM(x,y+1),l=cut(170+(a*3-b*2)/28,70,255); u32 c=h<180?RGB(236,220,160):h<2600?RGB(120,210,100):h<5200?RGB(150,180,110):h<7600?RGB(190,170,150):RGB(255,255,255); l=cut(l+(s32)hash(x,y)/12-10,60,255); lit[y][x]=RGB((c&255)*l>>8,(c>>8&255)*l>>8,(c>>16&255)*l>>8); }
	for (y=0;y<8;++y) for (x=0;x<8;++x) { u16* i=gi+(y*8+x)*6; u16 p=y*9+x; i[0]=p; i[1]=p+9; i[2]=p+10; i[3]=p; i[4]=p+10; i[5]=p+1; } for (z=0;z<4;++z) for (x=0;x<4;++x) { u16* i=all+(z*4+x)*6; u16 p=z*5+x; i[0]=p; i[1]=p+5; i[2]=p+6; i[3]=p; i[4]=p+6; i[5]=p+1; }
	stage_state(T_GROUND,0); for (b=0;b<1024;++b) { s32 bx=(b&31)*4,bz=(b>>5)*4; o=out; n=0; for (z=0;z<5;++z) for (x=0;x<5;++x,++o) { s32 h=HM(bx+x,bz+z); o->x=(x-2)*F(4.); o->z=(z-2)*F(4.); o->y=(h<-900?-900:h)*U; o->s=x*F(.25); o->t=z*F(.25); o->c=lit[(bz+z)&127][(bx+x)&127]; }
		for (x=0;x<16;++x) { const u16* i=all+x*6; s32 h=0,k; for (k=0;k<4;++k) { static const u8 K[4]={0,1,2,5}; int p=i[K[k]]; if (HM(bx+p%5,bz+p/5)>0) h=1; } if (h) for (k=0;k<6;++k) some[n++]=i[k]; } check_number(LAND+b,stage_land(out,some,n)); }
	stage_state(T_WATER,0); o=out; for (z=0;z<5;++z) for (x=0;x<5;++x,++o) { o->x=(x-2)*F(4.); o->z=(z-2)*F(4.); o->y=-F(.05); o->s=x*F(.25); o->t=z*F(.25); o->c=0xFFFFFFFFu; } for (b=0;b<WAVES;++b) { for (x=0;x<25;++x) { out[x].s=(x%5)*F(.25)+(float)b/WAVES; out[x].t=(x/5)*F(.25)+(float)b/WAVES; } check_number(WATER+b,stage_land(out,all,sizeof all/2)); } }
#endif
/* a model with its own colours stands at x, y, z, turned by yaw */
static void stand(int id,float x,float y,float z,float yaw,int s) { Mat w; if (yaw!=0) stood(&w,x,y,z,yaw,1); else { int k; for (k=1;k<8;++k) w.m[k]=0; w.m[0]=w.m[4]=w.m[8]=1; w.m[9]=x; w.m[10]=y; w.m[11]=z; } stage_put(id,w.m,s); }
/* the same for one that is turned as it likes */ static void own(int id,const Mat* w) { stage_put(id,w->m,0); }
static void flight_in(void) { u32 i; px=20<<10; pz=40<<10; py=40<<8; yaw=0; bend=0; nact=SHIPS+CLOUDS; for (i=0;i<nact;++i) { kind[i]=i<SHIPS?0:1; ax[i]=(s32)(rnd()%40000)-20000; ay[i]=i<SHIPS?(s32)(rnd()%9000)-3000:(s32)(rnd()%6000)+6000; az[i]=4000+rnd()%22000; vx[i]=(s32)(rnd()%121)-60; vy[i]=(s32)(rnd()%41)-20; vz[i]=(s32)(rnd()%161)-80; timer[i]=rnd(); hit[i]=0; } }
static void flight(void) { u32 i,k; s32 d,m; bend+=(sn(step*4)/16-bend)/8; yaw=(yaw+bend/24)&65535; m=yaw>>6; px+=sn(m)*300>>12; pz+=cs(m)*300>>12; d=ground(px,pz); for (k=1;k<9;++k) { s32 h=ground(px+sn(m)*k/2,pz+cs(m)*k/2); if (h>d) d=h; } if (d<0) d=0; d+=4600; py+=(d-py)/(d>py?10:24);
	for (i=0;i<nact;++i) { timer[i]+=9; if (kind[i]) { az[i]-=300; if (az[i]<800) { az[i]+=26000; ax[i]=(s32)(rnd()%40000)-20000; } continue; } ax[i]+=vx[i]+(sn(timer[i])>>6); ay[i]+=vy[i]; az[i]+=vz[i]; d=az[i]/2+2000; if (ax[i]>d) vx[i]=-(s32)(20+(rnd()&63)); if (ax[i]<-d) vx[i]=20+(rnd()&63); if (ay[i]>5000) vy[i]=-(s32)(5+(rnd()&15)); if (ay[i]<-2200) vy[i]=5+(rnd()&15); if (az[i]<2600) vz[i]=20+(rnd()&63); if (az[i]>22000) vz[i]=-(s32)(20+(rnd()&63));
		for (k=i+1;k<SHIPS;++k) { d=az[i]-az[k]; if (d>900||d<-900) continue; d=ax[i]-ax[k]; if (d>1400||d<-1400) continue; d=ay[i]-ay[k]; if (d>700||d<-700||hit[i]||hit[k]) continue; d=vx[i]; vx[i]=vx[k]; vx[k]=d; d=vy[i]; vy[i]=vy[k]; vy[k]=d; hit[i]=hit[k]=24; fx=1; } if (hit[i]) --hit[i]; } }
static void flight_out(void) { s32 i,j,x,z,cx=px>>10,cz=pz>>10; float Y=RAWF(yaw),S=fsn(Y),C=fcs(Y); (void)x; (void)z; look(px*U,py*U,pz*U,Y,F(.045),-bend/F(9000.)); stage_fog(RGB(178,206,240),45,112); sky(0xFFFFFFFFu); stage_state(T_GROUND,0);
	for (j=-7;j<=7;++j) for (i=-7;i<=7;++i) { s32 bx=(cx&~3)+i*4,bz=(cz&~3)+j*4; float mx=bx*F(4.)+8,mz=bz*F(4.)+8; if (!seen(mx,HM(bx+2,bz+2)*U,mz,18)) continue; stand(LAND+((bz>>2&31)<<5|(bx>>2&31)),mx,0,mz,0,0); }
	for (j=-7;j<=7;++j) for (i=-7;i<=7;++i) { s32 bx=(cx&~3)+i*4,bz=(cz&~3)+j*4; float mx=bx*F(4.)+8,mz=bz*F(4.)+8; if (seen(mx,0,mz,14)) stand(WATER,mx,0,mz,0,step*2&(WAVES-1)); }
	{ static float at[SHIPS][3]; static u8 in[SHIPS]; stage_state(T_PLATE,0); for (i=0;i<SHIPS;++i) { static const u32 T[4]={RGB(255,120,110),RGB(130,190,255),RGB(255,220,110),RGB(150,240,150)}; Mat m; float a=ax[i]*U,b=az[i]*U,*q=at[i],X=ex+a*C+b*S,Z=ez-a*S+b*C,H=ey+ay[i]*U-6; in[i]=seen(X,H,Z,4); if (!in[i]) continue; q[0]=X; q[1]=H; q[2]=Z; put(&m,X,H,Z,Y+vx[i]*F(.0012),-vy[i]*F(.002),-vx[i]*F(.0025),1); mesh(SHIP,&m,hit[i]&2?0xFFFFFFFFu:T[i&3],20); }
	stage_state(T_SMOKE,0); for (i=SHIPS;i<(s32)nact;++i) { float a=ax[i]*U,b=az[i]*U,k=6+(i&3)*2,X=ex+a*C+b*S,H=ey+ay[i]*U-10,Z=ez-a*S+b*C; if (seen(X,H,Z,k*2)) card(X,H,Z,k*F(1.6),k,i&1,0xB0FFFFFFu); }
	stage_state(T_SMOKE,NOFOG); for (i=0;i<SHIPS;++i) if (in[i]) { float *q=at[i],m[3]; view(m,q[0]-S*F(2.2),q[1]+F(.2),q[2]-C*F(2.2)); if (m[2]<1) continue; stage_card(m[0],m[1],m[2],F(.8),F(.8),0,hit[i]?0xFF60FFFFu:0xFF3080FFu); if (hit[i]>8) { float r=(28-hit[i])*F(.11); if (r>m[2]*F(.2)) r=m[2]*F(.2); stage_card(m[0],m[1],m[2],r,r,0,0xFF1050C0u); } } } hud(0); }

/* RACE: a road through hills, with trees, houses and 16 cars */
#define SEG 112
#define ROWS (48*8) /* the whole way, in rows of 2 paces */
#ifdef HOST
static float road[4*(ROWS+1)];
#else
#define road ((const Fx*)(DATA+AT_ROAD))
#endif
#define wx road
#define wy (road+ROWS+1)
#define wz (road+2*(ROWS+1))
#define wa (road+3*(ROWS+1))
static const float *rx,*ry,*rz,*ra;
#ifdef HOST
static s32 curve(s32 k) { return (sn(k*5)+sn(k*3+200))>>5; } static float rise(s32 k) { return (fsn(k*F(.0123))+fsn(k*F(.0071)+F(.3)))*F(3.2); }
static void road_make(void) { s32 i; float X=0,Z=0,A=0; for (i=0;i<=ROWS;++i) { wx[i]=X; wz[i]=Z; wa[i]=A; wy[i]=rise(i); X+=fsn(A)*2; Z+=fcs(A)*2; A+=curve(i)*F(.000016); } }
/* the street and the ground beside it, in pieces of 8 rows; then the cars in their colours */
static void coloured(int id,const Mesh* const* q,const u32* c,int n) { int i,k,np=0,ni=0; static u16 ix[4000]; static P3 part[1200]; static u32 col[1200]; for (k=0;k<n;++k) { for (i=0;i<q[k]->ni;++i) ix[ni++]=q[k]->i[i]+np; for (i=0;i<q[k]->np;++i) { const P3* p=q[k]->p+i; col[np]=c[k]; part[np++]=*p; } } check_number(id,stage_parts(part,col,ix,ni)); }
static void road_models(void) { s32 b,i,j; V* o; static u16 ix[8*7*6]; int n; float x,y,z;
	stage_state(T_ROAD,0); for (b=0;b<48;++b) { x=wx[b*8]; y=wy[b*8]; z=wz[b*8]; o=out; n=0; for (i=0;i<=8;++i) for (j=0;j<3;++j,++o) { int k=b*8+i; float w=(j-1)*F(5.4),a=fsn(wa[k]),e=fcs(wa[k]); o->x=wx[k]+e*w-x; o->y=wy[k]-y; o->z=wz[k]-a*w-z; o->s=j*F(.5); o->t=i*F(.125); o->c=0xFFFFFFFFu; if (i<8&&j<2) { u16 p=i*3+j; ix[n]=p; ix[n+1]=p+3; ix[n+2]=p+4; ix[n+3]=p; ix[n+4]=p+4; ix[n+5]=p+1; n+=6; } } check_number(STREET+b,stage_land(out,ix,n)); }
	stage_state(T_GROUND,0); for (b=0;b<48;++b) { x=wx[b*8]; y=wy[b*8]; z=wz[b*8]; o=out; n=0; for (i=0;i<=8;++i) for (j=0;j<8;++j,++o) { static const float W[8]={-75,-46,-22,-F(5.2),F(5.2),22,46,75},HH[8]={15,7,F(1.2),-F(.06),-F(.06),F(1.6),6,17}; int k=b*8+i; float a=fsn(wa[k]),e=fcs(wa[k]),bump=(j==1||j==6)?hash(k,j)*F(.012):(j==0||j==7)?noise(k*8,j*50,6,64)*F(.045):0; o->x=wx[k]+e*W[j]-x; o->y=wy[k]+HH[j]+bump-y; o->z=wz[k]-a*W[j]-z; o->s=W[j]*F(.06); o->t=i*F(.125); { u32 l=200+(hash(k,j)>>3); o->c=(j==0||j==7)?RGB(l*3/4,l*3/4,l*2/3):RGB(l*3/5,l,l/2); } if (i<8&&j<7&&j!=3) { u16 p=i*8+j; ix[n]=p; ix[n+1]=p+8; ix[n+2]=p+9; ix[n+3]=p; ix[n+4]=p+9; ix[n+5]=p+1; n+=6; } } check_number(GROUNDS+b,stage_land(out,ix,n)); }
	stage_state(T_SKIN,LIT); for (i=0;i<6;++i) { static const u32 T[6]={RGB(80,120,255),RGB(250,220,60),RGB(90,220,110),RGB(240,240,240),0xFFFFFFFFu,RGB(255,50,50)}; const Mesh* q[3]={&mCAR,&mGLASSES,&mWHEELS}; u32 c[3]={T[i],RGB(66,88,120),RGB(40,40,44)}; coloured(CARMODEL+i,q,c,3); } }
/* a figure with its head, arms and legs */
static void figures(void) { int c,p,j; stage_state(T_SKIN,LIT); for (c=0;c<5;++c) for (p=0;p<32;++p) { static const u32 T[5]={RGB(255,150,60),RGB(90,170,255),RGB(150,230,80),RGB(240,110,200),0xFFFFFFFFu}; float s=fsn((p&15)/F(16.)); Mat m; Mesh part[6]; const Mesh* q[6]={&mBODY,part,part+1,part+2,part+3,part+4}; u32 k[6]={T[c],RGB(255,224,190),RGB(204,204,255),RGB(204,204,255),T[c],T[c]}; int a=nstore,b=nistore;
	put(&m,0,F(1.05),F(.04),s*F(.04),0,0,1); open_mesh(part); join(part,&mHEAD,&m); close_mesh(part); for (j=0;j<2;++j) { float q=j?-F(1.):F(1.); put(&m,F(.18)*q,F(.05),0,0,s*q*F(.12),0,1); open_mesh(part+1+j); join(part+1+j,&mLIMB,&m); close_mesh(part+1+j); put(&m,F(.44)*q,F(.95),0,0,-s*q*F(.14)-(p>15?F(.35):0),q*F(.05),F(.85)); open_mesh(part+3+j); join(part+3+j,&mLIMB,&m); close_mesh(part+3+j); } coloured(FIGURE+c*32+p,q,k,6); nstore=a; nistore=b; } { static const u16 ix[6]={0,1,2,0,2,3}; stage_state(T_SMOKE,0); for (j=0;j<4;++j) out[j]=(V){j>1?1:-1,0,j==1||j==2?1:-1,j>1?1:0,j==1||j==2?0:1,0}; check_number(SHADOW,stage_land(out,ix,6)); } }
#endif
static void race_in(void) { u32 i; px=0; pz=0; yaw=0; nact=CARS+BESIDE; for (i=0;i<nact;++i) { hit[i]=0; timer[i]=rnd(); vx[i]=0; if (i<CARS) { kind[i]=0; ax[i]=(s32)(rnd()%900)-450; az[i]=2048+i*(54000/CARS); vz[i]=350+rnd()%100; } else { kind[i]=i%6==0?2:1; ax[i]=(i&1?1:-1)*(s32)(kind[i]==2?2900+rnd()%900:(i&1?1500:5600)+rnd()%3400); az[i]=(i-CARS)*(61200/BESIDE); } } }
static void race(void) { u32 i,k; s32 d; pz+=440; px=sn(step*7)>>4; for (i=0;i<CARS;++i) { az[i]+=vz[i]; if (az[i]-pz<-2000) { az[i]+=54000; ax[i]=(s32)(rnd()%900)-450; } if (az[i]-pz>56000) az[i]-=54000; for (k=0;k<CARS;++k) if (k!=i) { d=az[k]-az[i]; if (d>0&&d<1500) { d=ax[k]-ax[i]; if (d>-560&&d<560) { ax[i]+=d>0?-34:34; if (!hit[i]) { hit[i]=30; fx=1; } } } } d=az[i]-pz-1920; if (d>-1100&&d<900) { d=ax[i]-px*3/5; if (d>-600&&d<600) ax[i]+=d<0?-70:70; } ax[i]=cut(ax[i],-820,820); if (hit[i]) --hit[i]; } for (;i<nact;++i) if (az[i]-pz<-1500) az[i]+=BESIDE*(61200/BESIDE); }
static void on_road(float z,float x,float* X,float* Yy,float* Z,float* A) { s32 k=(s32)(z*F(.5)); float f=z*F(.5)-k,a; if (k<0) { k=0; f=0; } if (k>=SEG) { k=SEG-1; f=1; } a=ra[k]+(ra[k+1]-ra[k])*f; *X=rx[k]+(rx[k+1]-rx[k])*f+fcs(a)*x; *Z=rz[k]+(rz[k+1]-rz[k])*f-fsn(a)*x; *Yy=ry[k]+(ry[k+1]-ry[k])*f; *A=a; }
static void race_out(void) { s32 i,j,base=pz>>9,k; float part=(pz&511)/F(512.),X,Z,H,A;
	rx=wx+base; ry=wy+base; rz=wz+base; ra=wa+base; on_road(part*2,px*U,&X,&H,&Z,&A); { float X2,H2,Z2,A2; on_road(part*2+10,0,&X2,&H2,&Z2,&A2); look(X,H+F(2.6),Z,A+(A2-A)*F(.8),-(H2-H)*F(.02)+F(.03),0); } stage_fog(RGB(178,206,240),70,225); sky(0xFFFFFFFFu);
	for (i=base>>3;i<=(base+SEG)>>3&&i<48;++i) { float x=wx[i*8],y=wy[i*8],z=wz[i*8]; if (!seen((x+wx[i*8+8])*F(.5),y+6,(z+wz[i*8+8])*F(.5),80)) continue; stage_order(3); stand(GROUNDS+i,x,y,z,0,0); stage_order(2); stand(STREET+i,x,y,z,0,0); }
	stage_order(1); for (i=0;i<(s32)nact;++i) { Mat m; float z=(az[i]-pz)*U+part*2,w; if (z<-2||z>SEG*2-4) continue; on_road(z,ax[i]*U,&X,&H,&Z,&A); w=ax[i]*U; if (w<0) w=-w; if (kind[i]&&w>F(5.2)) H+=w<24?(w-F(5.2))*F(.067):F(1.2)+(w-24)*F(.2); if (!seen(X,H+2,Z,8)) continue; if (kind[i]==1) { float q=F(.9)+(timer[i]&31)*F(.03); stage_state(T_TREE,0); card(X,H+q*F(2.5)-F(.2),Z,q*F(1.9),q*F(2.5),i&1,i&4?0xFFFFFFFFu:0xFF96E2FFu); continue; } stood(&m,X,H-(kind[i]?F(.2):0),Z,A+(kind[i]?(timer[i]&63)*F(.004):0),F(1.2));
		if (kind[i]==2) { mesh(HOUSE,&m,0xFFFFFFFFu,16); mesh(ROOF,&m,RGB(255,190,170),16); } else own(CARMODEL+(hit[i]&4?4:i&3),&m); }
	{ Mat m; on_road(part*2+F(7.5),px*U*F(.6),&X,&H,&Z,&A); put(&m,X,H,Z,A+fsn(step*F(.01))*F(.01),0,0,F(1.2)); own(CARMODEL+5,&m); }
	stage_state(T_SMOKE,0); for (i=0;i<CARS;++i) { float z=(az[i]-pz)*U+part*2; if (z<1||z>120) continue; on_road(z-3,ax[i]*U,&X,&H,&Z,&A); for (j=0;j<(hit[i]?6:2);++j) card(X+((j&1)*2-1)*F(.9),H+F(.4)+j*F(.3),Z-j*F(.5),F(.5)+j*F(.3),F(.4)+j*F(.25),0,hit[i]?0xC0C0C8D0u:0x50B0C0C8u); } hud(1); }

/* CROWD: 64 figures with joints, which run, jump and push each other in a yard with walls */
#ifdef HOST
static void yard_make(void) { s32 i,j,k,x,z; V* o; stage_state(T_PLATE,0); for (j=0;j<6;++j) for (i=0;i<6;++i) { o=out; for (z=0;z<9;++z) for (x=0;x<9;++x,++o) { float X=i*F(8.)-24+x,Z=j*F(8.)-24+z,l=X*X+Z*Z; o->x=x-F(4.); o->y=0; o->z=z-F(4.); o->s=x*F(.25); o->t=z*F(.25); k=cut((s32)(250-l*F(.16)),90,250); o->c=RGB(k,k,k*9/10); } check_number(YARD+j*6+i,stage_land(out,gi,sizeof gi/2)); }
	stage_state(T_WALL,BOTHSIDES); for (i=0;i<4;++i) { static u16 ix[12*4*6]; int n=0; o=out; for (j=0;j<=4;++j) for (k=0;k<=12;++k,++o) { o->x=k*F(4.)-24; o->y=j*F(1.8); o->z=24; o->s=k*F(.5); o->t=2-j*F(.5); { s32 l=150+j*20+((k%3)==0?50:0)+(i&1)*30; o->c=RGB(cut(l,0,255),cut(l*9/10,0,255),cut(l*8/10,0,255)); } if (j<4&&k<12) { u16 p=j*13+k; ix[n]=p; ix[n+1]=p+13; ix[n+2]=p+14; ix[n+3]=p; ix[n+4]=p+14; ix[n+5]=p+1; n+=6; } } check_number(YARDWALL+i,stage_land(out,ix,n)); }
	}
#endif
static void crowd_in(void) { u32 i; nact=FOLK+20; for (i=0;i<nact;++i) { ax[i]=(s32)(rnd()%8000)-4000; az[i]=(s32)(rnd()%8000)-4000; ay[i]=rnd()%500; vx[i]=(s32)(rnd()%121)-60; vz[i]=(s32)(rnd()%121)-60; vy[i]=0; timer[i]=rnd()&1023; kind[i]=rnd()&3; hit[i]=0; } }
static void crowd(void) { u32 i,k; s32 d,e; for (i=0;i<FOLK;++i) { ax[i]+=vx[i]; az[i]+=vz[i]; if (ax[i]>4600&&vx[i]>0) vx[i]=-vx[i]; if (ax[i]<-4600&&vx[i]<0) vx[i]=-vx[i]; if (az[i]>4600&&vz[i]>0) vz[i]=-vz[i]; if (az[i]<-4600&&vz[i]<0) vz[i]=-vz[i]; vy[i]-=22; ay[i]+=vy[i]; if (ay[i]<=0) { ay[i]=0; vy[i]=(rnd()&15)<2?100+(s32)(rnd()&63):0; } timer[i]+=24+((vx[i]<0?-vx[i]:vx[i])+(vz[i]<0?-vz[i]:vz[i]))/6; if (hit[i]) { --hit[i]; continue; }
		for (k=i+1;k<FOLK;++k) { d=ax[k]-ax[i]; if (d>300||d<-300) continue; e=az[k]-az[i]; if (e>300||e<-300) continue; d=ay[k]-ay[i]; if (d>500||d<-500||hit[k]) continue; d=vx[i]; vx[i]=vx[k]; vx[k]=d; d=vz[i]; vz[i]=vz[k]; vz[k]=d; vy[i]=130; hit[i]=hit[k]=20; if (!(rnd()&3)) fx=1; break; } } }
static void crowd_out(void) { s32 i,j; float t=step*F(.0016); look(fsn(t)*21,F(6.5)+fsn(t*3)*2,fcs(t)*21,t+F(.5),F(.045),0); stage_fog(RGB(150,170,210),30,95); sky(0xFFE0D0FFu);
	stage_order(4); for (j=0;j<6;++j) for (i=0;i<6;++i) if (seen(i*F(8.)-20,0,j*F(8.)-20,F(6.5))) stand(YARD+j*6+i,i*F(8.)-20,0,j*F(8.)-20,0,0); stage_order(3); for (i=0;i<4;++i) stand(YARDWALL+i,0,0,0,i*F(.25),0);
	for (i=0;i<FOLK;++i) { float X=ax[i]*U,Y=ay[i]*U+F(.95),Z=az[i]*U,s,h; Mat w; if (!seen(X,Y+F(.5),Z,F(1.8))) continue; s=fsn(timer[i]/F(1024.));
		/* the shadow, then the way it runs: from the speeds, by a search in the table */ stage_shadow(SHADOW,X,F(.07),Z); { s32 best=-1<<30,b=0,q; for (q=0;q<32;++q) { s32 v=vx[i]*sn(q*32)+vz[i]*cs(q*32); if (v>best) { best=v; b=q; } } h=b/F(32.); } put(&w,X,Y+(ay[i]?0:(s<0?-s:s)*F(.12)),Z,h,F(.02),s*F(.015),1); stage_order(1); own(FIGURE+(hit[i]&2?4:kind[i])*32+(ay[i]?16:0)+((timer[i]+32)>>6&15),&w); }
	stage_state(T_PLATE,0); for (i=0;i<20;++i) { Mat m; float a=i*F(.05)+t*4; stood(&m,fsn(a)*13,F(3.6)+fsn(a*3+step*F(.01))*F(.8),fcs(a)*13,step*F(.02)+i*F(.1),F(.7)); mesh(CRYSTAL,&m,RGB(110,255,255),26); } stage_state(T_SMOKE,NOFOG); for (i=0;i<20;++i) { float a=i*F(.05)+t*4; card(fsn(a)*13,F(3.6)+fsn(a*3+step*F(.01))*F(.8),fcs(a)*13,F(1.5),F(1.5),0,0xFF806020u); } hud(2); }

/* BATTLE: through a maze with robots, shots and explosions that light the walls */
#ifndef ROBOTS
#define ROBOTS 54
#endif
#ifndef FARTHEST
#define FARTHEST 7
#endif
static const char MAZE[]="1111111111111111100000010000000110000001000000011000200000020001100000010000000111101111101110111000000030000001100000003000000110030000000300011000000030000001100000003000000111101111101110111000000040000001100040000004000110000000400000011111111111111111";
#define wall(x,z) (MAZE[((z)>>8&15)<<4|((x)>>8&15)]!='0')
static void battle_in(void) { u32 k; px=0x180; pz=0x180; yaw=0; turn=0; nact=ROBOTS+BITS; for (k=0;k<nact;++k) { hit[k]=timer[k]=0; vx[k]=vy[k]=vz[k]=0; kind[k]=0; ax[k]=ay[k]=az[k]=0; if (k<ROBOTS) { s32 x,z; do { x=rnd()&15; z=rnd()&15; } while (MAZE[z<<4|x]!='0'||x+z<5); ax[k]=x<<8|128; az[k]=z<<8|128; timer[k]=(rnd()&3)<<8; } } }
static u32 go(s32* x,s32* z,s32 a,s32 v,s32 m) { s32 dx=sn(a)*v>>12,dz=cs(a)*v>>12,n; u32 t=0; n=*x+dx+(dx>0?m:dx<0?-m:0); if (wall(n,*z)) t=1; else *x+=dx; n=*z+dz+(dz>0?m:dz<0?-m:0); if (wall(*x,n)) t=1; else *z+=dz; return t; }
static void battle(void) { u32 i,k,k_near; s32 d,a; if (turn) { --turn; yaw=(yaw+(s32)kind[0]*4-16)&1023; if (!turn) yaw=(yaw+32)&0x300; } else if (go(&px,&pz,yaw,28,120)) { yaw&=0x300; kind[0]=wall(px+cs(yaw)/16,pz-sn(yaw)/16)?0:8; turn=16; }
	for (i=0;i<nact;++i) { if (i<ROBOTS) { if (go(&ax[i],&az[i],timer[i],9,70)) timer[i]=(rnd()&3)<<8; if (hit[i]) --hit[i]; d=ax[i]-px; a=az[i]-pz; k_near=d<330&&d>-330&&a<330&&a>-330; if (hit[i]&&!k_near) continue; a=az[i]-pz; if (d>700||d<-700||a>700||a<-700) continue; fx=2; for (k=ROBOTS;k<nact;++k) if (!timer[k]) { ax[k]=ax[i]; az[k]=az[i]; ay[k]=90+(rnd()&63); vx[k]=(s32)(rnd()&31)-16; vz[k]=(s32)(rnd()&31)-16; vy[k]=(s32)(rnd()&15); timer[k]=20+(rnd()&31); if ((rnd()&255)<9) break; } hit[i]=60; if (k_near) { /* too near: it is gone, and another one starts elsewhere */ s32 x,z; do { x=rnd()&15; z=rnd()&15; d=(x<<8)-px; a=(z<<8)-pz; } while (MAZE[z<<4|x]!='0'||(d<900&&d>-900&&a<900&&a>-900)); ax[i]=x<<8|128; az[i]=z<<8|128; hit[i]=0; } }
		else if (timer[i]) { --timer[i]; a=ax[i]+vx[i]; if (wall(a,az[i])) vx[i]=-vx[i]; else ax[i]=a; a=az[i]+vz[i]; if (wall(ax[i],a)) vz[i]=-vz[i]; else az[i]=a; ay[i]+=vy[i]; --vy[i]; if (ay[i]<8) { ay[i]=8; vy[i]=-vy[i]/2; } } } }
#define G (1/F(64.)) /* a square of the maze is 4 paces */
static struct { s16 x,z,p; } lamp[6]; static int lamps; /* in quarters of a pace */
static u32 shine(float x,float z,int k) { s32 X=RAW(x)>>14,Z=RAW(z)>>14,r=(X>>4)+(Z>>4)&3?1760:2080,g=r,b=r*5>>2; s16 i,p,q; s32 d; for (i=0;i<lamps;++i) { p=X-lamp[i].x; if (p>50||p<-50) continue; q=Z-lamp[i].z; if (q>50||q<-50) continue; d=(p*p+q*q>>4)+2; if (d>150) continue; d=lamp[i].p*(s16)16/(s16)d; r+=d; g+=d*5>>3; b+=d*5>>4; } p=X-(RAW(ex)>>14); q=Z-(RAW(ez)>>14); d=14400/(s16)(9+(p*p+q*q>>4)); r+=d; g+=d; b+=d; return RGB(cut(r*k>>8,0,255),cut(g*k>>8,0,255),cut(b*k>>8,0,255)); }
/* a side of a square, turned by quarters, or its floor and ceiling */
static void piece(int id,float x,float z,int turn,int k) { float c,s; Mat w; int i; c=turn&1?0:turn?-1:1; s=turn&1?2-turn:0; for (i=0;i<12;++i) w.m[i]=0; w.m[0]=c; w.m[2]=-s; w.m[4]=1; w.m[6]=s; w.m[8]=c; w.m[9]=x; w.m[11]=z; mesh(id,&w,shine(x,z,k),16); }
static void battle_out(void) { s32 i,j,cx=px>>8,cz=pz>>8; float Y=yaw/F(1024.); look(px*G,F(1.75)+fsn(step*F(.05))*F(.06),pz*G,Y,0,0); stage_fog(RGB(10,10,16),14,FARTHEST*4); stage_clear(RGB(10,10,16)); lamps=0; stage_order(1); for (i=ROBOTS;i<(s32)nact&&lamps<6;i+=14) if (timer[i]) { lamp[lamps].x=ax[i]>>4; lamp[lamps].z=az[i]>>4; lamp[lamps++].p=timer[i]*13; }
	stage_state(T_WALL,0); stage_light(1); for (j=cz-FARTHEST;j<=cz+FARTHEST;++j) for (i=cx-FARTHEST;i<=cx+FARTHEST;++i) { int c; float x=i*F(4.),z=j*F(4.); if (i<0||j<0||i>15||j>15||(i-cx)*(i-cx)+(j-cz)*(j-cz)>FARTHEST*FARTHEST+4||!seen(x+2,2,z+2,F(3.6))) continue; c=MAZE[j<<4|i]-'0'; if (!c) { stage_order(2); piece(CELL,x+2,z+2,0,12); stage_order(1); continue; } c=WALL_A+((c-1)&3)%3;
		if (j>0&&MAZE[(j-1)<<4|i]=='0'&&ez<z) piece(c,x+2,z,0,15); if (j<15&&MAZE[(j+1)<<4|i]=='0'&&ez>z+4) piece(c,x+2,z+4,2,15); if (i>0&&MAZE[j<<4|(i-1)]=='0'&&ex<x) piece(c,x,z+2,1,12); if (i<15&&MAZE[j<<4|(i+1)]=='0'&&ex>x+4) piece(c,x+4,z+2,3,12); }
	stage_light(0); stage_order(1);
	stage_state(T_PLATE,0); for (i=0;i<ROBOTS;++i) { Mat w; float X=ax[i]*G,Z=az[i]*G,s=fsn(step*F(.03)+i*F(.1)); u32 c; if (!seen(X,F(1.3),Z,F(1.8))) continue; c=hit[i]>44&&hit[i]&2?0xFFFFFFFFu:shine(X,Z,21)|0x202020; put(&w,X,(s<0?-s:s)*F(.08),Z,timer[i]/F(1024.),0,0,F(1.05)); mesh(ROBOT+((step*31+i*102)*16>>10&15),&w,c,24); }
	stage_state(T_SMOKE,NOFOG); for (i=0;i<ROBOTS;++i) { float X=ax[i]*G,Z=az[i]*G; card(X,F(1.6),Z,F(.5),F(.5),0,0xFF2030C0u); if (hit[i]>36) { float r=(66-hit[i])*F(.07)*BLOW; glow(X,F(1.7),Z,r,0xFF3070C0u); glow(X,F(1.7),Z,r*F(.6),0xFF60C0FFu); } } for (i=ROBOTS;i<(s32)nact;++i) if (timer[i]) { float r=F(.12)+timer[i]*F(.012)*BLOW; glow(ax[i]*G,ay[i]*G,az[i]*G,r,timer[i]>18?0xFF60C0FFu:0xFF1850D0u); } hud(3); }

#ifdef HOST
/* ---- sound: the tune is made once as a whole and then runs round; noises on top */
#define BARS 94080
static s16 tune[BARS*2]; static s16 boom[12000]; 
static void note(u32 from,s32 n,s32 len,s32 how,s32 l,s32 r) { /* n: half steps from the C in the middle */ static const float H[12]={1,F(1.059463),F(1.122462),F(1.189207),F(1.259921),F(1.334840),F(1.414214),F(1.498307),F(1.587401),F(1.681793),F(1.781797),F(1.887749)}; float f=F(261.63),p=0,q=0,e=1,d; s32 i,o=0; while (n<0) { n+=12; --o; } while (n>=12) { n-=12; ++o; } f*=H[n]; while (o<0) { f*=F(.5); ++o; } while (o>0) { f*=2; --o; } f/=22050; d=how==0?F(.99975):how==1?F(.9998):1; for (i=0;i<len;++i) { float x; u32 k=(from+i)%BARS*2; p+=f; if (p>=1) p-=1; q+=f*F(1.004); if (q>=1) q-=1; if (how==0) x=(p<F(.5)?F(.5):-F(.5))+(q<F(.25)?F(.5):-F(.3)); else if (how==1) x=fsn(p+F(.35)*e*fsn(p)); else { x=p+q-1; e=i<2000?i/F(2000.):len-i<2000?(len-i)/F(2000.):1; } if (len-i<100) x*=(len-i)*F(.01); x*=e; e*=d; tune[k]+=(s16)(x*l); tune[k+1]+=(s16)(x*r); } }
static void music(void) { static const s8 T[32]={0,7,12,7,15,12,7,3,-4,3,8,3,12,8,3,0,-2,5,10,5,14,10,5,2,-5,2,7,2,11,7,2,-1},B[8]={-24,-24,-28,-28,-26,-26,-29,-29},C[4][3]={{0,3,7},{-4,0,3},{-2,2,5},{-5,-1,2}}; u32 s,i; u32 w=99; float lo=0;
	for (s=0;s<32;++s) { u32 b=s*2940; note(b,T[s],8000,0,2600,1500); note(b+4410,T[s]+12,6000,1,500,1300); note(b,B[s>>2]+(s&1?12:0),2900,1,5200,5200); if (!(s&7)) for (i=0;i<3;++i) note(b,C[s>>3][i],23000,2,900+i*300,1500-i*300);
		{ float p=0,e=1; if (!(s&3)) for (i=0;i<5000;++i) { p+=(45+(i<1500?(1500-i)*F(.05):0))/22050; e*=F(.9994); tune[(b+i)*2]+=(s16)(fsn(p)*e*8000); tune[(b+i)*2+1]+=(s16)(fsn(p)*e*8000); } e=1; for (i=0;i<((s&3)==2?3500u:900u);++i) { s32 v; w=w*1664525+1013904223; v=(s32)(w>>16&0xFFFF)-32768; v=(s32)(v*e*((s&3)==2?F(.13):F(.05))); e*=(s&3)==2?F(.9989):F(.995); tune[(b+i)*2]+=(s16)v; tune[(b+i)*2+1]+=(s16)v; } } }
	{ float e=1; for (i=0;i<12000;++i) { w=w*1664525+1013904223; lo+=(((s32)(w>>16&0xFFFF)-32768)-lo)*F(.12); e*=F(.9997); boom[i]=(s16)(lo*e*F(.9)*(i>11800?(12000-i)/F(200.):1)); } } }
#endif
static void noises(void) { u32 q=fx; if (q) { fx=0; stage_noise(q==2?200:110); } }

/* ---- the course of it all */
static u32 total,check,fps[4],low[4],could[4];
static void wait_until(u32 t) { while ((s32)(stage_time()-t)<0) stage_idle(); }
static void scene(int n) { static void (*const IN[4])(void)={flight_in,race_in,crowd_in,battle_in},(*const DO[4])(void)={flight,race,crowd,battle},(*const OUT[4])(void)={flight_out,race_out,crowd_out,battle_out}; u32 begin,next,busy=0,mark,i,f,worst=FULL; rs=n*7919+1; IN[n](); step=0; stage_clear(RGB(0,0,0)); stage_show(); wait_until(stage_time()+400000); begin=next=mark=stage_time();
	for (;step<STEPS;++step) { u32 t=stage_time(); DO[n](); noises(); OUT[n](); stage_finish(); busy+=stage_time()-t; /* stage_show gives every step its fixed time; who is late goes on at once and isn't made up for */ stage_show(); if (step%RATE==RATE-1) { t=stage_time(); f=(u32)(RATE*10*1000/((t-mark)/1000+1)); mark=t; if (step>RATE&&f<worst) worst=f; } }
	i=(stage_time()-begin)/1000; fps[n]=(STEPS*10000u+i/2)/(i?i:1); if (fps[n]>FULL) fps[n]=FULL; low[n]=worst+3>FULL?FULL:worst; could[n]=STEPS*1000u/(busy/1000+1);
	for (i=0;i<nact;++i) { check=(check<<5|check>>27)^(u32)ax[i]; check=check*31+(u32)ay[i]+(u32)az[i]; check=(check<<7|check>>25)+(u32)vx[i]+timer[i]+hit[i]; } check+=(u32)px; check^=(u32)pz<<8; }
#define WHITE 0xFFFFFFFFu
#define YELLOW 0xFF40D0FFu
#define BLUE 0xFFFFD050u
#define GREY 0xFFB0A090u
static void page_open(void) { stage_clear(RGB(16,24,40)); signs(); } static void page_close(void) { stage_show(); }
static void title(void) { page_open(); text(320-sizeof TITLE*8+8,40,TITLE,YELLOW,1); text(48,120,"FOUR SCENES, 10 SECONDS EACH.",WHITE,1); text(48,155,"IT PLAYS BY ITSELF,",WHITE,1); text(48,190,"NOTHING TO PRESS.",WHITE,1); text(48,250,"TAKE THE TIME WITH A WATCH FROM",BLUE,1); text(48,285,"THE FIRST SCENE TO THE RESULT PAGE.",BLUE,1); text(48,420,"VERSION",GREY,1); number(192,420,VERSION,0,WHITE); page_close(); }
static void result(void) { u32 i; page_open(); text(320-sizeof TITLE*8+8,20,TITLE,YELLOW,1); text(24,70,"SCENE     GAME FPS  LOWEST  COULD DO",GREY,1); for (i=0;i<4;++i) { int y=105+i*32; text(24,y,NAME[i],WHITE,1); number(312,y,fps[i],1,WHITE); number(440,y,low[i],1,WHITE); number(600,y,could[i],0,BLUE); } text(24,245,"AT FULL SPEED THIS RUN LASTS",GREY,1); number(556,245,(total+50)/100,1,YELLOW); text(24,277,"SECONDS. YOUR SPEED IN PER CENT =",GREY,1); number(88,309,(total+5)/10,0,YELLOW); text(104,309,"/ SECONDS BY WATCH",YELLOW,1); text(24,354,"SAME RUN CHECK",WHITE,1); hex(264,354,check,WHITE); text(24,386,check==EXPECT?"AS IT SHOULD BE":"DIFFERENT!",check==EXPECT?0xFF80E060u:0xFF5060FFu,1); text(24,430,"VERSION",GREY,1); number(168,430,VERSION,0,WHITE); page_close(); }
void game(void) { u32 i;
#ifdef HOST
	for (i=0;i<1024;++i) { fs[i]=sinf(i*F(6.28318531)/1024); SINE[i]=(s16)lrintf(fs[i]*4096); }
	host_table(0,fs,sizeof fs); host_table(1,SINE,sizeof SINE); land_make(); host_table(2,hmap,sizeof hmap); road_make(); host_table(3,road,sizeof road); pictures(); music(); models(); land_models(); yard_make(); road_models(); figures(); stage_tune(tune,BARS*2,boom,12000);
#endif
	stage_play(); title(); { u32 t=stage_time(); if (PART>=0) for (;;) scene(PART); wait_until(t+4000000); } { u32 t=stage_time(); for (i=0;i<4;++i) scene(i); total=(stage_time()-t)/1000; } stage_quiet(); result(); }
#ifdef HOST
u32 host_check(void) { return check; }
#endif
