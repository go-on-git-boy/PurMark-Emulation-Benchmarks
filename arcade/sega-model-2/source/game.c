/* The game of our PC 3D benchmark for Sega Model 2, whose geometry chip turns and lights the models and whose drawing chip sorts whole polygons; all models and pictures are in ROM (made by host.h with this same file). The processor is slow, so there are fewer things than on the newer boards: four scenes that always play the same, laid out in 640 by 480 points. The rules of the scenes use whole numbers only */
#include "g.h"
#include "font.h"
#if defined(HOST) || !defined(PART)
#undef PART
#define PART -1
#endif
#define VERSION 1
#ifndef EXPECT
#define EXPECT 0x93586158u
#endif
#define STEPS 300
#define RATE 30
#define FULL 288 /* 57.5 pictures a second, two for each step */
#ifndef HOST
void* memset(void* d,int c,unsigned n) { u8* p=d; while (n--) *p++=c; return d; }
void* memcpy(void* d,const void* s,unsigned n) { u8* p=d; const u8* q=s; while (n--) *p++=*q++; return d; }
#endif
/* ---- numbers */
static s32 SINE[1024]; static float fs[1024];
#define sn(a) (SINE[(a)&1023])
#define cs(a) (SINE[((a)+256)&1023])
static float fsn(float a) { return fs[(s32)(a*1024.f+65536.f)&1023]; } static float fcs(float a) { return fsn(a+.25f); }
static float root(float x) { return __builtin_sqrtf(x); }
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
	EACH { s32 a=x-128,b=y-128; d=255-(a*a+b*b)/62; n=noise(x,y,5,8); d=d<0?0:d*(n+128)>>8; P=0xFFFFFFu|(u32)cut(d,0,255)<<24; if (d<0) P=0; } send(T_SMOKE,1);
	for (n=0;n<65536;++n) pic[n]=0xFFFFFF; for (n=0;n<64;++n) for (y=0;y<24;++y) for (x=0;x<16;++x) if (font[n][y>>1]>>(x>>1)&1) pic[(n>>4)*32*256+(y+4)*256+(n&15)*16+x]=0xFFFFFFFFu; /* a square with nothing but white for plain areas */ for (y=192;y<256;++y) for (x=0;x<64;++x) pic[y*256+x]=0xFFFFFFFFu; send(T_SIGNS,1);
	EACH { n=rough(x,y); P=mix(RGB(170,150,120),RGB(236,222,196),n); { s32 a=x&63,b=y&63; if (a>14&&a<50&&b>12&&b<52) P=(a<18||a>46||b<16||b>48||(a>30&&a<34))?RGB(110,70,40):mix(RGB(30,44,70),RGB(70,96,130),(a+b)*2); } if (y>246) P=RGB(90,80,72); } send(T_HOUSE,0); }

#undef P
#undef EACH
#endif
/* ---- points through matrices */
typedef struct { float m[12]; } Mat; /* right, up, forward, place, three numbers each */

 static Mat eye; static float ex,ey,ez;
enum { SKY=1,SHIP,CRYSTAL,TREE,HOUSE,ROOF,CELL,WALL_A,WALL_B,WALL_C,ROBOT,ALL_MODELS=ROBOT+16 }; /* the robots with 16 places of their arms */
enum { LAND=0,WATER=1024,YARD,YARDWALL=YARD+36,SHADOW=YARDWALL+4,STREET,GROUNDS=STREET+48,CARMODEL=GROUNDS+48,FIGURE=CARMODEL+6,ALL_LANDS=FIGURE+160 }; /* figures: 5 colours, on the ground or jumping, 16 places of arms and legs */
static V out[4800]; static float lx=.45f,ly=.78f,lz=-.43f,soft=.42f; static u32 tris; /* where the light comes from */
static void put(Mat* m,float x,float y,float z,float yaw,float pitch,float roll,float s) { float a=fsn(yaw),b=fcs(yaw),c=fsn(pitch),d=fcs(pitch),e=fsn(roll),f=fcs(roll); float r[3]={b,0,-a},u[3]={a*c,d,b*c},w[3]={a*d,-c,b*d}; int i; for (i=0;i<3;++i) { m->m[i]=(r[i]*f+u[i]*e)*s; m->m[3+i]=(u[i]*f-r[i]*e)*s; m->m[6+i]=w[i]*s; } m->m[9]=x; m->m[10]=y; m->m[11]=z; }
static void stood(Mat* m,float x,float y,float z,float yaw,float s) { float a=fsn(yaw)*s,b=fcs(yaw)*s; m->m[0]=b; m->m[1]=0; m->m[2]=-a; m->m[3]=0; m->m[4]=s; m->m[5]=0; m->m[6]=a; m->m[7]=0; m->m[8]=b; m->m[9]=x; m->m[10]=y; m->m[11]=z; }
static void light(void); static void look(float x,float y,float z,float yaw,float pitch,float roll) { ex=x; ey=y; ez=z; put(&eye,x,y,z,yaw,pitch,roll,1); light(); }
static void over(Mat* r,const Mat* a,const Mat* b) { int i,k; Mat t; for (i=0;i<4;++i) for (k=0;k<3;++k) t.m[i*3+k]=a->m[i*3]*b->m[k]+a->m[i*3+1]*b->m[3+k]+a->m[i*3+2]*b->m[6+k]+(i==3?b->m[9+k]:0); *r=t; } /* a first, then b */
static void view(V* v,float x,float y,float z) { x-=ex; y-=ey; z-=ez; v->x=x*eye.m[0]+y*eye.m[1]+z*eye.m[2]; v->y=x*eye.m[3]+y*eye.m[4]+z*eye.m[5]; v->z=x*eye.m[6]+y*eye.m[7]+z*eye.m[8]; }
/* could anything of a ball be on the screen? */
static int seen(float x,float y,float z,float r) { float a,b; x-=ex; y-=ey; z-=ez; a=x*eye.m[6]+y*eye.m[7]+z*eye.m[8]; if (a<-r) return 0; b=x*eye.m[0]+y*eye.m[1]+z*eye.m[2]; if (b<0) b=-b; if (b-r*1.28f>=a*.77f) return 0; b=x*eye.m[3]+y*eye.m[4]+z*eye.m[5]; if (b<0) b=-b; return b-r*1.16f<a*.58f; }
static void draw(int nv,const u16* i,int ni) { stage_draw(out,nv,i,ni); }
/* the 3D chip turns, lights and draws the model itself, it only gets the place as the eye sees it */
static void seen_from(Mat* m,const Mat* w) { const float* e=eye.m; int k; float a=w->m[0],b=w->m[1],c=w->m[2],d=w->m[3],f=w->m[4],g=w->m[5],h=w->m[6],i=w->m[7],j=w->m[8],x=w->m[9]-ex,y=w->m[10]-ey,z=w->m[11]-ez;
	if (b==0&&d==0&&g==0&&i==0) for (k=0;k<3;++k,e+=3) { float p=e[0],q=e[1],r=e[2]; m->m[k]=a*p+c*r; m->m[3+k]=f*q; m->m[6+k]=h*p+j*r; m->m[9+k]=x*p+y*q+z*r; } else for (k=0;k<3;++k,e+=3) { float p=e[0],q=e[1],r=e[2]; m->m[k]=a*p+b*q+c*r; m->m[3+k]=d*p+f*q+g*r; m->m[6+k]=h*p+i*q+j*r; m->m[9+k]=x*p+y*q+z*r; } }
static void mesh(int id,const Mat* w,u32 tint,float bright) { Mat m; float r=(tint&255)*bright,g=(tint>>8&255)*bright,b=(tint>>16&255)*bright;
	seen_from(&m,w);
	stage_mesh(id,m.m,RGB(cut((s32)r,0,255),cut((s32)g,0,255),cut((s32)b,0,255))); }
