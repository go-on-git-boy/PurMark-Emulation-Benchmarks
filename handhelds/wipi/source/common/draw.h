/* draw.h : what the scenes look like, the same for every system: models, pictures made by formula, what is drawn where.
   The system's own file gives the functions r_... that bring it to the screen. */
typedef struct { s16 x,y,z; s8 nx,ny,nz,pad; u8 u,v; } Vert; /* place 4.12, direction -127 to 127, picture 0 to 255 over its side */
typedef struct { u16 first,quads,tris; u8 tex,cut; } Mesh; /* quads first, then triangles */
enum { T_GRASS,T_ROAD,T_LEAF,T_METAL,T_HOUSE,T_CLOTH,T_WATER,T_GLOW,T_BALL,T_FIRE,T_COUNT };
enum { M_TREE,M_SHIP,M_SAUCER,M_CAR,M_WHEELS,M_HOUSE,M_LAMP,M_BODY,M_HEAD,M_LIMB,M_BALL,M_CRATE,M_COUNT };
#ifndef MAXVERT
#define MAXVERT 3000
#endif
static Vert vert[MAXVERT]; static int nvert; static Mesh mesh[M_COUNT];
typedef struct { s32 m[12]; } Mat; /* three axes, then the place */

/* ---- models ---- */
static void face(int n,const s32 p[][3],int u0,int v0,int u1,int v1) { s32 a[3],b[3],c[3]; for (int k=0;k<3;k++) { a[k]=p[1][k]-p[0][k]; b[k]=p[n-1][k]-p[0][k]; } c[0]=(s32)(((s64)a[1]*b[2]-(s64)a[2]*b[1])>>12); c[1]=(s32)(((s64)a[2]*b[0]-(s64)a[0]*b[2])>>12); c[2]=(s32)(((s64)a[0]*b[1]-(s64)a[1]*b[0])>>12);
	s32 l=froot((s32)(((s64)c[0]*c[0]+(s64)c[1]*c[1]+(s64)c[2]*c[2])>>12)); if (l<1) l=1; for (int k=0;k<n;k++) { Vert* v=&vert[nvert++]; v->x=(s16)p[k][0]; v->y=(s16)p[k][1]; v->z=(s16)p[k][2]; v->nx=(s8)(c[0]*126/l); v->ny=(s8)(c[1]*126/l); v->nz=(s8)(c[2]*126/l); v->u=(u8)(k==0||k==3?u0:u1); v->v=(u8)(k<2?v0:v1); } }
/* a box whose top may be smaller; faces look outwards, seen from outside they run counter to the clock */
static void box(s32 x,s32 y,s32 z,s32 w,s32 h,s32 d,s32 tw,s32 td,int u,int v) { s32 q[8][3]; for (int i=0;i<8;i++) { int up=i>>2; s32 ww=up?tw:w,dd=up?td:d; q[i][0]=x+((i&1)?ww:-ww); q[i][1]=y+(up?h:-h); q[i][2]=z+((i&2)?dd:-dd); }
	static const u8 f[6][4]={{7,6,2,3},{4,5,1,0},{5,7,3,1},{6,4,0,2},{6,7,5,4},{0,1,3,2}}; for (int k=0;k<6;k++) { s32 p[4][3]; for (int j=0;j<4;j++) for (int c=0;c<3;c++) p[j][c]=q[f[k][j]][c]; face(4,p,0,0,u,v); } }
