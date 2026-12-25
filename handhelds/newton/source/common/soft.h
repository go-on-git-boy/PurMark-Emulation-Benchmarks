/* soft.h : draws the scenes with the processor alone, for systems without a 3D chip. A picture of W x H points, 16 bits each.
   Pieces are put into a list by distance and painted from far to near. The system gives: W, H, FOCAL, RGB16(r,g,b), MAXPOLY, picture (u16*).
   ROTATED: the picture is stored turned by a quarter (the top of the view is its right side), for screens that are built in upright. */
#define TS 64
#define OT 512
#define NEAR 1200
#define MATS 48
#ifndef SKYLOW
#define SKYLOW (8*ONE) /* how far the sky goes below the eye */
#endif
#ifndef DEEP
#define DEEP 6 /* 40 lengths over the list */
#endif
#ifdef RGB565 /* 5 bits red, 6 green, 5 blue */
#define LOWB 0
#define HALF 0x7bef
#else /* 5 bits each from the top, the lowest bit is free */
#define LOWB 1
#define HALF 0x7bde
#endif
typedef struct { s16 x[3],y[3],u[3],v[3]; u32 row; u8 tex,kind; s16 next; } Poly; /* kind 0 full, 1 with holes, 2 light added, 3 darkened */
static Poly poly[MAXPOLY]; static int npoly,mostpoly; static s16 ot[OT]; static u16* picture;
static u8 tx[T_COUNT+1][TS*TS]; static u32 pal[T_COUNT+1][32]; static u32 row[MATS*2048]; static u32 matc[MATS]; static u8 matt[MATS]; static int nmat;
#define T_SKY T_COUNT
/* 32 colours for each picture: the ones that are there most, then everything takes the nearest */
static void colours(int t,int keep) { static u32 pt[TS*TS]; static u16 many[4096]; memset(many,0,sizeof many); for (int y=0;y<TS;y++) for (int x=0;x<TS;x++) { if (!(x&31)) BREATH(150); u32 c=t==T_SKY?skycolour(x*4096/TS,y*4096/TS):texel(t,x*4096/TS+32,y*4096/TS+32); pt[y*TS+x]=c; if ((c>>24)>127) many[((c>>4)&15)|((c>>8)&240)|((c>>12)&3840)]++; }
	int n=keep; while (n<32) { BREATH(400); int b=0; for (int i=1;i<4096;i++) if (many[i]>many[b]) b=i; if (!many[b]) break; many[b]=0; int r=(b&15)*17,g=(b>>4&15)*17,l=(b>>8)*17; pal[t][n++]=(u32)r|(u32)g<<8|(u32)l<<16; for (int i=0;i<4096;i++) if (iabs((i&15)-(b&15))+iabs((i>>4&15)-(b>>4&15))+iabs((i>>8)-(b>>8))<2) many[i]=many[i]>>2; }
	for (int i=0;i<TS*TS;i++) { if (!(i&255)) BREATH(400); u32 c=pt[i]; if (keep&&(c>>24)<128) { tx[t][i]=0; continue; } int best=1<<30,k=keep; for (int j=keep;j<n;j++) { s32 r=(s32)(c&255)-(s32)(pal[t][j]&255),g=(s32)(c>>8&255)-(s32)(pal[t][j]>>8&255),b=(s32)(c>>16&255)-(s32)(pal[t][j]>>16&255),d=r*r+2*g*g+b*b; if (d<best) { best=d; k=j; } } tx[t][i]=(u8)k; } }
/* a picture in a colour: 8 brightnesses by 8 degrees of haze */
static int material(int t,u32 c) { for (int i=0;i<nmat;i++) if (matc[i]==c&&matt[i]==t) return i; if (nmat==MATS) return 0; int m=nmat++; matc[m]=c; matt[m]=(u8)t; for (int h=0;h<8;h++) for (int l=0;l<8;l++) for (int i=0;i<32;i++) { if (!i) BREATH(80); u32 p=pal[t][i]; s32 k=t==T_FIRE||t==T_SKY?256:86+l*24,o[3]; 
#ifdef MONO /* a screen without colours: the ground is made lighter, so that the things on it stand out */
	if (t==T_GRASS) k=k*9/4; if (t==T_ROAD) k=k*3/2;
#endif
	for (int j=0;j<3;j++) { static const u8 haze[3]={196,222,246}; s32 v=(s32)(p>>(j*8)&255)*(s32)(c>>(j*8)&255)/255*k>>8; if (v>255) v=255; int q=t==T_SKY?0:h; o[j]=v+((haze[j]-v)*q>>3); } row[m*2048+h*256+l*32+i]=RGB16(o[0],o[1],o[2]); } return m; }