static void light(void) { stage_light(lx*eye.m[0]+ly*eye.m[1]+lz*eye.m[2],lx*eye.m[3]+ly*eye.m[4]+lz*eye.m[5],lx*eye.m[6]+ly*eye.m[7]+lz*eye.m[8],soft); }
/* ---- models: only the maker has them, the game knows their numbers */
#ifdef HOST
typedef struct { P3* p; u16* i; int np,ni,id; } Mesh; static P3 store[60000]; static u16 istore[240000]; static int nstore,nistore;
static void open_mesh(Mesh* q) { q->p=store+nstore; q->i=istore+nistore; q->np=q->ni=q->id=0; } static void close_mesh(Mesh* q) { nstore+=q->np; nistore+=q->ni; }
static int point(Mesh* q,float x,float y,float z,float nx,float ny,float nz,float s,float t) { float l=1/root(nx*nx+ny*ny+nz*nz+1e-6f); q->p[q->np]=(P3){x,y,z,nx*l,ny*l,nz*l,s,t}; return q->np++; }
static void three(Mesh* q,int a,int b,int c) { u16* i=q->i+q->ni; i[0]=a; i[1]=b; i[2]=c; q->ni+=3; } static void four(Mesh* q,int a,int b,int c,int d) { three(q,a,b,c); three(q,a,c,d); }
/* a box that may be narrower above (k), its faces in clock order seen from outside */
static void box(Mesh* q,float x,float y,float z,float w,float h,float d,float k,float kd,float u) { static const s8 F[6][5]={{0,1,5,4,0},{1,3,7,5,1},{3,2,6,7,2},{2,0,4,6,3},{4,5,7,6,4},{2,3,1,0,5}}; static const s8 N[6][3]={{0,0,-1},{1,0,0},{0,0,1},{-1,0,0},{0,1,0},{0,-1,0}}; int f,j; for (f=0;f<6;++f) { int a[4]; for (j=0;j<4;++j) { int c=F[f][j]; float top=c&4?1:0,kx=top?k:1,kz=top?kd:1; a[j]=point(q,x+(c&1?w:-w)*kx,y+top*h,z+(c&2?d:-d)*kz,N[f][0],N[f][1]+(f<4?(1-k)*.5f:0),N[f][2],(j==1||j==2)?u:0,j<2?u:0); } four(q,a[0],a[3],a[2],a[1]); } }
/* a round thing along y: n rings of given size, m sides */
static void lathe(Mesh* q,float x,float z,const float* yr,int n,int m,float u) { int i,j,b=q->np; for (i=0;i<n;++i) for (j=0;j<=m;++j) { float a=j/(float)m,s=fsn(a),c=fcs(a),r=yr[i*2+1],e=i?yr[i*2]-yr[i*2-2]:yr[2]-yr[0],g=i?yr[i*2-1]-r:r-yr[3]; point(q,x+s*r,yr[i*2],z+c*r,s*e,g,c*e,a*u,yr[i*2]*u*.5f); } for (i=0;i<n-1;++i) for (j=0;j<m;++j) { int p=b+i*(m+1)+j; four(q,p,p+1,p+m+2,p+m+1); } }
static Mesh mSHIP,mCAR,mWHEELS,mGLASSES,mTREE,mHOUSE,mROOF,mBODY,mHEAD,mLIMB,mCRYSTAL,mROBOT,mARM;
/* another model added to one, turned and moved */
static void join(Mesh* q,const Mesh* b,const Mat* a) { int i,k=q->np; for (i=0;i<b->np;++i) { P3 p=b->p[i],o=p; if (a) { o.x=p.x*a->m[0]+p.y*a->m[3]+p.z*a->m[6]+a->m[9]; o.y=p.x*a->m[1]+p.y*a->m[4]+p.z*a->m[7]+a->m[10]; o.z=p.x*a->m[2]+p.y*a->m[5]+p.z*a->m[8]+a->m[11]; } q->p[q->np++]=o; } for (i=0;i<b->ni;++i) q->i[q->ni++]=b->i[i]+k; }
static void check_number(int a,int b) { if (a!=b) { __builtin_printf("model %d got number %d\n",a,b); __builtin_exit(1); } }
static void made(int id,Mesh* q,int t,int how) { stage_state(t,how); check_number(id,stage_model(q->p,q->i,q->ni,255)); }
static Mesh cell,side,joint;
static void models(void) { int i; Mesh* q;
	open_mesh(q=&mSHIP); { static const float P[][3]={{0,0,3.2f},{.7f,.1f,.4f},{0,.9f,-.6f},{-.7f,.1f,.4f},{0,-.35f,0},{3.4f,-.1f,-1.6f},{.8f,.1f,-1.9f},{-3.4f,-.1f,-1.6f},{-.8f,.1f,-1.9f},{0,.5f,-2.2f},{0,1.9f,-2.6f},{0,-.3f,-2.f}}; static const u8 T[][3]={{0,2,1},{0,3,2},{0,1,4},{0,4,3},{1,5,4},{1,6,5},{3,4,7},{3,7,8},{1,2,6},{3,8,2},{2,9,6},{2,8,9},{4,5,11},{5,6,11},{4,11,7},{7,11,8},{6,9,11},{8,11,9},{2,10,9},{2,9,10}}; for (i=0;i<20;++i) { const float *a=P[T[i][0]],*b=P[T[i][1]],*c=P[T[i][2]]; float ux=b[0]-a[0],uy=b[1]-a[1],uz=b[2]-a[2],wx=c[0]-a[0],wy=c[1]-a[1],wz=c[2]-a[2],nx=uy*wz-uz*wy,ny=uz*wx-ux*wz,nz=ux*wy-uy*wx; int k=point(q,a[0],a[1],a[2],nx,ny,nz,a[0]*.3f,a[2]*.3f); point(q,b[0],b[1],b[2],nx,ny,nz,b[0]*.3f,b[2]*.3f); point(q,c[0],c[1],c[2],nx,ny,nz,c[0]*.3f,c[2]*.3f); three(q,k,k+1,k+2); } } close_mesh(q);
	open_mesh(q=&mCAR); box(q,0,.35f,0,.95f,.5f,2.1f,.94f,.96f,1); box(q,0,.85f,-.25f,.86f,.12f,1.25f,.95f,.95f,.5f); box(q,0,1.32f,-.35f,.66f,.1f,.7f,.9f,.9f,.5f); box(q,0,.95f,-2.05f,.9f,.1f,.2f,1,1,.3f); close_mesh(q);
	open_mesh(q=&mGLASSES); box(q,0,.93f,-.3f,.82f,.42f,1.1f,.8f,.62f,.3f); close_mesh(q);
	open_mesh(q=&mWHEELS); for (i=0;i<4;++i) { int j,b=q->np; float x=i&1?.9f:-.9f,z=i&2?1.35f:-1.35f; for (j=0;j<10;++j) { float a=j*.1f,s=fsn(a)*.4f,c=fcs(a)*.4f; point(q,x-.14f,.4f+s,z+c,0,s,c,0,a*4); point(q,x+.14f,.4f+s,z+c,0,s,c,.2f,a*4); } for (j=0;j<10;++j) { int k=(j+1)%10; four(q,b+j*2,b+j*2+1,b+k*2+1,b+k*2); } for (j=1;j<9;++j) { three(q,b,b+j*2,b+j*2+2); three(q,b+1,b+j*2+3,b+j*2+1); } } close_mesh(q);
	open_mesh(q=&mTREE); for (i=0;i<3;++i) { float a=i/6.f,s=fsn(a)*1.9f,c=fcs(a)*1.9f; int k=point(q,-c,0,-s,0,1,0,0,.98f); point(q,-c,5,-s,0,1,0,0,.01f); point(q,c,5,s,0,1,0,1,.01f); point(q,c,0,s,0,1,0,1,.98f); four(q,k,k+1,k+2,k+3); } close_mesh(q);
	open_mesh(q=&mHOUSE); box(q,0,0,0,4,5,3.4f,1,1,1); close_mesh(q); open_mesh(q=&mROOF); box(q,0,5,0,4.6f,2.6f,4,.55f,.05f,2); close_mesh(q);
	{ static const float A[]={-.1f,.22f,.25f,.42f,.6f,.46f,1.f,.36f,1.15f,.14f},B[]={0,.12f,.12f,.34f,.34f,.42f,.58f,.34f,.7f,.05f},C[]={.06f,.12f,-.4f,.1f,-.8f,.13f,-.92f,.03f}; open_mesh(q=&mBODY); lathe(q,0,0,A,5,10,1); close_mesh(q); open_mesh(q=&mHEAD); lathe(q,0,0,B,5,10,1); box(q,-.24f,.55f,0,.1f,.34f,.06f,.2f,.5f,.2f); box(q,.24f,.55f,0,.1f,.34f,.06f,.2f,.5f,.2f); close_mesh(q); open_mesh(q=&mLIMB); lathe(q,0,0,C,4,6,.6f); /* made downward, so its inside is out */ for (i=0;i<q->ni;i+=3) { u16 t=q->i[i]; q->i[i]=q->i[i+1]; q->i[i+1]=t; } for (i=0;i<q->np;++i) { q->p[i].nx=-q->p[i].nx; q->p[i].nz=-q->p[i].nz; } close_mesh(q); }
	{ static const float A[]={-1,.02f,0,.55f,1,.02f}; open_mesh(q=&mCRYSTAL); lathe(q,0,0,A,3,6,1); close_mesh(q); }
	open_mesh(q=&mROBOT); box(q,0,1.1f,0,.62f,.95f,.4f,1.12f,1.05f,1); box(q,0,2.12f,0,.34f,.42f,.32f,.85f,.85f,.5f); box(q,-.34f,0,0,.2f,1.1f,.26f,.8f,.8f,.5f); box(q,.34f,0,0,.2f,1.1f,.26f,.8f,.8f,.5f); box(q,0,2.5f,0,.03f,.45f,.03f,1,1,.1f); box(q,0,1.35f,.44f,.3f,.34f,.06f,1,1,.3f); close_mesh(q); open_mesh(q=&mARM); box(q,0,-.75f,0,.13f,.85f,.15f,1.2f,1.2f,.4f); box(q,0,-.95f,.1f,.17f,.24f,.36f,1,1,.3f); close_mesh(q); 
	/* the sky, all around */ open_mesh(q=&cell); { int j; for (j=0;j<3;++j) for (i=0;i<=24;++i) { static const float H[3]={-20,22,95},R[3]={100,100,40}; float a=i/24.f; point(q,fsn(a)*R[j],H[j],fcs(a)*R[j],0,1,0,a*3,j==0?.98f:j==1?.72f:.02f); } for (j=0;j<2;++j) for (i=0;i<24;++i) { int p=j*25+i; four(q,p,p+1,p+26,p+25); } } close_mesh(q); made(SKY,q,T_SKY,NOFOG|NODEPTH|BOTHSIDES);
	made(SHIP,&mSHIP,T_PLATE,0); made(CRYSTAL,&mCRYSTAL,T_PLATE,0); made(TREE,&mTREE,T_TREE,HOLES|BOTHSIDES); made(HOUSE,&mHOUSE,T_HOUSE,0); made(ROOF,&mROOF,T_WALL,0);
	/* the maze: a floor with its ceiling, and walls 4 paces wide and high, each cut in 2 by 2 */ open_mesh(q=&cell); for (i=0;i<8;++i) { float x=(i&1)*2-2,z=(i>>1&1)*2-2,y=i<4?0:4; int k=q->np,j; for (j=0;j<4;++j) { int a=i<4?j:3-j; float X=x+(a==2||a==3?2:0),Z=z+(a==1||a==2?2:0); point(q,X,y,Z,0,i<4?1:-1,0,(X+2)*.25f,(Z+2)*.25f); } four(q,k,k+1,k+2,k+3); } close_mesh(q); made(CELL,q,T_PLATE,0);
	open_mesh(q=&side); for (i=0;i<4;++i) { float x=(i&1)*2-2,y=(i>>1)*2; int k=q->np,j; for (j=0;j<4;++j) { float X=x+(j==2||j==3?2:0),Y=y+(j==1||j==2?2:0); point(q,X,Y,0,0,0,-1,(X+2)*.25f,1-Y*.25f); } four(q,k,k+1,k+2,k+3); } close_mesh(q); made(WALL_A,q,T_WALL,0); made(WALL_B,q,T_PLATE,0); made(WALL_C,q,T_HOUSE,0);
	for (i=0;i<16;++i) { float s=fsn(i/16.f); Mat a; open_mesh(q=&joint); join(q,&mROBOT,0); put(&a,.84f,1.9f,0,0,s*.08f,0,1); join(q,&mARM,&a); put(&a,-.84f,1.9f,0,0,-s*.08f,0,1); join(q,&mARM,&a); close_mesh(q); made(ROBOT+i,q,T_PLATE,0); } }