static void open_(int m,int tex,int cut) { mesh[m].first=(u16)nvert; mesh[m].tex=(u8)tex; mesh[m].cut=(u8)cut; }
static void quads(int m) { mesh[m].quads=(u16)((nvert-mesh[m].first)/4); mesh[m].tris=0; }
static void tris(int m) { mesh[m].tris=(u16)((nvert-mesh[m].first-mesh[m].quads*4)/3); }
#ifndef TREEQ
#define TREEQ 2
#endif
#ifndef BALLN
#define BALLN 6
#endif
#define F(a) ((s32)((a)*4096))
static void models(void) {
	BREATH(100); open_(M_TREE,T_LEAF,1); for (int k=0;k<TREEQ;k++) { s32 a=k*32768/TREEQ+3000,c=fcos(a)*6/10,s=fsin(a)*6/10; s32 p[4][3]={{-c,F(2.2),-s},{c,F(2.2),s},{c,0,s},{-c,0,-s}}; face(4,p,0,0,255,255); for (int i=1;i<=4;i++) { Vert* v=&vert[nvert-i]; v->ny=110; v->nx/=2; v->nz/=2; } } quads(M_TREE);
	BREATH(100); open_(M_SHIP,T_METAL,0); box(0,0,0,F(.16),F(.12),F(.7),F(.08),F(.45),120,255); box(F(-.5),F(-.02),F(-.25),F(.38),F(.03),F(.22),F(.38),F(.1),255,120); box(F(.5),F(-.02),F(-.25),F(.38),F(.03),F(.22),F(.38),F(.1),255,120); box(0,F(.28),F(-.5),F(.03),F(.2),F(.18),F(.03),F(.08),120,120); quads(M_SHIP);
	BREATH(100); open_(M_SAUCER,T_METAL,0); for (int k=0;k<8;k++) { s32 a=k*8192,b=a+8192; s32 c=fcos(a),s=fsin(a),c2=fcos(b),s2=fsin(b); s32 p[4][3]={{c/50,F(.26),s/50},{c2/50,F(.26),s2/50},{c2*8/10,0,s2*8/10},{c*8/10,0,s*8/10}}; s32 q[4][3]; for (int i=0;i<4;i++) for (int j=0;j<3;j++) q[i][j]=p[i][j]; face(4,(const s32(*)[3])q,k*30,0,k*30+30,255); s32 r[4][3]={{c*8/10,0,s*8/10},{c2*8/10,0,s2*8/10},{c2*2/10,F(-.15),s2*2/10},{c*2/10,F(-.15),s*2/10}}; for (int i=0;i<4;i++) for (int j=0;j<3;j++) q[i][j]=r[i][j]; face(4,(const s32(*)[3])q,k*30,0,k*30+30,255); } quads(M_SAUCER);
	BREATH(100); open_(M_CAR,T_METAL,0); box(0,F(.28),0,F(.36),F(.14),F(.8),F(.34),F(.74),255,120); box(0,F(.54),F(-.1),F(.3),F(.13),F(.42),F(.22),F(.24),120,120); quads(M_CAR);
	BREATH(100); open_(M_WHEELS,T_CLOTH,0); for (int k=0;k<4;k++) box((k&1)?F(.36):F(-.36),F(.15),(k&2)?F(.5):F(-.5),F(.07),F(.15),F(.15),F(.07),F(.15),60,60); quads(M_WHEELS);
	BREATH(100); open_(M_HOUSE,T_HOUSE,0); box(0,F(1),0,F(.8),F(1),F(.8),F(.8),F(.8),255,255); quads(M_HOUSE);
	BREATH(100); open_(M_LAMP,T_CLOTH,0); box(0,F(.9),0,F(.05),F(.9),F(.05),F(.03),F(.03),30,255); box(F(.25),F(1.8),0,F(.3),F(.04),F(.06),F(.3),F(.06),255,30); quads(M_LAMP);
	BREATH(100); open_(M_BODY,T_CLOTH,0); box(0,F(.24),0,F(.15),F(.24),F(.1),F(.21),F(.12),200,255); quads(M_BODY);
	BREATH(100); open_(M_HEAD,T_BALL,0); box(0,F(.13),0,F(.09),F(.13),F(.1),F(.1),F(.1),255,120); quads(M_HEAD);
	BREATH(100); open_(M_LIMB,T_CLOTH,0); box(0,F(-.17),0,F(.05),F(.17),F(.05),F(.075),F(.075),100,200); quads(M_LIMB);
	BREATH(100); open_(M_BALL,T_BALL,0); for (int j=0;j<BALLN;j++) for (int i=0;i<BALLN+2;i++) { s32 p[4][3],n=65536/(BALLN+2),b=32768/BALLN; for (int k=0;k<4;k++) { s32 a=(i+(k==0||k==3))*n,e=(j+(k>1))*b; p[k][0]=fmul(fsin(e),fcos(a))*6/10; p[k][2]=-fmul(fsin(e),fsin(a))*6/10; p[k][1]=fcos(e)*6/10; }
		int u=i*255/(BALLN+2),u2=(i+1)*255/(BALLN+2),v=j*255/BALLN,v2=(j+1)*255/BALLN; int f=nvert; face(4,(const s32(*)[3])p,u2,v,u,v2); for (int k=0;k<4;k++) { Vert* q=&vert[f+k]; q->nx=(s8)(q->x*126/2458); q->ny=(s8)(q->y*126/2458); q->nz=(s8)(q->z*126/2458); } } quads(M_BALL);
	BREATH(100); open_(M_CRATE,T_HOUSE,0); box(0,F(.5),0,F(.5),F(.5),F(.5),F(.5),F(.5),255,255); quads(M_CRATE); }