/* ---- painting ---- */
static s32 recip[(W>H?W:H)+1]; /* a millionth part: 1048576/n */
/* the place in the picture is one number: v in the upper half, u in the lower, 6 bits whole and 10 bits below each */
#ifndef SPAN
#define SPAN static __attribute__((noinline))
#endif
#define AT(p) t[((p)>>20&4032)+((p)>>10&63)]
#ifdef OWNSPAN /* the system has its own, see there */
void span(u16* d,int n,u32 p,u32 dp,const u8* t,const u32* r);
#else
HOT SPAN void span(u16* d,int n,u32 p,u32 dp,const u8* t,const u32* r) { while ((n-=4)>=0) { d[0]=(u16)r[AT(p)]; p+=dp; d[1]=(u16)r[AT(p)]; p+=dp; d[2]=(u16)r[AT(p)]; p+=dp; d[3]=(u16)r[AT(p)]; p+=dp; d+=4; } n+=4; while (--n>=0) { *d++=(u16)r[AT(p)]; p+=dp; } }
#endif
HOT SPAN void holes(u16* d,int n,u32 p,u32 dp,const u8* t,const u32* r) { while (--n>=0) { int k=AT(p); if (k) *d=(u16)r[k]; d++; p+=dp; } }
/* light: the picture says how strong, c is the colour */
HOT SPAN void adds(u16* d,int n,u32 p,u32 dp,const u8* t,u32 c) { s32 R=(s32)(c>>11&31),GG=(s32)(c>>6&31),B=(s32)(c>>LOWB&31); while (--n>=0) { s32 k=AT(p); if (k) { u32 o=*d; s32 r=(s32)(o>>11)+(R*k>>5),g=(s32)(o>>6&31)+(GG*k>>5),b=(s32)(o>>LOWB&31)+(B*k>>5); if (r>31) r=31; if (g>31) g=31; if (b>31) b=31; *d=(u16)(r<<11|g<<6|b<<LOWB); } d++; p+=dp; } }
HOT SPAN void darks(u16* d,int n,u32 p,u32 dp,const u8* t) { while (--n>=0) { if (AT(p)>5) *d=(u16)((*d>>1)&HALF); d++; p+=dp; } }
HOT static void paint(const Poly* p) { int a=0,b=1,c=2,t; if (p->y[a]>p->y[b]) { t=a; a=b; b=t; } if (p->y[b]>p->y[c]) { t=b; b=c; c=t; } if (p->y[a]>p->y[b]) { t=a; a=b; b=t; }
	s32 y0=p->y[a],y1=p->y[b],y2=p->y[c],x0=p->x[a],x1=p->x[b],x2=p->x[c]; if (y2==y0) return; s32 area=(x1-x0)*(y2-y0)-(x2-x0)*(y1-y0); if (!area) return; BREATH(12+(iabs(area)>>4));
	s32 ia=(1<<28)/area,du=(s32)(((s64)((p->u[b]-p->u[a])*(y2-y0)-(p->u[c]-p->u[a])*(y1-y0))*ia)>>12),dv=(s32)(((s64)((p->v[b]-p->v[a])*(y2-y0)-(p->v[c]-p->v[a])*(y1-y0))*ia)>>12);
	s32 h=recip[y2-y0],sx=((x2-x0)*h)>>4,su=((p->u[c]-p->u[a])*h)>>4,sv=((p->v[c]-p->v[a])*h)>>4; /* the long side */
	const u8* tp=tx[p->tex]; const u32* r=row+p->row; u32 dp=((u32)dv>>6<<16)+(u32)(du>>6); u16* line=picture+y0*W; s32 lx=(x0<<16)+32768,lu=(p->u[a]<<16)+16384,lv=(p->v[a]<<16)+16384;
	for (int half=0;half<2;half++) { s32 ya=half?y1:y0,yb=half?y2:y1,xa=half?x1:x0,xb=half?x2:x1,n=yb-ya; if (!n) continue; s32 ex=(xa<<16)+32768,se=((xb-xa)*recip[n])>>4; for (;n--;line+=W) { s32 l=lx>>16,e=ex>>16; s32 u=lu,v=lv; int k=e-l; if (k<0) { k=-k; u-=du*k; v-=dv*k; l=e; } if (k>0) { u32 q=((u32)v>>6<<16)+(u32)(u>>6&65535); u16* d=line+l; if (p->kind==0) span(d,k,q,dp,tp,r); else if (p->kind==1) holes(d,k,q,dp,tp,r); else if (p->kind==2) adds(d,k,q,dp,tp,p->row); else darks(d,k,q,dp,tp); } lx+=sx; lu+=su; lv+=sv; ex+=se; } } }