#endif
/* ---- things that always face the eye, gathered and drawn together */
static u16 quads[6*1024]; static int nq;
static void card(float x,float y,float z,float w,float h,float s0,float t0,float s1,float t1,u32 c) { V m; z-=ez; x-=ex; y-=ey; m.z=x*eye.m[6]+y*eye.m[7]+z*eye.m[8]; if (m.z<NEAR*2||m.z>140) return; m.x=x*eye.m[0]+y*eye.m[1]+z*eye.m[2]; m.y=x*eye.m[3]+y*eye.m[4]+z*eye.m[5]; stage_card(m.x,m.y,m.z,w,h,s0>.5f,c); }
/* a glow that never covers more than a part of the picture, however near it is */
static void glow(float x,float y,float z,float r,u32 c) { V m; view(&m,x,y,z); if (r>m.z*.2f) r=m.z*.2f; card(x,y,z,r,r,0,0,1,1,c); }
static void cards(void) { if (nq) draw(nq*4,quads,nq*6); nq=0; }
/* flat things on the glass, in points of the screen */
static void flat(float x0,float y0,float x1,float y1,float s0,float t0,float s1,float t1,u32 c) { V* o=out+nq*4; float k=1/FOCUS; if (nq>=1000) return; x0=(x0-320)*k; x1=(x1-320)*k; y0=(240-y0)*k; y1=(240-y1)*k; o[0]=(V){x0,y1,1,s0,t1,c}; o[1]=(V){x0,y0,1,s0,t0,c}; o[2]=(V){x1,y0,1,s1,t0,c}; o[3]=(V){x1,y1,1,s1,t1,c}; ++nq; }
static void area(float x,float y,float w,float h,u32 c) { flat(x,y,x+w,y+h,.1f,.85f,.12f,.87f,c); }
static void text(float x,float y,const char* t,u32 c,float k) { for (;*t;++t,x+=16*k) { u32 n=(u32)(*t-32)&63; float s=(n&15)/16.f,v=(n>>4)/8.f; if (n) flat(x,y,x+16*k,y+32*k,s,v,s+1/16.f,v+1/8.f,c); } }
static void number(float x,float y,u32 v,int point,u32 c) { char b[14]; int n=13,k=0; b[13]=0; do { b[--n]='0'+v%10; v/=10; if (++k==point) b[--n]='.'; } while (v||k<=point); text(x-(13-n)*16,y,b+n,c,1); }
static void hex(float x,float y,u32 v,u32 c) { char b[9]; int i=8; b[8]=0; while (i) { b[--i]="0123456789ABCDEF"[v&15]; v>>=4; } text(x,y,b,c,1); }
static void signs(void) { stage_state(T_SIGNS,GLASS|NOFOG|NODEPTH|BOTHSIDES); }
static const char* const NAME[4]={"FLIGHT","RACE","CROWD","BATTLE"}; static u32 step;
#ifdef COUNT
int printf(const char*,...);
#endif
static void hud(int n) {
	int i;
#ifdef COUNT
	if (step%50==49) printf("%s %u: %u\n",NAME[n],step,tris); tris=0;
#endif
	 signs(); area(16,436,132,30,0xA0281810u); text(24,435,NAME[n],0xFFFFFFFFu,1); for (i=0;i<10;++i) area(440+i*18,444,14,14,step>=(u32)i*STEPS/10?0xFF40D0FFu:0xA0705040u); cards(); }