/* ---- pictures: colour of one point, x and y from 0 to 4095 over the side; red is the low byte, the top byte how solid it is ---- */
static u32 rgba(s32 r,s32 g,s32 b,s32 a) { r=r<0?0:r>255?255:r; g=g<0?0:g>255?255:g; b=b<0?0:b>255?255:b; return (u32)a<<24|(u32)b<<16|(u32)g<<8|(u32)r; }
static u32 texel(int t,s32 x,s32 y) { s32 n=noise(x*8,y*8,8),m=noise(x*32,y*32,32),k=(s32)hash((u32)x>>5,(u32)y>>5); switch (t) {
	case T_GRASS: { s32 v=(n+m+k/2)/40; return rgba(28+v*2/5,62+v*3/5,18+v/6,255); }
	case T_ROAD: { s32 v=70+(m+k)/160; if (x<330||x>3765) return ((y>>8)&2)?rgba(220,60,50,255):rgba(225,225,220,255); if ((iabs(x-1365)<50||iabs(x-2730)<50)&&((y>>9)&3)<2) return rgba(230,230,200,255); return rgba(v,v,v+6,255); }
	case T_LEAF: { s32 w=iabs(x-2048),f=y%1024,on; if (y>3700) on=w<200; else on=w<(f*7/16+y*3/10)+200-n/8+m/16; if (!on||y<60) return rgba(30,70,30,0); if (y>3700||w<70) return rgba(95+m/90,66+m/110,36,255); return rgba(18+n/90,70+(n+k)/60-f/40,24+m/200,255); }
	case T_METAL: { s32 v=165+n/60+k/250; if ((x&1023)<70||(y&1023)<70) v-=80; if (((x>>10)+(y>>10)*3)%5==0) return rgba(v-90,v-40,v+20,255); return rgba(v,v,v+8,255); }
	case T_HOUSE: { s32 i=x&1023,j=y&1023; if (i>240&&i<790&&j>200&&j<800) { s32 lit=hash((u32)x>>10,(u32)y>>10)>2200; return lit?rgba(250,225-j/14,140,255):rgba(45,65+j/12,95+j/9,255); } s32 v=150+m/70+k/170; if ((y&255)<30||((x+((y>>8)&1)*128)&255)<24) v-=45; return rgba(v,v*3/4,v*5/8,255); }
	case T_CLOTH: { s32 v=150+n/60+(((x>>7)^(y>>7))&1)*18+k/200; return rgba(v,v,v,255); }
	case T_WATER: { s32 v=(n+m)/50; return rgba(30+v/2,80+v*3/4,140+v/2,255); }
	case T_GLOW: { s32 a=x-2048,b=y-2048,d=froot((a*a+b*b)>>12); s32 v=255-d/8; if (v<0) v=0; v=v*v/255; return rgba(255,255,255,v); }
	case T_BALL: { s32 v=n/40; return ((x>>9)^(y>>9))&1?rgba(200+v/3,90+v/2,50,255):rgba(230,215+v/4,190,255); }
	default: return 0; } }