static void paintall(void) { for (int i=OT-1;i>=0;i--) for (int k=ot[i];k>=0;k=poly[k].next) paint(&poly[k]); if (npoly>mostpoly) mostpoly=npoly; }

/* ---- corners to the screen ---- */
typedef struct { s32 x,y,z,u,v,sx,sy; } C; static C cl[12],cm[12]; /* x y z from the camera, sx sy on the screen (only right when z is NEAR or more) */
static s32 rnear[2048],rfar[2048]; /* FOCAL*4096/z by the eighth and by the hundred and twenty-eighth */
static void recs(void) { for (int i=0;i<2048;i++) { rnear[i]=FOCAL*4096/(i*8+4); rfar[i]=FOCAL*4096/(i*128+64); } recip[0]=0; for (int i=1;i<(W>H?W:H)+1;i++) recip[i]=(1<<20)/i; }
static inline void onscreen(C* c) { s32 z=c->z; if (z<NEAR) return; s32 f=z<16384?rnear[z>>3]:rfar[(z>>7)&2047];
#ifdef ROTATED
	c->sx=W/2+((c->y*f)>>12); c->sy=H/2+((c->x*f)>>12);
#else
	c->sx=W/2+((c->x*f)>>12); c->sy=H/2-((c->y*f)>>12);
#endif
	}
static void put(int o,const C* a,const C* b,const C* c,u32 r,int t,int kind) { if (npoly>=MAXPOLY) return; Poly* p=&poly[npoly]; p->x[0]=(s16)a->x; p->y[0]=(s16)a->y; p->u[0]=(s16)a->u; p->v[0]=(s16)a->v; p->x[1]=(s16)b->x; p->y[1]=(s16)b->y; p->u[1]=(s16)b->u; p->v[1]=(s16)b->v; p->x[2]=(s16)c->x; p->y[2]=(s16)c->y; p->u[2]=(s16)c->u; p->v[2]=(s16)c->v; p->row=r; p->tex=(u8)t; p->kind=(u8)kind; p->next=ot[o]; ot[o]=(s16)npoly++; }
static int cut(const C* in,int n,C* out,int side) { int m=0; for (int i=0;i<n;i++) { const C *a=&in[i],*b=&in[i+1==n?0:i+1]; s32 da=side==0?a->x:side==1?W-a->x:side==2?a->y:H-a->y,db=side==0?b->x:side==1?W-b->x:side==2?b->y:H-b->y; if (da>=0) out[m++]=*a; if ((da<0)!=(db<0)) { s32 f=(da<<8)/(da-db); C* o=&out[m++]; o->x=a->x+((b->x-a->x)*f>>8); o->y=a->y+((b->y-a->y)*f>>8); o->u=a->u+((b->u-a->u)*f>>8); o->v=a->v+((b->v-a->v)*f>>8); if (side==0) o->x=0; if (side==1) o->x=W; if (side==2) o->y=0; if (side==3) o->y=H; } } return m; }
/* a piece of n corners seen from the camera (x right, y up, z forward); cull: only its front */
static s32 far_; /* added to the distance for the order */
HOT static void piece(int n,const C* q,u32 r,int t,int kind,int cull) { BREATH(8); s32 zs=0; int in=0; for (int i=0;i<n;i++) { zs+=q[i].z; in+=q[i].z>=NEAR; } if (!in) return; int m=0; if (in<n) { for (int i=0;i<n;i++) { const C *a=&q[i],*b=&q[i+1==n?0:i+1]; if (a->z>=NEAR) cl[m++]=*a; if ((a->z<NEAR)!=(b->z<NEAR)) { s32 f=((NEAR-a->z)*256)/(b->z-a->z); C* o=&cl[m++]; o->x=a->x+((b->x-a->x)*f>>8); o->y=a->y+((b->y-a->y)*f>>8); o->z=NEAR; o->u=a->u+((b->u-a->u)*f>>8); o->v=a->v+((b->v-a->v)*f>>8); onscreen(o); } } } else { for (int i=0;i<n;i++) cl[i]=q[i]; m=n; }
	int out=0; s32 nx=1<<30,xx=-nx,ny=nx,xy=-nx; for (int i=0;i<m;i++) { s32 x=cl[i].x=cl[i].sx,y=cl[i].y=cl[i].sy; if (x<nx) nx=x; if (x>xx) xx=x; if (y<ny) ny=y; if (y>xy) xy=y; } if (xx<=0||nx>=W||xy<=0||ny>=H) return;
	if (cull) { s32 a; if (m==4) a=(cl[2].x-cl[0].x)*(cl[3].y-cl[1].y)-(cl[3].x-cl[1].x)*(cl[2].y-cl[0].y); else { a=0; for (int i=0;i<m;i++) { const C *b=&cl[i],*c=&cl[i+1==m?0:i+1]; a+=b->x*c->y-c->x*b->y; } } if (a>=0) return; } C* p=cl; C* s=cm; out=(nx<0?1:0)|(xx>W?2:0)|(ny<0?4:0)|(xy>H?8:0); if (out) for (int k=0;k<4;k++) if (out>>k&1) { m=cut(p,m,s,k); C* w=p; p=s; s=w; } if (m<3) return;
	int o=(((n==4?zs>>2:zs/n)+far_)>>DEEP)*OT>>12; if (o<0) o=0; if (o>=OT) o=OT-1; for (int i=2;i<m;i++) put(o,&p[0],&p[i-1],&p[i],r,t,kind); }