static void sky(u32 c) { Mat m; int k; stage_clear(RGB(178,206,240)); stage_state(T_SKY,NOFOG|NODEPTH|BOTHSIDES); for (k=0;k<3;++k) { m.m[k]=eye.m[k*3]; m.m[3+k]=eye.m[k*3+1]; m.m[6+k]=eye.m[k*3+2]; m.m[9+k]=0; } soft=1; light(); stage_mesh(SKY,m.m,c); soft=.42f; light(); stage_state(T_GROUND,0); }

/* ---- the players */
#ifndef SHIPS
#define SHIPS 82
#endif
#ifndef CLOUDS
#define CLOUDS 30
#endif
#ifndef CARS
#define CARS 26
#endif
#ifndef BESIDE
#define BESIDE 144
#endif
#ifndef FOLK
#define FOLK 60
#endif
#ifndef BITS
#define BITS 130
#endif
#ifndef BLOW
#define BLOW .75f
#endif
#ifndef MAX
#define MAX 700
#endif
static s32 ax[MAX],ay[MAX],az[MAX],vx[MAX],vy[MAX],vz[MAX],px,py,pz,yaw,bend; static u32 kind[MAX],timer[MAX],hit[MAX],nact,turn; static volatile u32 fx;
#define U (1/256.f)

/* FLIGHT: over mountains and water. The land is 128 by 128 squares of 4 paces and repeats */
#define HM(x,z) hmap[(z)&127][(x)&127]
static s16 hmap[128][128];
static s32 ground(s32 x,s32 z) { s32 i=x>>10,j=z>>10,a=x&1023,b=z&1023; return ((HM(i,j)*(1024-a)+HM(i+1,j)*a>>10)*(1024-b)+(HM(i,j+1)*(1024-a)+HM(i+1,j+1)*a>>10)*b)>>10; }
static void land_make(void) { s32 x,y; for (y=0;y<128;++y) for (x=0;x<128;++x) { s32 n=noise(x,y,5,4)*6+noise(x,y,4,8)*5+noise(x,y,3,16)*2+noise(x,y,2,32); n-=1640; hmap[y][x]=n<0?n*2:n*n/90+n*3; }
}
#ifdef HOST
static u32 lit[128][128]; static u16 gi[8*8*6];
/* the land and the water of a block of 4 by 4 squares, around its middle; what lies under water is left out */
static u16 some[4*4*6],all[4*4*6]; static void land_models(void) { s32 b,x,z,y; int n; V* o;
	for (y=0;y<128;++y) for (x=0;x<128;++x) { s32 h=HM(x,y),a=HM(x-1,y)-HM(x+1,y),b=HM(x,y-1)-HM(x,y+1),l=cut(170+(a*3-b*2)/28,70,255); u32 c=h<180?RGB(236,220,160):h<2600?RGB(120,210,100):h<5200?RGB(150,180,110):h<7600?RGB(190,170,150):RGB(255,255,255); l=cut(l+(s32)hash(x,y)/12-10,60,255); lit[y][x]=RGB((c&255)*l>>8,(c>>8&255)*l>>8,(c>>16&255)*l>>8); }
	for (y=0;y<8;++y) for (x=0;x<8;++x) { u16* i=gi+(y*8+x)*6; u16 p=y*9+x; i[0]=p; i[1]=p+9; i[2]=p+10; i[3]=p; i[4]=p+10; i[5]=p+1; } for (z=0;z<4;++z) for (x=0;x<4;++x) { u16* i=all+(z*4+x)*6; u16 p=z*5+x; i[0]=p; i[1]=p+5; i[2]=p+6; i[3]=p; i[4]=p+6; i[5]=p+1; }
	stage_state(T_GROUND,0); for (b=0;b<1024;++b) { s32 bx=(b&31)*4,bz=(b>>5)*4; o=out; n=0; for (z=0;z<5;++z) for (x=0;x<5;++x,++o) { s32 h=HM(bx+x,bz+z); o->x=(x-2)*4.f; o->z=(z-2)*4.f; o->y=(h<0?0:h)*U; o->s=x*.25f; o->t=z*.25f; o->c=lit[(bz+z)&127][(bx+x)&127]; }
		for (x=0;x<16;++x) { const u16* i=all+x*6; s32 h=0,k; for (k=0;k<4;++k) { static const u8 K[4]={0,1,2,5}; int p=i[K[k]]; if (HM(bx+p%5,bz+p/5)>0) h=1; } if (h) for (k=0;k<6;++k) some[n++]=i[k]; } check_number(LAND+b,stage_land(out,some,n)); }
	stage_state(T_WATER,0); o=out; for (z=0;z<5;++z) for (x=0;x<5;++x,++o) { o->x=(x-2)*4.f; o->z=(z-2)*4.f; o->y=-.05f; o->s=x*.25f; o->t=z*.25f; o->c=0xFFFFFFFFu; } check_number(WATER,stage_land(out,all,sizeof all/2)); }
#endif
/* a model with its own colours stands at x, y, z, turned by yaw */
static void stand(int id,float x,float y,float z,float yaw,int s) { Mat w,m; int i,k; if (yaw!=0) { put(&w,x-ex,y-ey,z-ez,yaw,0,0,1); for (i=0;i<4;++i) for (k=0;k<3;++k) m.m[i*3+k]=w.m[i*3]*eye.m[k*3]+w.m[i*3+1]*eye.m[k*3+1]+w.m[i*3+2]*eye.m[k*3+2]; } else { x-=ex; y-=ey; z-=ez; for (k=0;k<3;++k) { const float* e=eye.m+k*3; m.m[k]=e[0]; m.m[3+k]=e[1]; m.m[6+k]=e[2]; m.m[9+k]=x*e[0]+y*e[1]+z*e[2]; } } stage_put(id,m.m,s); }
/* the same for one that is turned as it likes */ static void own(int id,const Mat* w) { Mat m; seen_from(&m,w); stage_put(id,m.m,0); }
static void flight_in(void) { u32 i; px=20<<10; pz=40<<10; py=40<<8; yaw=0; bend=0; nact=SHIPS+CLOUDS; for (i=0;i<nact;++i) { kind[i]=i<SHIPS?0:1; ax[i]=(s32)(rnd()%40000)-20000; ay[i]=i<SHIPS?(s32)(rnd()%9000)-3000:(s32)(rnd()%6000)+6000; az[i]=4000+rnd()%22000; vx[i]=(s32)(rnd()%121)-60; vy[i]=(s32)(rnd()%41)-20; vz[i]=(s32)(rnd()%161)-80; timer[i]=rnd(); hit[i]=0; } }
static void flight(void) { u32 i,k; s32 d,m; bend+=(sn(step*4)/16-bend)/8; yaw=(yaw+bend/24)&65535; m=yaw>>6; px+=sn(m)*300>>12; pz+=cs(m)*300>>12; d=ground(px,pz); for (k=1;k<9;++k) { s32 h=ground(px+sn(m)*k/2,pz+cs(m)*k/2); if (h>d) d=h; } if (d<0) d=0; d+=4600; py+=(d-py)/(d>py?10:24);
	for (i=0;i<nact;++i) { timer[i]+=9; if (kind[i]) { az[i]-=300; if (az[i]<800) { az[i]+=26000; ax[i]=(s32)(rnd()%40000)-20000; } continue; } ax[i]+=vx[i]+(sn(timer[i])>>6); ay[i]+=vy[i]; az[i]+=vz[i]; d=az[i]/2+2000; if (ax[i]>d) vx[i]=-(s32)(20+(rnd()&63)); if (ax[i]<-d) vx[i]=20+(rnd()&63); if (ay[i]>5000) vy[i]=-(s32)(5+(rnd()&15)); if (ay[i]<-2200) vy[i]=5+(rnd()&15); if (az[i]<2600) vz[i]=20+(rnd()&63); if (az[i]>22000) vz[i]=-(s32)(20+(rnd()&63));
		for (k=i+1;k<SHIPS;++k) { d=az[i]-az[k]; if (d>900||d<-900) continue; d=ax[i]-ax[k]; if (d>1400||d<-1400) continue; d=ay[i]-ay[k]; if (d>700||d<-700||hit[i]||hit[k]) continue; d=vx[i]; vx[i]=vx[k]; vx[k]=d; d=vy[i]; vy[i]=vy[k]; vy[k]=d; hit[i]=hit[k]=24; fx=1; } if (hit[i]) --hit[i]; } }