/* the colour of the fire's 256 heats */
static u32 flame(int i) { return rgba(i*3,i>70?(i-70)*3/2:0,i>170?(i-170)*3:0,i<16?0:i*3>255?255:i*3); }
/* sky: height 0 (top) to 4095 (at the horizon) */
static u32 skycolour(s32 x,s32 y) { s32 n=noise(x*4,y*3,4)*6/10+noise(x*8,y*8,8)*4/10-2000; if (n<0) n=0; n=n*(4096-y/2)>>12; return rgba(60+y/38+n/9,110+y/45+n/12,205+y/120+n/40,255); }

/* ---- to be made by the system's own file ---- */
static void r_mesh(int m,const Mat* a,u32 colour);           /* the place in a is seen from the camera */
static void r_chunk(int cx,int cz,s32 x,s32 y,s32 z,s32 dist);/* 8 by 8 fields of land, its middle at x y z from the camera */
static void r_road(int i,s32 x,s32 y,s32 z);                  /* one piece of road */
static void r_quad(int tex,const s32 p[4][3],u32 colour,int glow); /* see-through, colour with its strength in the top byte */
#ifdef BAKED
static void r_trees(int c,s32 x,s32 y,s32 z,int trees);        /* many trees or houses at once, made ready before */
static void r_houses(int i,s32 x,s32 y,s32 z);
#endif
static void r_view(const Mat* v);                             /* turned only: the camera is always at 0 */

/* ---- drawing ---- */
static Mat view; static s32 fwd[3],rgt[3],upp[3];
#ifndef SEEW
#define SEEW ONE
#endif
#ifndef SEEH
#define SEEH (ONE*3/4)
#endif
HOT static int seen(s32 x,s32 y,s32 z,s32 r,s32 far) { s32 d=fmul(x,fwd[0])+fmul(y,fwd[1])+fmul(z,fwd[2]); if (d<-r||d>far+r) return 0; s32 s=iabs(fmul(x,rgt[0])+fmul(y,rgt[1])+fmul(z,rgt[2])); if (s>fmul(d,SEEW)+r*3/2) return 0; s32 u=iabs(fmul(x,upp[0])+fmul(y,upp[1])+fmul(z,upp[2])); return u<=fmul(d,SEEH)+r*3/2; }
static void looking(void) { s32 a=fsin(cam.yaw),b=fcos(cam.yaw),c=fsin(cam.pitch),d=fcos(cam.pitch),e=fsin(cam.roll),f=fcos(cam.roll); s32 r0[3]={-b,0,a}; /* right = forward x up, forward (a,0,b) */
	fwd[0]=fmul(a,d); fwd[1]=c; fwd[2]=fmul(b,d); s32 u0[3]={-fmul(a,c),d,-fmul(b,c)}; for (int k=0;k<3;k++) { rgt[k]=fmul(r0[k],f)+fmul(u0[k],e); upp[k]=fmul(u0[k],f)-fmul(r0[k],e); }
	for (int k=0;k<3;k++) { view.m[k*3]=rgt[k]; view.m[k*3+1]=upp[k]; view.m[k*3+2]=-fwd[k]; } view.m[9]=view.m[10]=view.m[11]=0; }