/* ---- models: every corner once ---- */
#define UNIQ 400
static s16 up_[UNIQ][3]; static u16 ufirst[M_COUNT+1]; static u16 uat[MAXVERT]; static C seenx[UNIQ]; static u8 texu[256]; static s16 vm[3][3]; /* camera: rows right, up, forward */
static u8 landlight[MAP][MAP],landwet[MAP][MAP]; static int mgrass,mwater,mroad,msky,mleaf; static s32 sunv[3]={1802,3072,2007};
static void ready(void) { recs(); for (int i=0;i<256;i++) texu[i]=(u8)(i*(TS-1)/255); int n=0; for (int k=0;k<M_COUNT;k++) { ufirst[k]=(u16)n; int e=mesh[k].first+mesh[k].quads*4; for (int i=mesh[k].first;i<e;i++) { int j=ufirst[k]; if (!(i&15)) BREATH(100); for (;j<n;j++) if (up_[j][0]==vert[i].x&&up_[j][1]==vert[i].y&&up_[j][2]==vert[i].z) break; if (j==n) { up_[n][0]=vert[i].x; up_[n][1]=vert[i].y; up_[n][2]=vert[i].z; n++; } uat[i]=(u16)(j-ufirst[k]); } } ufirst[M_COUNT]=(u16)n;
	for (int t=0;t<=T_COUNT;t++) if (t!=T_FIRE&&t!=T_GLOW) colours(t,t==T_LEAF?1:0); for (int i=0;i<TS*TS;i++) tx[T_GLOW][i]=(u8)((texel(T_GLOW,(i&63)*64+32,(i>>6)*64+32)>>24)*31/255); for (int i=0;i<32;i++) pal[T_FIRE][i]=flame(i*8+7)&0xffffff;
	mgrass=material(T_GRASS,0xffffff); mwater=material(T_WATER,0xffffff); mroad=material(T_ROAD,0xffffff); msky=material(T_SKY,0xffffff); mleaf=material(T_LEAF,0xffffff);
	for (int j=0;j<MAP;j++) for (int i=0;i<MAP;i++) { if (!(i&15)) BREATH(30); s32 a=hmap[j][i],b=hmap[j][(i+1)&63],c=hmap[(j+1)&63][i],d=hmap[(j+1)&63][(i+1)&63],dx=(a+c-b-d)/2,dz=(a+b-c-d)/2,l=froot(4096+(dx>>6)*(dx>>6)+(dz>>6)*(dz>>6)); s32 v=(s32)(((s64)dx*sunv[0]+(s64)4096*sunv[1]+(s64)dz*sunv[2])/l); int g=(int)(v*8>>12)+(int)(hash((u32)i,(u32)j+500)>>11); landlight[j][i]=(u8)(g<0?0:g>7?7:g); landwet[j][i]=(u8)((a+b+c+d)/4<WATER); } }