static void flight_out(void) { s32 i,j,x,z,cx=px>>10,cz=pz>>10; float Y=yaw/65536.f,S=fsn(Y),C=fcs(Y); (void)x; (void)z; look(px*U,py*U,pz*U,Y,.045f,-bend/9000.f); stage_fog(RGB(178,206,240),45,112); sky(0xFFFFFFFFu); stage_state(T_GROUND,0);
	for (j=-7;j<=7;++j) for (i=-7;i<=7;++i) { s32 bx=(cx&~3)+i*4,bz=(cz&~3)+j*4; float mx=bx*4.f+8,mz=bz*4.f+8; if (!seen(mx,HM(bx+2,bz+2)*U,mz,18)) continue; stage_order(2); stand(WATER,mx,0,mz,0,step&255); stage_order(1); stand(LAND+((bz>>2&31)<<5|(bx>>2&31)),mx,0,mz,0,0); }
	stage_state(T_PLATE,0); for (i=0;i<SHIPS;++i) { static const u32 T[4]={RGB(255,120,110),RGB(130,190,255),RGB(255,220,110),RGB(150,240,150)}; Mat m; float a=ax[i]*U,b=az[i]*U; float X=ex+a*C+b*S,Z=ez-a*S+b*C,H=ey+ay[i]*U-6; if (!seen(X,H,Z,4)) continue; put(&m,X,H,Z,Y+vx[i]*.0012f,-vy[i]*.002f,-vx[i]*.0025f,1); mesh(SHIP,&m,hit[i]&2?0xFFFFFFFFu:T[i&3],1.25f); }
	stage_state(T_SMOKE,GLASS|NOWRITE); for (i=SHIPS;i<(s32)nact;++i) { float a=ax[i]*U,b=az[i]*U,k=6+(i&3)*2; card(ex+a*C+b*S,ey+ay[i]*U-10,ez-a*S+b*C,k*1.6f,k,(i&1),0,1-(i&1),1,0xB0FFFFFFu); } cards();
	stage_state(T_SMOKE,GLOW|NOFOG|NOWRITE); for (i=0;i<SHIPS;++i) { float a=ax[i]*U,b=az[i]*U-2.2f; card(ex+a*C+b*S,ey+ay[i]*U-5.8f,ez-a*S+b*C,.8f,.8f,0,0,1,1,hit[i]?0xFF60FFFFu:0xFF3080FFu); if (hit[i]>8) glow(ex+a*C+b*S,ey+ay[i]*U-5.8f,ez-a*S+b*C,(28-hit[i])*.11f,0xFF1050C0u); } cards(); hud(0); }

/* RACE: a road through hills, with trees, houses and 16 cars */
#define SEG 112
#define ROWS (48*8) /* the whole way, in rows of 2 paces */
static float wx[ROWS+1],wy[ROWS+1],wz[ROWS+1],wa[ROWS+1],*rx,*ry,*rz,*ra;
static s32 curve(s32 k) { return (sn(k*5)+sn(k*3+200))>>5; } static float rise(s32 k) { return (fsn(k*.0123f)+fsn(k*.0071f+.3f))*3.2f; }
static void road_make(void) { s32 i; float X=0,Z=0,A=0; for (i=0;i<=ROWS;++i) { wx[i]=X; wz[i]=Z; wa[i]=A; wy[i]=rise(i); X+=fsn(A)*2; Z+=fcs(A)*2; A+=curve(i)*.000016f; } }
#ifdef HOST
/* the street and the ground beside it, in pieces of 8 rows; then the cars in their colours */
static void coloured(int id,const Mesh* const* q,const u32* c,int n) { int i,k,np=0,ni=0; static u16 ix[4000]; for (k=0;k<n;++k) { for (i=0;i<q[k]->ni;++i) ix[ni++]=q[k]->i[i]+np; for (i=0;i<q[k]->np;++i) { const P3* p=q[k]->p+i; out[np++]=(V){p->x,p->y,p->z,p->s,p->t,c[k]}; } } check_number(id,stage_land(out,ix,ni)); }
static void road_models(void) { s32 b,i,j; V* o; static u16 ix[8*7*6]; int n; float x,y,z;
	stage_state(T_ROAD,0); for (b=0;b<48;++b) { x=wx[b*8]; y=wy[b*8]; z=wz[b*8]; o=out; n=0; for (i=0;i<=8;++i) for (j=0;j<3;++j,++o) { int k=b*8+i; float w=(j-1)*5.4f,a=fsn(wa[k]),e=fcs(wa[k]); o->x=wx[k]+e*w-x; o->y=wy[k]-y; o->z=wz[k]-a*w-z; o->s=j*.5f; o->t=i*.125f; o->c=0xFFFFFFFFu; if (i<8&&j<2) { u16 p=i*3+j; ix[n]=p; ix[n+1]=p+3; ix[n+2]=p+4; ix[n+3]=p; ix[n+4]=p+4; ix[n+5]=p+1; n+=6; } } check_number(STREET+b,stage_land(out,ix,n)); }
	stage_state(T_GROUND,0); for (b=0;b<48;++b) { x=wx[b*8]; y=wy[b*8]; z=wz[b*8]; o=out; n=0; for (i=0;i<=8;++i) for (j=0;j<8;++j,++o) { static const float W[8]={-75,-46,-22,-5.2f,5.2f,22,46,75},HH[8]={15,7,1.2f,-.06f,-.06f,1.6f,6,17}; int k=b*8+i; float a=fsn(wa[k]),e=fcs(wa[k]),bump=(j==1||j==6)?hash(k,j)*.012f:(j==0||j==7)?noise(k*8,j*50,6,64)*.045f:0; o->x=wx[k]+e*W[j]-x; o->y=wy[k]+HH[j]+bump-y; o->z=wz[k]-a*W[j]-z; o->s=W[j]*.06f; o->t=i*.125f; { u32 l=200+(hash(k,j)>>3); o->c=(j==0||j==7)?RGB(l*3/4,l*3/4,l*2/3):RGB(l*3/5,l,l/2); } if (i<8&&j<7&&j!=3) { u16 p=i*8+j; ix[n]=p; ix[n+1]=p+8; ix[n+2]=p+9; ix[n+3]=p; ix[n+4]=p+9; ix[n+5]=p+1; n+=6; } } check_number(GROUNDS+b,stage_land(out,ix,n)); }
	stage_state(T_SKIN,LIT); for (i=0;i<6;++i) { static const u32 T[6]={RGB(80,120,255),RGB(250,220,60),RGB(90,220,110),RGB(240,240,240),0xFFFFFFFFu,RGB(255,50,50)}; const Mesh* q[3]={&mCAR,&mGLASSES,&mWHEELS}; u32 c[3]={T[i],RGB(66,88,120),RGB(40,40,44)}; coloured(CARMODEL+i,q,c,3); } }