/* turned by yaw, leaning by roll, larger by size */
HOT static void stand(Mat* o,s32 x,s32 y,s32 z,s32 yaw,s32 roll,s32 w,s32 h,s32 l) { s32 a=fsin(yaw),b=fcos(yaw),c=fsin(roll),d=fcos(roll); s32* m=o->m; m[0]=fmul(fmul(b,d),w); m[1]=fmul(c,w); m[2]=-fmul(fmul(a,d),w); m[3]=-fmul(fmul(b,c),h); m[4]=fmul(d,h); m[5]=fmul(fmul(a,c),h); m[6]=fmul(a,l); m[7]=0; m[8]=fmul(b,l); m[9]=x; m[10]=y; m[11]=z; }
/* a joint on a: at x y z of it, turned forwards by r, sidewards by s */
HOT static void joint(Mat* o,const Mat* a,s32 x,s32 y,s32 z,s32 r,s32 s) { s32 c=fsin(r),d=fcos(r),e=fsin(s),f=fcos(s); const s32* m=a->m; for (int k=0;k<3;k++) { s32 X=m[k],Y=m[3+k],Z=m[6+k]; s32 t=fmul(Y,d)+fmul(Z,c); o->m[6+k]=fmul(Z,d)-fmul(Y,c); o->m[k]=fmul(X,f)+fmul(t,e); o->m[3+k]=fmul(t,f)-fmul(X,e); o->m[9+k]=m[9+k]+fmul(X,x)+fmul(Y,y)+fmul(Z,z); } }
#ifndef FIGFAR
#define FIGFAR (40*ONE)
#endif
HOT static void figure(const Man* p,s32 size,u32 shirt,u32 legs) { s32 x=wrap(p->x-cam.x),z=wrap(p->z-cam.z),y=height(p->x,p->z)-cam.y; if (!seen(x,y+size*3/4,z,size,FIGFAR)) return; Mat w,a,b; s32 s=fsin(p->ph),c=fcos(p->ph),sw=p->hit?ONE*2:ONE; stand(&w,x,y+size*68/100+fmul(iabs(c),size/24),z,p->a,p->hit?p->hit*150:0,size,size,size);
	r_mesh(M_BODY,&w,shirt); joint(&a,&w,0,F(.5),0,fsin(p->ph*2)/8,0); r_mesh(M_HEAD,&a,0xffb0d0f0); for (int k=0;k<2;k++) { s32 q=k?-s:s,o=k?ONE:-ONE; joint(&a,&w,o*9/100,0,0,fmul(q,sw)*7/4,0); r_mesh(M_LIMB,&a,legs); joint(&b,&a,0,F(-.33),0,-(ONE+(k?-c:c))*3/2,0); r_mesh(M_LIMB,&b,legs);
		joint(&a,&w,o*26/100,F(.45),0,-fmul(q,sw)*7/4+(p->hit?9000:0),k?1500:-1500); r_mesh(M_LIMB,&a,shirt); joint(&b,&a,0,F(-.33),0,5000,0); r_mesh(M_LIMB,&b,0xffb0d0f0); } }