static u32 rowof(int m,s32 l,s32 z) { int h=(int)((z-10*ONE)*7/(26*ONE)); if (h<0) h=0; if (h>7) h=7; if (l<0) l=0; if (l>7) l=7; return (u32)(m*2048+h*256+l*32); }
static void r_view(const Mat* v) { for (int k=0;k<3;k++) { vm[0][k]=(s16)v->m[k*3]; vm[1][k]=(s16)v->m[k*3+1]; vm[2][k]=(s16)-v->m[k*3+2]; } }
HOT static void eye(C* o,s32 x,s32 y,s32 z) { o->x=(vm[0][0]*(x>>2)+vm[0][1]*(y>>2)+vm[0][2]*(z>>2))>>10; o->y=(vm[1][0]*(x>>2)+vm[1][1]*(y>>2)+vm[1][2]*(z>>2))>>10; o->z=(vm[2][0]*(x>>2)+vm[2][1]*(y>>2)+vm[2][2]*(z>>2))>>10; onscreen(o); }
HOT static void r_mesh(int k,const Mat* a,u32 c) { BREATH(60); s32 m[3][3],t[3]; for (int r=0;r<3;r++) { for (int j=0;j<3;j++) m[r][j]=(vm[r][0]*a->m[j*3]+vm[r][1]*a->m[j*3+1]+vm[r][2]*a->m[j*3+2])>>12; } C e; eye(&e,a->m[9],a->m[10],a->m[11]); t[0]=e.x; t[1]=e.y; t[2]=e.z; s32 l[3]; for (int j=0;j<3;j++) l[j]=(a->m[j*3]*sunv[0]+a->m[j*3+1]*sunv[1]+a->m[j*3+2]*sunv[2])>>12;
	int b=ufirst[k],n=ufirst[k+1]-b; for (int i=0;i<n;i++) { const s16* p=up_[b+i]; C* s=&seenx[i]; s->x=((m[0][0]*p[0]+m[0][1]*p[1]+m[0][2]*p[2])>>12)+t[0]; s->y=((m[1][0]*p[0]+m[1][1]*p[1]+m[1][2]*p[2])>>12)+t[1]; s->z=((m[2][0]*p[0]+m[2][1]*p[1]+m[2][2]*p[2])>>12)+t[2]; onscreen(s); } int mt=k==M_TREE?mleaf:material(mesh[k].tex,c&0xffffff); u32 base=rowof(mt,0,t[2]);
	const Vert* v=vert+mesh[k].first; const u16* at=uat+mesh[k].first; for (int q=0;q<mesh[k].quads;q++,v+=4,at+=4) { const C *a0=&seenx[at[0]],*a1=&seenx[at[1]],*a2=&seenx[at[2]],*a3=&seenx[at[3]]; if (a0->z>=NEAR&&a1->z>=NEAR&&a2->z>=NEAR&&a3->z>=NEAR) { if (!mesh[k].cut&&(a2->sx-a0->sx)*(a3->sy-a1->sy)-(a3->sx-a1->sx)*(a2->sy-a0->sy)>=0) continue; if ((a0->sx<0&&a1->sx<0&&a2->sx<0&&a3->sx<0)||(a0->sx>W&&a1->sx>W&&a2->sx>W&&a3->sx>W)) continue; } s32 d=(v->nx*l[0]+v->ny*l[1]+v->nz*l[2])>>7; int g=k==M_TREE?5:(int)((d*5>>12)+3); if (g<0) g=0; if (g>7) g=7; C o[4]={*a0,*a1,*a2,*a3}; for (int i=0;i<4;i++) { o[i].u=texu[v[i].u]; o[i].v=texu[v[i].v]; } piece(4,o,base+(u32)g*32,mesh[k].tex,mesh[k].cut?1:0,!mesh[k].cut); } }