/* a figure with its head, arms and legs */
static void figures(void) { int c,p,j; stage_state(T_SKIN,LIT); for (c=0;c<5;++c) for (p=0;p<32;++p) { static const u32 T[5]={RGB(255,150,60),RGB(90,170,255),RGB(150,230,80),RGB(240,110,200),0xFFFFFFFFu}; float s=fsn((p&15)/16.f); Mat m; Mesh part[6]; const Mesh* q[6]={&mBODY,part,part+1,part+2,part+3,part+4}; u32 k[6]={T[c],RGB(255,224,190),RGB(204,204,255),RGB(204,204,255),T[c],T[c]}; int a=nstore,b=nistore;
	put(&m,0,1.05f,.04f,s*.04f,0,0,1); open_mesh(part); join(part,&mHEAD,&m); close_mesh(part); for (j=0;j<2;++j) { float q=j?-1.f:1.f; put(&m,.18f*q,.05f,0,0,s*q*.12f,0,1); open_mesh(part+1+j); join(part+1+j,&mLIMB,&m); close_mesh(part+1+j); put(&m,.44f*q,.95f,0,0,-s*q*.14f-(p>15?.35f:0),q*.05f,.85f); open_mesh(part+3+j); join(part+3+j,&mLIMB,&m); close_mesh(part+3+j); } coloured(FIGURE+c*32+p,q,k,6); nstore=a; nistore=b; } }
#endif
static void race_in(void) { u32 i; px=0; pz=0; yaw=0; nact=CARS+BESIDE; for (i=0;i<nact;++i) { hit[i]=0; timer[i]=rnd(); vx[i]=0; if (i<CARS) { kind[i]=0; ax[i]=(s32)(rnd()%900)-450; az[i]=2048+i*(54000/CARS); vz[i]=350+rnd()%100; } else { kind[i]=i%6==0?2:1; ax[i]=(i&1?1:-1)*(s32)(kind[i]==2?2900+rnd()%900:(i&1?1500:5600)+rnd()%3400); az[i]=(i-CARS)*(61200/BESIDE); } } }
static void race(void) { u32 i,k; s32 d; pz+=440; px=sn(step*7)>>4; for (i=0;i<CARS;++i) { az[i]+=vz[i]; if (az[i]-pz<-2000) { az[i]+=54000; ax[i]=(s32)(rnd()%900)-450; } if (az[i]-pz>56000) az[i]-=54000; for (k=0;k<CARS;++k) if (k!=i) { d=az[k]-az[i]; if (d>0&&d<1500) { d=ax[k]-ax[i]; if (d>-560&&d<560) { ax[i]+=d>0?-34:34; if (!hit[i]) { hit[i]=30; fx=1; } } } } d=az[i]-pz-1920; if (d>-1100&&d<900) { d=ax[i]-px*3/5; if (d>-600&&d<600) ax[i]+=d<0?-70:70; } ax[i]=cut(ax[i],-820,820); if (hit[i]) --hit[i]; } for (;i<nact;++i) if (az[i]-pz<-1500) az[i]+=BESIDE*(61200/BESIDE); }
static void on_road(float z,float x,float* X,float* Yy,float* Z,float* A) { s32 k=(s32)(z*.5f); float f=z*.5f-k,a; if (k<0) { k=0; f=0; } if (k>=SEG) { k=SEG-1; f=1; } a=ra[k]+(ra[k+1]-ra[k])*f; *X=rx[k]+(rx[k+1]-rx[k])*f+fcs(a)*x; *Z=rz[k]+(rz[k+1]-rz[k])*f-fsn(a)*x; *Yy=ry[k]+(ry[k+1]-ry[k])*f; *A=a; }
static void race_out(void) { s32 i,j,base=pz>>9,k; static u16 ix[SEG*6*6]; int n; float part=(pz&511)/512.f,X,Z,H,A; V* o;
	rx=wx+base; ry=wy+base; rz=wz+base; ra=wa+base; on_road(part*2,px*U,&X,&H,&Z,&A); { float X2,H2,Z2,A2; on_road(part*2+10,0,&X2,&H2,&Z2,&A2); look(X,H+2.6f,Z,A+(A2-A)*.8f,-(H2-H)*.02f+.03f,0); } stage_fog(RGB(178,206,240),70,225); sky(0xFFFFFFFFu);
	for (i=base>>3;i<=(base+SEG)>>3&&i<48;++i) { float x=wx[i*8],y=wy[i*8],z=wz[i*8]; if (!seen((x+wx[i*8+8])*.5f,y+6,(z+wz[i*8+8])*.5f,80)) continue; stage_order(3); stand(GROUNDS+i,x,y,z,0,0); stage_order(2); stand(STREET+i,x,y,z,0,0); }
	stage_order(1); for (i=0;i<(s32)nact;++i) { Mat m; float z=(az[i]-pz)*U+part*2,w; if (z<-2||z>SEG*2-4) continue; on_road(z,ax[i]*U,&X,&H,&Z,&A); w=ax[i]*U; if (w<0) w=-w; if (kind[i]&&w>5.2f) H+=w<24?(w-5.2f)*.067f:1.2f+(w-24)*.2f; if (!seen(X,H+2,Z,8)) continue; stood(&m,X,H-(kind[i]?.2f:0),Z,A+(kind[i]?(timer[i]&63)*.004f:0),kind[i]==1?.9f+(timer[i]&31)*.03f:1.2f);
		if (kind[i]==2) { mesh(HOUSE,&m,0xFFFFFFFFu,1); mesh(ROOF,&m,RGB(255,190,170),1); } else if (kind[i]) mesh(TREE,&m,i&4?RGB(255,255,255):RGB(255,226,150),1.1f); else own(CARMODEL+(hit[i]&4?4:i&3),&m); }
	{ Mat m; on_road(part*2+7.5f,px*U*.6f,&X,&H,&Z,&A); put(&m,X,H,Z,A+fsn(step*.01f)*.01f,0,0,1.2f); own(CARMODEL+5,&m); }
	stage_state(T_SMOKE,GLASS|NOWRITE); for (i=0;i<CARS;++i) { float z=(az[i]-pz)*U+part*2; if (z<1||z>120) continue; on_road(z-3,ax[i]*U,&X,&H,&Z,&A); for (j=0;j<(hit[i]?6:2);++j) card(X+((j&1)*2-1)*.9f,H+.4f+j*.3f,Z-j*.5f,.5f+j*.3f,.4f+j*.25f,0,0,1,1,hit[i]?0xC0C0C8D0u:0x50B0C0C8u); } cards(); hud(1); }

/* CROWD: 64 figures with joints, which run, jump and push each other in a yard with walls */
#ifdef HOST
static void yard_make(void) { s32 i,j,k,x,z; V* o; stage_state(T_PLATE,0); for (j=0;j<6;++j) for (i=0;i<6;++i) { o=out; for (z=0;z<9;++z) for (x=0;x<9;++x,++o) { float X=i*8.f-24+x,Z=j*8.f-24+z,l=X*X+Z*Z; o->x=x-4.f; o->y=0; o->z=z-4.f; o->s=x*.25f; o->t=z*.25f; k=cut((s32)(250-l*.16f),90,250); o->c=RGB(k,k,k*9/10); } check_number(YARD+j*6+i,stage_land(out,gi,sizeof gi/2)); }
	stage_state(T_WALL,BOTHSIDES); for (i=0;i<4;++i) { static u16 ix[12*4*6]; int n=0; o=out; for (j=0;j<=4;++j) for (k=0;k<=12;++k,++o) { o->x=k*4.f-24; o->y=j*1.8f; o->z=24; o->s=k*.5f; o->t=2-j*.5f; { s32 l=150+j*20+((k%3)==0?50:0)+(i&1)*30; o->c=RGB(cut(l,0,255),cut(l*9/10,0,255),cut(l*8/10,0,255)); } if (j<4&&k<12) { u16 p=j*13+k; ix[n]=p; ix[n+1]=p+13; ix[n+2]=p+14; ix[n+3]=p; ix[n+4]=p+14; ix[n+5]=p+1; n+=6; } } check_number(YARDWALL+i,stage_land(out,ix,n)); }
	{ static const s8 Q[4][2]={{-1,-1},{-1,1},{1,1},{1,-1}}; static const u16 I[6]={0,1,2,0,2,3}; int j; stage_state(T_SMOKE,GLASS|BOTHSIDES); for (j=0;j<4;++j) out[j]=(V){Q[j][0],.03f,Q[j][1],(Q[j][0]+1)*.5f,(Q[j][1]+1)*.5f,0}; check_number(SHADOW,stage_land(out,I,6)); } }