/* a picture that always faces the camera */
HOT static void bill(int tex,s32 x,s32 y,s32 z,s32 w,s32 h,u32 c) { s32 p[4][3]; for (int k=0;k<3;k++) { s32 a=fmul(rgt[k],w),b=fmul(upp[k],h); s32 o=k==0?x:k==1?y:z; p[0][k]=o-a+b; p[1][k]=o+a+b; p[2][k]=o+a-b; p[3][k]=o-a-b; } r_quad(tex,(const s32(*)[3])p,c,1); }
static void shadow(s32 x,s32 y,s32 z,s32 r) { s32 p[4][3]={{x-r,y,z-r},{x+r,y,z-r},{x+r,y,z+r},{x-r,y,z+r}}; r_quad(T_GLOW,(const s32(*)[3])p,0xa0101010,0); }
static const u32 tint[8]={0xff6060f0,0xfff0a050,0xff60d070,0xff50d0f0,0xffe070e0,0xffe0e0e0,0xffe0d050,0xff5080ff};
#ifndef TREES
#define TREES 900
#endif
#ifndef TREEMAX
#define TREEMAX 1200
#endif
/* where trees stand, 64 parts of the world one after another: not in water, not on the road, not in the middle */
typedef struct { s16 x,y,z,a,s,rare; } Tree; static Tree tree[TREEMAX]; static u16 treeat[65];
static void forest(void) { int n=0; for (int c=0;c<64;c++) { BREATH(300); treeat[c]=(u16)n; for (int k=0;k<64;k++) { int u=(c&7)*8+(k&7),v=(c>>3)*8+(k>>3); int r=(int)hash((u32)u+100,(u32)v); if (r>=TREES||n>=TREEMAX) continue; s32 h=hmap[v][u]; if (h<WATER+300||(u>=20&&u<44&&v>=20&&v<44)) continue; int near=0; for (int q=0;q<ROADS;q+=2) if (iabs(road[q].x-u*ONE)+iabs(road[q].z-v*ONE)<ONE*7/2) near=1; if (near) continue; Tree* t=&tree[n++]; t->x=(s16)(((k&7)-4)*ONE); t->z=(s16)(((k>>3)-4)*ONE); t->y=(s16)(h-100); t->a=(s16)(hash((u32)u,(u32)v)*16); t->s=(s16)(3300+(s32)(hash((u32)u,(u32)v+9)>>1)); t->rare=(s16)r; } } treeat[64]=(u16)n;
	for (int c=0;c<64;c++) for (int i=treeat[c]+1;i<treeat[c+1];i++) { Tree t=tree[i]; int j=i; for (;j>treeat[c]&&tree[j-1].rare>t.rare;j--) tree[j]=tree[j-1]; tree[j]=t; } }
HOT static void land(s32 far,int trees) { int cx=(cam.x>>15)&7,cz=(cam.z>>15)&7; int n=(int)(far>>15)+1; if (n>4) n=4; for (int j=-n;j<=(n>3?3:n);j++) for (int i=-n;i<=(n>3?3:n);i++) { int a=(cx+i)&7,b=(cz+j)&7; s32 x=((cx+i)*8+4)*ONE-cam.x,z=((cz+j)*8+4)*ONE-cam.z; if (!seen(x,-cam.y,z,7*ONE,far)) continue; s32 ax=iabs(x),az=iabs(z); r_chunk(a,b,x,-cam.y,z,ax>az?ax+az/2:az+ax/2); }
#ifdef BAKED
	if (trees) for (int j=-n;j<=(n>3?3:n);j++) for (int i=-n;i<=(n>3?3:n);i++) { int c=((cz+j)&7)*8+((cx+i)&7); s32 x=((cx+i)*8+4)*ONE-cam.x,z=((cz+j)*8+4)*ONE-cam.z; if (seen(x,-cam.y,z,7*ONE,far)) r_trees(c,x,-cam.y,z,trees); } }
#else
	if (trees) for (int j=-n;j<=(n>3?3:n);j++) for (int i=-n;i<=(n>3?3:n);i++) { int c=((cz+j)&7)*8+((cx+i)&7); s32 x=((cx+i)*8+4)*ONE-cam.x,z=((cz+j)*8+4)*ONE-cam.z; if (!seen(x,-cam.y,z,7*ONE,far)) continue; for (const Tree* t=&tree[treeat[c]],*e=&tree[treeat[c+1]];t<e;t++) { if (t->rare>=trees) continue; s32 tx=x+t->x,ty=t->y-cam.y,tz=z+t->z; if (!seen(tx,ty+ONE,tz,ONE,far)) continue; Mat m; stand(&m,tx,ty,tz,t->a,0,t->s,t->s,t->s); r_mesh(M_TREE,&m,0xffffffff); } } }