HOT static void r_chunk(int cx,int cz,s32 x,s32 y,s32 z,s32 dist) { BREATH(300); int s=dist>ROUGH?2:1,n=8/s; static C g[81]; for (int j=0;j<=n;j++) for (int i=0;i<=n;i++) { int a=(cx*8+i*s)&63,b=(cz*8+j*s)&63; s32 h=hmap[b][a]; if (h<WATER) h=WATER; C* c=&g[j*9+i]; eye(c,x+(i*s-4)*ONE,y+h,z+(j*s-4)*ONE); c->u=(i*s&3)*16; c->v=(j*s&3)*16; }
	far_=ONE; for (int j=0;j<n;j++) for (int i=0;i<n;i++) { C o[4]={g[j*9+i],g[j*9+9+i],g[j*9+10+i],g[j*9+i+1]}; if (o[0].z<NEAR&&o[1].z<NEAR&&o[2].z<NEAR&&o[3].z<NEAR) continue; s32 u=o[0].u,v=o[0].v,w=16*s-1; o[1].u=u; o[1].v=v+w; o[2].u=u+w; o[2].v=v+w; o[3].u=u+w; o[3].v=v; int a=cx*8+i*s,b=cz*8+j*s,wet=landwet[b][a]; u32 r=rowof(wet?mwater:mgrass,wet?6+((step>>3)+a+b)%2:landlight[b][a],o[0].z); if (wet) { s32 k=(step>>1)&63; for (int q=0;q<4;q++) { o[q].u+=k; o[q].v+=k>>1; } } piece(4,o,r,wet?T_WATER:T_GRASS,0,0); } far_=0; }
HOT static void r_road(int i,s32 x,s32 y,s32 z) { BREATH(30); C o[4],g[2][5]; for (int e=0;e<2;e++) { int q=(i+e)&(ROADS-1); s32 dx=x+wrap(road[q].x-road[i].x),dz=z+wrap(road[q].z-road[i].z),dy=y+road[q].y-road[i].y+60; for (int k=0;k<5;k+=2) { s32 w=(k-2)*ONE*9/10; eye(&g[e][k],dx+fmul(fcos(road[q].a),w),dy,dz-fmul(fsin(road[q].a),w)); } } u32 r=rowof(mroad,6,g[0][2].z); far_=-ONE/4; int v=(i&1)*32; for (int k=0;k<4;k+=2) { o[0]=g[0][k]; o[1]=g[1][k]; o[2]=g[1][k+2]; o[3]=g[0][k+2]; o[0].u=o[1].u=k*16; o[2].u=o[3].u=k*16+31; o[0].v=o[3].v=v; o[1].v=o[2].v=v+31; piece(4,o,r,T_ROAD,0,0); } far_=0; }
HOT static void r_quad(int t,const s32 p[4][3],u32 c,int glow) { s32 a=(s32)(c>>24); if (a<8) return; C o[4]; for (int k=0;k<4;k++) { eye(&o[k],p[k][0],p[k][1],p[k][2]); o[k].u=k==1||k==2?63:0; o[k].v=k>1?63:0; } far_=-ONE/2; if (t==T_FIRE) piece(4,o,rowof(material(T_FIRE,0xffffff),0,0),T_FIRE,1,0); else if (glow) { s32 r=(s32)(c&255)*a>>8,g=(s32)(c>>8&255)*a>>8,b=(s32)(c>>16&255)*a>>8; piece(4,o,(u32)((r>>3)<<11|(g>>3)<<6|(b>>3)<<LOWB),T_GLOW,2,0); } else piece(4,o,0,T_GLOW,3,0); far_=0; }
static void sky(void) { far_=60*ONE; u32 r=(u32)(msky*2048); for (int i=0;i<16;i++) for (int j=0;j<2;j++) { s32 a=i*4096,b=a+4096,yt=j?6*ONE:20*ONE,yb=j?-SKYLOW:6*ONE; C o[4]; eye(&o[0],fsin(a)*24,yt,fcos(a)*24); eye(&o[1],fsin(b)*24,yt,fcos(b)*24); eye(&o[2],fsin(b)*24,yb,fcos(b)*24); eye(&o[3],fsin(a)*24,yb,fcos(a)*24); int u=(i&3)*16; o[0].u=o[3].u=u; o[1].u=o[2].u=u+15; o[0].v=o[1].v=j?34:0; o[2].v=o[3].v=j?63:34; piece(4,o,r,T_SKY,0,0); } far_=0; }
static void newfire(void) { for (int i=0;i<TS*TS;i++) tx[T_FIRE][i]=(u8)(fire[i]>>3); }
static void draw3d(void) { npoly=0; for (int i=0;i<OT;i++) ot[i]=-1; if (scene==3) newfire(); looking(); r_view(&view); sky(); scenery(); paintall(); }