#endif
static void crowd_in(void) { u32 i; nact=FOLK+20; for (i=0;i<nact;++i) { ax[i]=(s32)(rnd()%8000)-4000; az[i]=(s32)(rnd()%8000)-4000; ay[i]=rnd()%500; vx[i]=(s32)(rnd()%121)-60; vz[i]=(s32)(rnd()%121)-60; vy[i]=0; timer[i]=rnd()&1023; kind[i]=rnd()&3; hit[i]=0; } }
static void crowd(void) { u32 i,k; s32 d,e; for (i=0;i<FOLK;++i) { ax[i]+=vx[i]; az[i]+=vz[i]; if (ax[i]>4600&&vx[i]>0) vx[i]=-vx[i]; if (ax[i]<-4600&&vx[i]<0) vx[i]=-vx[i]; if (az[i]>4600&&vz[i]>0) vz[i]=-vz[i]; if (az[i]<-4600&&vz[i]<0) vz[i]=-vz[i]; vy[i]-=22; ay[i]+=vy[i]; if (ay[i]<=0) { ay[i]=0; vy[i]=(rnd()&15)<2?100+(s32)(rnd()&63):0; } timer[i]+=24+((vx[i]<0?-vx[i]:vx[i])+(vz[i]<0?-vz[i]:vz[i]))/6; if (hit[i]) { --hit[i]; continue; }
		for (k=i+1;k<FOLK;++k) { d=ax[k]-ax[i]; if (d>300||d<-300) continue; e=az[k]-az[i]; if (e>300||e<-300) continue; d=ay[k]-ay[i]; if (d>500||d<-500||hit[k]) continue; d=vx[i]; vx[i]=vx[k]; vx[k]=d; d=vz[i]; vz[i]=vz[k]; vz[k]=d; vy[i]=130; hit[i]=hit[k]=20; if (!(rnd()&3)) fx=1; break; } } }
static void crowd_out(void) { s32 i,j; float t=step*.0016f; look(fsn(t)*21,6.5f+fsn(t*3)*2,fcs(t)*21,t+.5f,.045f,0); stage_fog(RGB(150,170,210),30,95); sky(0xFFE0D0FFu);
	stage_order(4); for (j=0;j<6;++j) for (i=0;i<6;++i) if (seen(i*8.f-20,0,j*8.f-20,6.5f)) stand(YARD+j*6+i,i*8.f-20,0,j*8.f-20,0,0); stage_order(3); for (i=0;i<4;++i) stand(YARDWALL+i,0,0,0,i*.25f,0);
	for (i=0;i<FOLK;++i) { float X=ax[i]*U,Y=ay[i]*U+.95f,Z=az[i]*U,s,h; Mat w; if (!seen(X,Y+.5f,Z,1.8f)) continue; s=fsn(timer[i]/1024.f);
		/* the shadow, then the way it runs: from the speeds, by a search in the table */ stage_order(2); stand(SHADOW,X,0,Z,0,0); { s32 best=-1<<30,b=0,q; for (q=0;q<32;++q) { s32 v=vx[i]*sn(q*32)+vz[i]*cs(q*32); if (v>best) { best=v; b=q; } } h=b/32.f; } put(&w,X,Y+(ay[i]?0:(s<0?-s:s)*.12f),Z,h,.02f,s*.015f,1); stage_order(1); own(FIGURE+(hit[i]&2?4:kind[i])*32+(ay[i]?16:0)+((timer[i]+32)>>6&15),&w); }
	stage_state(T_PLATE,0); for (i=0;i<20;++i) { Mat m; float a=i*.05f+t*4; stood(&m,fsn(a)*13,3.6f+fsn(a*3+step*.01f)*.8f,fcs(a)*13,step*.02f+i*.1f,.7f); mesh(CRYSTAL,&m,RGB(110,255,255),1.6f); } stage_state(T_SMOKE,GLOW|NOFOG|NOWRITE); for (i=0;i<20;++i) { float a=i*.05f+t*4; card(fsn(a)*13,3.6f+fsn(a*3+step*.01f)*.8f,fcs(a)*13,1.5f,1.5f,0,0,1,1,0xFF806020u); } cards(); hud(2); }

/* BATTLE: through a maze with robots, shots and explosions that light the walls */
#ifndef ROBOTS
#define ROBOTS 44
#endif
#ifndef FARTHEST
#define FARTHEST 8
#endif
static const char MAZE[]="1111111111111111100000010000000110000001000000011000200000020001100000010000000111101111101110111000000030000001100000003000000110030000000300011000000030000001100000003000000111101111101110111000000040000001100040000004000110000000400000011111111111111111";
#define wall(x,z) (MAZE[((z)>>8&15)<<4|((x)>>8&15)]!='0')
static void battle_in(void) { u32 k; px=0x180; pz=0x180; yaw=0; turn=0; nact=ROBOTS+BITS; for (k=0;k<nact;++k) { hit[k]=timer[k]=0; vx[k]=vy[k]=vz[k]=0; kind[k]=0; ax[k]=ay[k]=az[k]=0; if (k<ROBOTS) { s32 x,z; do { x=rnd()&15; z=rnd()&15; } while (MAZE[z<<4|x]!='0'||x+z<5); ax[k]=x<<8|128; az[k]=z<<8|128; timer[k]=(rnd()&3)<<8; } } }
static u32 go(s32* x,s32* z,s32 a,s32 v,s32 m) { s32 dx=sn(a)*v>>12,dz=cs(a)*v>>12,n; u32 t=0; n=*x+dx+(dx>0?m:dx<0?-m:0); if (wall(n,*z)) t=1; else *x+=dx; n=*z+dz+(dz>0?m:dz<0?-m:0); if (wall(*x,n)) t=1; else *z+=dz; return t; }
static void battle(void) { u32 i,k,k_near; s32 d,a; if (turn) { --turn; yaw=(yaw+(s32)kind[0]*4-16)&1023; if (!turn) yaw=(yaw+32)&0x300; } else if (go(&px,&pz,yaw,28,120)) { yaw&=0x300; kind[0]=wall(px+cs(yaw)/16,pz-sn(yaw)/16)?0:8; turn=16; }
	for (i=0;i<nact;++i) { if (i<ROBOTS) { if (go(&ax[i],&az[i],timer[i],9,70)) timer[i]=(rnd()&3)<<8; if (hit[i]) --hit[i]; d=ax[i]-px; a=az[i]-pz; k_near=d<330&&d>-330&&a<330&&a>-330; if (hit[i]&&!k_near) continue; a=az[i]-pz; if (d>700||d<-700||a>700||a<-700) continue; fx=2; for (k=ROBOTS;k<nact;++k) if (!timer[k]) { ax[k]=ax[i]; az[k]=az[i]; ay[k]=90+(rnd()&63); vx[k]=(s32)(rnd()&31)-16; vz[k]=(s32)(rnd()&31)-16; vy[k]=(s32)(rnd()&15); timer[k]=20+(rnd()&31); if ((rnd()&255)<9) break; } hit[i]=60; if (k_near) { /* too near: it is gone, and another one starts elsewhere */ s32 x,z; do { x=rnd()&15; z=rnd()&15; d=(x<<8)-px; a=(z<<8)-pz; } while (MAZE[z<<4|x]!='0'||(d<900&&d>-900&&a<900&&a>-900)); ax[i]=x<<8|128; az[i]=z<<8|128; hit[i]=0; } }
		else if (timer[i]) { --timer[i]; a=ax[i]+vx[i]; if (wall(a,az[i])) vx[i]=-vx[i]; else ax[i]=a; a=az[i]+vz[i]; if (wall(ax[i],a)) vz[i]=-vz[i]; else az[i]=a; ay[i]+=vy[i]; --vy[i]; if (ay[i]<8) { ay[i]=8; vy[i]=-vy[i]/2; } } } }