#endif
static void roads(s32 far) { for (int i=0;i<ROADS;i++) { s32 x=wrap(road[i].x-cam.x),z=wrap(road[i].z-cam.z),y=road[i].y-cam.y; if (seen(x,y,z,2*ONE,far)) r_road(i,x,y,z); } }
/* what stands beside the road at place i, on side k; x y z: that place from the camera */
static void house(int i,int k,s32 x,s32 y,s32 z) { u32 h=hash((u32)i,(u32)k+77); s32 o=(k?1:-1)*(3*ONE+(s32)(h>>2)),c=fcos(road[i].a),s=fsin(road[i].a); Mat m; if ((i/HOUSESTEP)&1) { o-=(k?1:-1)*(ONE*6/5); stand(&m,x+fmul(c,o),y-200,z-fmul(s,o),road[i].a+(k?32768:0),0,ONE,ONE,ONE); r_mesh(M_LAMP,&m,0xffb0b0b0); } else { stand(&m,x+fmul(c,o),y-600,z-fmul(s,o),road[i].a,0,ONE,ONE+(s32)h,ONE); r_mesh(M_HOUSE,&m,tint[h&7]|0xff909090); } }
static void houses(s32 far) { for (int i=0;i<ROADS;i+=HOUSESTEP) { s32 x=wrap(road[i].x-cam.x),z=wrap(road[i].z-cam.z),y=road[i].y-cam.y; if (!seen(x,y+ONE,z,6*ONE,far)) continue;
#ifdef BAKED
		r_houses(i,x,y,z);
#else
		for (int k=0;k<2;k++) { s32 o=(k?1:-1)*4*ONE; if (seen(x+fmul(fcos(road[i].a),o),y+ONE,z-fmul(fsin(road[i].a),o),2*ONE,far)) house(i,k,x,y,z); }
#endif
	} }