#define G (1/64.f) /* a square of the maze is 4 paces */
static struct { float x,z,p; } lamp[10]; static int lamps;
static u32 shine(float x,float y,float z,float k) { int i; float r=110+((s32)(x*.25f)+(s32)(z*.25f)&3?0:20),g=r,b=r*1.25f; for (i=0;i<lamps;++i) { float dx=x-lamp[i].x,dz=z-lamp[i].z,d=dx*dx+dz*dz; if (d>150) continue; d=lamp[i].p/(2+d); r+=d*1.0f; g+=d*.62f; b+=d*.3f; } { float dx=x-ex,dz=z-ez,d=900/(9+dx*dx+dz*dz); r+=d; g+=d; b+=d*.9f; } return RGB(cut((s32)(r*k),0,255),cut((s32)(g*k),0,255),cut((s32)(b*k),0,255)); }
/* a side of a square, turned by quarters, or its floor and ceiling */
static void piece(int id,float x,float z,int turn,float k) { float c,s; Mat w; int i; c=turn&1?0:turn?-1:1; s=turn&1?2-turn:0; for (i=0;i<12;++i) w.m[i]=0; w.m[0]=c; w.m[2]=-s; w.m[4]=1; w.m[6]=s; w.m[8]=c; w.m[9]=x; w.m[11]=z; mesh(id,&w,shine(x,2,z,k),1); }
static void battle_out(void) { s32 i,j,cx=px>>8,cz=pz>>8; float Y=yaw/1024.f; look(px*G,1.75f+fsn(step*.05f)*.06f,pz*G,Y,0,0); stage_fog(RGB(10,10,16),14,FARTHEST*4); stage_clear(RGB(10,10,16)); lamps=0; stage_order(1); for (i=ROBOTS;i<(s32)nact&&lamps<10;i+=9) if (timer[i]) { lamp[lamps].x=ax[i]*G; lamp[lamps].z=az[i]*G; lamp[lamps++].p=timer[i]*13.f; }
	stage_state(T_WALL,0); soft=1; light(); for (j=cz-FARTHEST;j<=cz+FARTHEST;++j) for (i=cx-FARTHEST;i<=cx+FARTHEST;++i) { int c; float x=i*4.f,z=j*4.f; if (i<0||j<0||i>15||j>15||!seen(x+2,2,z+2,3.6f)) continue; c=MAZE[j<<4|i]-'0'; if (!c) { stage_order(2); piece(CELL,x+2,z+2,0,.75f); stage_order(1); continue; } c=WALL_A+((c-1)&3)%3;
		if (j>0&&MAZE[(j-1)<<4|i]=='0'&&ez<z) piece(c,x+2,z,0,.95f); if (j<15&&MAZE[(j+1)<<4|i]=='0'&&ez>z+4) piece(c,x+2,z+4,2,.95f); if (i>0&&MAZE[j<<4|(i-1)]=='0'&&ex<x) piece(c,x,z+2,1,.75f); if (i<15&&MAZE[j<<4|(i+1)]=='0'&&ex>x+4) piece(c,x+4,z+2,3,.75f); }
	soft=.42f; light(); stage_order(1);
	stage_state(T_PLATE,0); for (i=0;i<ROBOTS;++i) { Mat w; float X=ax[i]*G,Z=az[i]*G,s=fsn(step*.03f+i*.1f); u32 c; if (!seen(X,1.3f,Z,1.8f)) continue; c=hit[i]>44&&hit[i]&2?0xFFFFFFFFu:shine(X,1.5f,Z,1.3f)|0x202020; put(&w,X,(s<0?-s:s)*.08f,Z,timer[i]/1024.f,0,0,1.05f); mesh(ROBOT+((step*31+i*102)*16>>10&15),&w,c,1.5f); }
	stage_state(T_SMOKE,GLOW|NOFOG|NOWRITE); for (i=0;i<ROBOTS;++i) { float X=ax[i]*G,Z=az[i]*G; card(X,1.6f,Z,.5f,.5f,0,0,1,1,0xFF2030C0u); if (hit[i]>36) { float r=(66-hit[i])*.07f*BLOW; glow(X,1.7f,Z,r,0xFF3070C0u); glow(X,1.7f,Z,r*.6f,0xFF60C0FFu); } } for (i=ROBOTS;i<(s32)nact;++i) if (timer[i]) { float r=.12f+timer[i]*.012f*BLOW; glow(ax[i]*G,ay[i]*G,az[i]*G,r,timer[i]>18?0xFF60C0FFu:0xFF1850D0u); } cards(); hud(3); }

/* ---- sound: the sound board has its own program with the tune, the game only tells it when it bangs */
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
static void page_open(void) { stage_clear(RGB(16,24,40)); signs(); } static void page_close(void) { cards(); stage_show(); }
static void title(void) { page_open(); text(320-sizeof TITLE*8+8,40,TITLE,YELLOW,1); text(48,120,"FOUR SCENES, 10 SECONDS EACH.",WHITE,1); text(48,155,"IT PLAYS BY ITSELF,",WHITE,1); text(48,190,"NOTHING TO PRESS.",WHITE,1); text(48,250,"TAKE THE TIME WITH A WATCH FROM",BLUE,1); text(48,285,"THE FIRST SCENE TO THE RESULT PAGE.",BLUE,1); text(48,420,"VERSION",GREY,1); number(192,420,VERSION,0,WHITE); page_close(); }
static void result(void) { u32 i; page_open(); text(320-sizeof TITLE*8+8,20,TITLE,YELLOW,1); text(24,70,"SCENE     GAME FPS  LOWEST  COULD DO",GREY,1); for (i=0;i<4;++i) { float y=105+i*32.f; text(24,y,NAME[i],WHITE,1); number(312,y,fps[i],1,WHITE); number(440,y,low[i],1,WHITE); number(600,y,could[i],0,BLUE); } text(24,245,"AT FULL SPEED THIS RUN LASTS",GREY,1); number(556,245,(total+50)/100,1,YELLOW); text(24,277,"SECONDS. YOUR SPEED IN PER CENT =",GREY,1); number(88,309,(total+5)/10,0,YELLOW); text(104,309,"/ SECONDS BY WATCH",YELLOW,1); text(24,354,"SAME RUN CHECK",WHITE,1); hex(264,354,check,WHITE); text(24,386,check==EXPECT?"AS IT SHOULD BE":"DIFFERENT!",check==EXPECT?0xFF80E060u:0xFF5060FFu,1); text(24,430,"VERSION",GREY,1); number(168,430,VERSION,0,WHITE); page_close(); }
void game(void) { int i; float x; for (i=0;i<1024;++i) { float y; int k=i&511; if (k>256) k=512-k; x=k*6.2831853f/1024; y=x*x; x=x*(1-y*(1/6.f-y*(1/120.f-y*(1/5040.f-y/362880.f)))); if (i>511) x=-x; fs[i]=x; SINE[i]=(s32)(x*4096.f+(x<0?-.5f:.5f)); }
	for (i=0;i<1024;++i) { u16* q=quads+i*6; u16 p=i*4; q[0]=p; q[1]=p+1; q[2]=p+2; q[3]=p; q[4]=p+2; q[5]=p+3; } 
#ifdef HOST
	pictures();
#endif
	land_make(); road_make();
#ifdef HOST
	models(); land_models(); yard_make(); road_models(); figures();
#endif
	stage_tune(0,0,0,0); title(); { u32 t=stage_time(); if (PART>=0) for (;;) scene(PART); wait_until(t+4000000); } { u32 t=stage_time(); for (i=0;i<4;++i) scene(i); total=(stage_time()-t)/1000; } stage_quiet(); result(); }
#ifdef HOST
u32 host_check(void) { return check; }
#endif