HOT static void scenery(void) {
	if (scene==0) { land(FAR0,TREES); for (int i=0;i<N_SHIP;i++) { Ship* p=&ship[i]; s32 x=wrap(p->x-cam.x),y=p->y-cam.y,z=wrap(p->z-cam.z); if (!seen(x,y,z,ONE,40*ONE)) continue; Mat m; stand(&m,x,y,z,p->kind==2?step*900:p->a,p->kind==2?0:-p->b,ONE,ONE,ONE); r_mesh(p->kind==2?M_SAUCER:M_SHIP,&m,tint[i&7]); }
		for (int i=0;i<N_SHIP;i++) { Ship* p=&ship[i]; if (p->kind==2) continue; s32 x=wrap(p->x-fsin(p->a)*3/4-cam.x),y=p->y-cam.y,z=wrap(p->z-fcos(p->a)*3/4-cam.z); if (seen(x,y,z,ONE,24*ONE)) bill(T_GLOW,x,y,z,1300+((step&3)<<7),1300,0xc040a0ff); } }
	if (scene==1) { land(FAR1,TREES*2/3); roads(FAR1); houses(FAR1); for (int i=0;i<N_CAR;i++) { Car* c=&car[i]; s32 x=wrap(c->x-cam.x),y=c->y-cam.y+60,z=wrap(c->z-cam.z); if (!seen(x,y,z,ONE,FAR1)) continue; Mat m; stand(&m,x,y,z,c->a+(c->want-c->lane)*2,(c->want-c->lane)/4,ONE,ONE,ONE); r_mesh(M_CAR,&m,tint[i&7]); r_mesh(M_WHEELS,&m,0xff404040); }
		for (int i=0;i<N_CAR;i++) { Car* c=&car[i]; s32 x=wrap(c->x-cam.x),y=c->y-cam.y,z=wrap(c->z-cam.z); if (!seen(x,y,z,ONE,16*ONE)) continue; shadow(x,y+100,z,ONE*9/10); s32 a=fsin(c->a),b=fcos(c->a); for (int k=-1;k<2;k+=2) bill(T_GLOW,x-a*8/10+k*b/4,y+1300,z-b*8/10-k*a/4,900,900,0xd03030ff); } }
	if (scene==2||scene==3) { land(FAR2,0); for (int i=0;i<WAY/2*WAY/2;i++) { int x=i%(WAY/2),y=i/(WAY/2); if (x==0||y==0||x==WAY/2-1||y==WAY/2-1||!wall[(y*2)*WAY+x*2]||scene==3) continue; s32 X=wrap((24+x)*ONE+ONE/2-cam.x),Z=wrap((24+y)*ONE+ONE/2-cam.z); if (!seen(X,-cam.y,Z,ONE,FAR2)) continue; Mat m; stand(&m,X,-cam.y,Z,0,0,ONE*95/100,ONE*9/10,ONE*95/100); r_mesh(M_CRATE,&m,0xffc0d8e8); } }
	if (scene==2) { for (int i=0;i<N_MAN;i++) figure(&man[i],ONE*6/5,man[i].team?0xff5060f0:0xfff08040,man[i].team?0xff303050:0xff504030); for (int i=0;i<N_MAN;i++) { s32 x=wrap(man[i].x-cam.x),z=wrap(man[i].z-cam.z); if (seen(x,-cam.y,z,ONE,FAR2)) shadow(x,120-cam.y,z,ONE/2); if (man[i].hit) bill(T_GLOW,x,ONE*3/2-cam.y,z,ONE/2,ONE/2,(u32)man[i].hit*6<<24|0x60ffff); } }
	if (scene==3) { for (int i=0;i<N_BALL;i++) { Ball* b=&ball[i]; s32 x=wrap(b->x-cam.x),y=b->y-cam.y,z=wrap(b->z-cam.z); if (!seen(x,y,z,ONE*6/10,FAR2)) continue; Mat m; stand(&m,x,y,z,b->x*2+b->z,b->y*3,ONE,ONE,ONE); r_mesh(M_BALL,&m,tint[i&7]|0xff808080); }
		for (int i=0;i<4;i++) { Man g; s32 a=i*16384+step*40; g.x=32*ONE+3*fsin(a); g.z=32*ONE+3*fcos(a); g.a=(a+16384)&65535; g.ph=(step*450+i*9000)&65535; g.hit=0; figure(&g,3*ONE,tint[i],0xff505050); }
		for (int i=0;i<N_FIRE;i++) { s32 a=i*65536/N_FIRE+step*30,r=4+(i&1)*2; s32 x=wrap(32*ONE+r*fsin(a)-cam.x),z=wrap(32*ONE+r*fcos(a)-cam.z); if (seen(x,ONE-cam.y,z,2*ONE,FAR2)) bill(T_FIRE,x,ONE*5/4-cam.y,z,ONE,ONE*3/2,0xe0ffffff); }
		for (int i=0;i<N_BEAM;i++) { s32 a=step*(200+i*37)+i*9000; s32 p[4][3]; s32 X=wrap(32*ONE-cam.x),Z=wrap(32*ONE-cam.z),s=fsin(a),c=fcos(a); s32 px=c/8,pz=-s/8; s32 y0=3*ONE-cam.y,y1=ONE+iabs(fsin(a*2+i*3000))*2-cam.y; p[0][0]=X-px; p[0][1]=y0+1000; p[0][2]=Z-pz; p[1][0]=X+px; p[1][1]=y0-1000; p[1][2]=Z+pz; p[2][0]=X+9*s+px*4; p[2][1]=y1-3000; p[2][2]=Z+9*c+pz*4; p[3][0]=X+9*s-px*4; p[3][1]=y1+3000; p[3][2]=Z+9*c-pz*4; r_quad(T_GLOW,(const s32(*)[3])p,0xb0000000|(tint[i&7]&0xffffff),1); }
		for (int i=0;i<N_SPARK;i++) { Spark* p=&spark[i]; s32 x=wrap(p->x-cam.x),y=p->y-cam.y,z=wrap(p->z-cam.z); if (!seen(x,y,z,ONE/4,FAR2)) continue; s32 t=p->t>31?31:p->t; bill(T_GLOW,x,y,z,ONE/6,ONE/6,(u32)(t*8)<<24|(i&1?0x40b0ff:0x3060ff)); } } }
