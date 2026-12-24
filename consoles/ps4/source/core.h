/* core.h : everything the four scenes need that is the same on every console: numbers, pictures, shapes, the eye.
   The console's own part comes before this file. It says how big things are (P_...) and gives:
   vb           counts the picture changes of the screen, 60 a second
   be_alloc     memory that the picture chip can read
   be_tex       a picture of TS by TS points for one number, be_texup the same picture again, changed
   be_norm      a picture that says how rough a surface is
   be_draw, be_quads, be_state, be_view, be_clear, be_glow, be_begin, be_end */
#include "data.h"
#include "font.h"
#define W P_WIDE
#define H 448
#define TM (TS-1)
static i32 isin(i32 a) { return sint[a&1023]; } static i32 icos(i32 a) { return sint[(a&1023)+256]; }
static U32 rs; static U32 rnd(void) { rs=rs*1103515245u+12345u; return rs>>16; }

/* ---- pictures on the surfaces, all made here by formula: one byte for a point, colours from a list of 256 ---- */
enum { T_FONT,T_GRASS,T_ROCK,T_SNOW,T_WATER,T_SKY,T_SKY2,T_HULL,T_CHROME,T_DOT,T_PUFF,T_ROAD,T_WALL,T_WALL2,T_TREE,T_CLOTH,T_SKIN,T_FLOOR,T_METAL,T_FIRE,T_RAIL,T_BEAM,T_SCREEN,T_PAINT,TEXN, PALN=TEXN+12 };
static U8 px[TEXN][TS*TS]; static U32 pal[PALN][256]; /* 0xAABBGGRR */
static short texid[TEXN][PALN]; static int texs; static signed char rough[TEXN];
static U32 hash2(int x,int y,int s) { U32 h=x*374761393u+y*668265263u+s*2147483647u; h=(h^h>>13)*1274126177u; return h^h>>16; }
/* smooth chance, repeats after p cells, 0 to 1 */
static float noise(float x,float y,int p,int s) { int a=(int)floorf(x),b=(int)floorf(y); float u=x-a,v=y-b; u=u*u*(3-2*u); v=v*v*(3-2*v);
	#define N_(i,j) ((hash2(((a+i)%p+p)%p,((b+j)%p+p)%p,s)&0xFFFF)/65535.f)
	return (N_(0,0)*(1-u)+N_(1,0)*u)*(1-v)+(N_(0,1)*(1-u)+N_(1,1)*u)*v; }
static float fbm(float x,float y,int p,int s,int o) { float r=0,a=.5f,t=0; for (;o--;) { r+=a*noise(x,y,p,s); t+=a; a*=.55f; x*=2; y*=2; p*=2; s+=7; } return r/t; }
static int clampi(int v,int a,int b) { return v<a?a:v>b?b:v; } static float clampf(float v,float a,float b) { return v<a?a:v>b?b:v; }
/* colours from a few stops: position, 0xAABBGGRR (AA up to 80, becomes 255) */
static void ramp(int p,int n,const U32* s) { for (int i=0;i<256;i++) { int k=0; while (k<n-2&&(U32)i>s[k*2+2]) k++; int a=s[k*2],b=s[k*2+2],t=i<a?0:i>b?256:(i-a)*256/(b-a); U32 c=0; for (int j=0;j<32;j+=8) { U32 q=(((s[k*2+1]>>j&255)*(256-t)+(s[k*2+3]>>j&255)*t)>>8)&255; if (j==24) q=q*2>255?255:q*2; c|=q<<j; } pal[p][i]=c; } }
#define RAMP(p,...) do { static const U32 s_[]={__VA_ARGS__}; ramp(p,sizeof s_/8,s_); } while (0)
static U32 pic[TS*TS]; static void colour(int t,int p) { const U8* q=px[t]; const U32* l=pal[p]; for (int i=0;i<TS*TS;i++) pic[i]=l[q[i]]; }
static void give(int t,int p) { colour(t,p); texid[t][p]=texs; be_tex(texs++,pic,t); }
static void bumps(int t,float k) { const U8* q=px[t]; for (int y=0;y<TS;y++) for (int x=0;x<TS;x++) { float a=(q[y*TS+((x-1)&TM)]-q[y*TS+((x+1)&TM)])*k*(TS/128.f),b=(q[((y-1)&TM)*TS+x]-q[((y+1)&TM)*TS+x])*k*(TS/128.f),d=1/sqrtf(a*a+b*b+1); pic[y*TS+x]=0xFF000000u|(U32)(d*127+128)<<16|(U32)(b*d*127+128)<<8|(U32)(a*d*127+128); } be_norm(t,pic); rough[t]=1; }
static void textures(void) {
	for (int g=0;g<64;g++) for (int y=0;y<12*TS/128;y++) for (int x=0;x<8*TS/128;x++) px[T_FONT][((g>>4)*12*TS/128+y)*TS+(g&15)*8*TS/128+x]=font[g][y*128/TS]>>(x*128/TS)&1?255:0;
	for (int Y=0;Y<TS;Y++) for (int X=0;X<TS;X++) { int i=Y*TS+X,x=X*128/TS,y=Y*128/TS; float u=X/(float)TS,v=Y/(float)TS,n=fbm(u*8,v*8,8,1,P_OCT),m=fbm(u*4,v*4,4,31,P_OCT+1),cx=u*2-1,cy=v*2-1,d=sqrtf(cx*cx+cy*cy);
		#define P(t,e) px[t][i]=clampi((int)(e),0,255)
		P(T_GRASS,(n*.6f+(hash2(X,Y,3)&255)/255.f*.4f)*255); { float k=fbm(u*4,v*8+m*2,8,11,P_OCT+1); P(T_ROCK,(k-.2f)*420); } P(T_SNOW,150+n*150);
		{ float c=fbm(u*6,v*6,6,77,P_OCT+1); c=clampf((c-.48f)*4,0,1)*clampf(v*5-.4f,0,1)*clampf((1-v)*6,0,1); int g=v*127; P(T_SKY,c>.02f?128+c*127:g); P(T_SKY2,(hash2(X,Y,9)&1023)<5?200+(hash2(X,Y,10)&55):g); }
		{ int a=x&31,b=(y+((x>>5)&1)*16)&31; int e=a==0||b==0,l=a==1||b==1; P(T_HULL,(e?60:l?230:150)+((int)(hash2(x>>5,(y+((x>>5)&1)*16)>>5,5)&63)-32)*!e+n*30+((a==5||a==27)&&(b==5||b==27)?-70:0)); }
		{ float k=cy<0?.55f+.45f*powf(clampf(-cy,0,1),.7f):.12f+.35f*cy; k+=.25f*(noise(u*8,1,8,4)-.5f)*(fabsf(cy)<.12f); if (d<1&&cy<-.45f&&cy>-.62f&&fabsf(cx)<.4f) k=1; P(T_CHROME,k*255); }
		P(T_DOT,powf(clampf(1.02f-d*1.05f,0,1),2)*255); P(T_PUFF,clampf((1-d)*1.6f-(1-fbm(u*5,v*5,5,5,P_OCT))*.8f,0,1)*255); P(T_FIRE,clampf((1-d)*2-(1-fbm(u*6,v*6,6,8,P_OCT))*1.1f,0,1)*255);
		P(T_ROAD,(x<5||x>122)?235:(abs(x-64)<2&&(y&63)<36)?235:70+n*70+(hash2(X,Y,4)&31)-((x>26&&x<42)||(x>86&&x<102))*18);
		{ int a=x&15,b=y&15,w=a>3&&a<13&&b>3&&b<13; U32 q=hash2(x>>4,y>>4,6); P(T_WALL,w?(q&7)<3?200+(q>>8&40)+(b-4)*1:130+(b-3)*5:30+n*70); w=b>2&&b<11&&a!=0; q=hash2(x>>3,y>>4,12); P(T_WALL2,w?(q&3)==0?205+(q>>8&40):128+a*3:20+n*60); }
		{ float t=cy*.5f+.5f; float e=t*.62f-fabsf(cx)+(fbm(u*10,v*10,10,14,P_OCT-1)-.5f)*.5f*clampf(t*5-.3f,0,1)+.06f*sinf(t*40); int trunk=fabsf(cx)<.07f&&t>.85f; P(T_TREE,trunk?20:t<.9f&&e>0&&t>.03f?70+fbm(u*16,v*16,16,15,2)*180:0); }
		P(T_CLOTH,120+50*sinf(u*6.2832f*8)*sinf(v*6.2832f*8)+(n-.5f)*160); P(T_SKIN,150+n*80);
		{ int a=x&63,b=y&63,e=a<2||b<2; P(T_FLOOR,e?20:((x>>6^y>>6)&1?170:90)+m*60); } { int a=x&63,b=y&31,e=a<2||b<2; P(T_METAL,e?40:120+n*90+(a==2||b==2)*60+((x*5+y*3)%37==0)*30); }
		P(T_RAIL,y<12||y>116?30:(x+y)%64<32?250:60); P(T_BEAM,powf(clampf(1-fabsf(cx),0,1),1.5f)*(1-v)*255); { int a=(x>>3),b=y; float l=.5f+.5f*sinf(a*1.7f)*sinf(a*.6f+2); P(T_SCREEN,(127-b)/128.f<l&&(x&7)<6&&(y&7)<6?90+(127-b):10); }
		{ int a=y&63; P(T_PAINT,a<8?250:a<12?30:140+n*40); } }
	RAMP(T_FONT,0,0x00FFFFFF,255,0x80FFFFFF); RAMP(T_GRASS,0,0x80123818,140,0x80307A38,255,0x8068B060); RAMP(T_ROCK,0,0x80283038,130,0x80607080,255,0x80A0B4C4); RAMP(T_SNOW,0,0x80C0A090,255,0x80FFFFFF);
	RAMP(T_WATER,0,0x5060300C,150,0x60A0682C,220,0x68D0A860,255,0x78FFFFFF); RAMP(T_SKY,0,0x80903818,90,0x80E09858,127,0x80F8E0C8,128,0x80F0C8A0,255,0x80FFFFFF); RAMP(T_SKY2,0,0x80200804,80,0x80502018,127,0x80703890,128,0x80402020,255,0x80FFFFFF);
	RAMP(T_HULL,0,0x80302820,255,0x80F0F0F0); RAMP(T_CHROME,0,0x80100C08,60,0x80404850,130,0x80B08050,200,0x80F0C090,255,0x80FFFFFF); RAMP(T_DOT,0,0x00FFFFFF,255,0x80FFFFFF); RAMP(T_PUFF,0,0x00FFFFFF,255,0x60FFFFFF); RAMP(T_FIRE,0,0x00000000,60,0x40000860,130,0x802060F0,200,0x8060D0FF,255,0x80FFFFFF);
	RAMP(T_ROAD,0,0x80181818,200,0x80686464,235,0x80E0E0E0,255,0x80FFFFFF); RAMP(T_WALL,0,0x80404858,110,0x80788898,128,0x80402818,195,0x80906840,200,0x8060C8FF,255,0x80C0F0FF); RAMP(T_WALL2,0,0x80282420,100,0x80585048,128,0x80504020,195,0x80B09060,205,0x80FFE090,255,0x80FFFFD0);
	RAMP(T_TREE,0,0x00103010,1,0x00103010,20,0x80204060,40,0x80204060,60,0x80103010,255,0x8060C050); RAMP(T_CLOTH,0,0x80201060,255,0x806050FF); RAMP(T_SKIN,0,0x80203050,255,0x80A0C8F8); RAMP(T_FLOOR,0,0x60181410,255,0x60C0B0A0); RAMP(T_METAL,0,0x80201C18,255,0x80C8C0B0); RAMP(T_RAIL,0,0x80202020,60,0x802020D0,250,0x80F0F0F0,255,0x80FFFFFF);
	RAMP(T_BEAM,0,0x00FFFFFF,255,0x80FFFFFF); RAMP(T_SCREEN,0,0x80100804,60,0x80100804,90,0x8000FF40,150,0x8000E0FF,217,0x804020FF,255,0x80FFFFFF); RAMP(T_PAINT,0,0x80202020,255,0x80F0F0F0);
	static const U32 dye[12]={0x804040FF,0x80FF8040,0x8040E060,0x8020C0FF,0x80FF40C0,0x80E0E0E0,0x8080FFFF,0x80FFC040,0x806020A0,0x80404040,0x8060FF20,0x80A060FF};
	for (int i=0;i<12;i++) { U32 s[4]={0,0,255,dye[i]}; s[1]=0x80000000|((dye[i]>>2)&0x3F3F3F); ramp(TEXN+i,2,s); }
	for (int t=0;t<TEXN;t++) if (t!=T_CLOTH) give(t,t); for (int i=0;i<12;i++) { give(T_HULL,TEXN+i); give(T_SKIN,TEXN+i); give(T_CLOTH,TEXN+i); } give(T_PAINT,TEXN); give(T_PAINT,TEXN+1); give(T_FLOOR,T_ROAD);
	bumps(T_GRASS,.006f); bumps(T_ROCK,.012f); bumps(T_HULL,.012f); bumps(T_ROAD,.005f); bumps(T_WALL,.008f); bumps(T_WALL2,.008f); bumps(T_FLOOR,.006f); bumps(T_METAL,.012f); bumps(T_CLOTH,.010f); bumps(T_PAINT,.008f); }
static void water(int t) { static i16 w[2][TS]; for (int j=0;j<TS;j++) { int i=j*128/TS*8+(j*8*128/TS&7); w[0][j]=(isin(i+t*3)+isin(i*3-t*5)/2)>>6; w[1][j]=(isin(i*2+t*4)+isin(i*5+t*7)/2)>>6; } U8* p=px[T_WATER]; for (int y=0;y<TS;y++) for (int x=0;x<TS;x++) { int v=w[0][(x+(w[1][y]>>3)*(TS/128))&TM]+w[1][(y+x)&TM]; *p++=128+(v>>1); } colour(T_WATER,T_WATER); be_texup(texid[T_WATER][T_WATER],pic); }

/* ---- shapes: strips of points ---- */
typedef struct { float x,y,z; } V3;
static Vert *ar,*arend; static Mesh* mm; static float msc; static int mlast; static V3 mbase;
static void addv(const Vert* v) { if (ar>=arend) { ar=be_alloc(65536*sizeof(Vert)); arend=ar+65536; } *ar++=*v; mm->nv++; }
static void pt(V3 p,V3 n,float b,float s,float t,int start) { Vert v; v.p[0]=lrintf(p.x*msc); v.p[1]=lrintf(p.y*msc); v.p[2]=lrintf(p.z*msc); v.p[3]=1; v.n[0]=lrintf(n.x*127)+128; v.n[1]=lrintf(n.y*127)+128; v.n[2]=lrintf(n.z*127)+128; v.n[3]=clampi(lrintf(b*255),0,255); v.t[0]=lrintf(s*4096); v.t[1]=lrintf(t*4096);
	if (start&&!mlast&&mm->nv) { Vert l=ar[-1]; addv(&l); if (mm->nv&1) addv(&l); addv(&v); } addv(&v); mlast=start; float d=sqrtf(p.x*p.x+p.y*p.y+p.z*p.z); if (d>mm->rad) mm->rad=d; }
#define MOSTPOINTS 24000
static void mopen(Mesh* m,float biggest,int unused) { mm=m; if (arend-ar<MOSTPOINTS) { ar=be_alloc(65536*sizeof(Vert)); arend=ar+65536; } m->v=ar; m->nv=0; m->rad=0; msc=32000/biggest; m->s=1/msc; mlast=1; }
static void mclose(void) { be_mesh(mm); }
static V3 v3(float x,float y,float z) { V3 r; r.x=x; r.y=y; r.z=z; return r; } static V3 vsub(V3 a,V3 b) { return v3(a.x-b.x,a.y-b.y,a.z-b.z); }
static V3 vnorm(V3 a) { float d=sqrtf(a.x*a.x+a.y*a.y+a.z*a.z); return d<1e-9f?v3(0,1,0):v3(a.x/d,a.y/d,a.z/d); } static V3 vcross(V3 a,V3 b) { return v3(a.y*b.z-a.z*b.y,a.z*b.x-a.x*b.z,a.x*b.y-a.y*b.x); }
/* a cloth of nu by nv points; closed: the last column is the first one again */
#define GP 100
static V3 gp[GP*GP]; static float gb[GP*GP];
static void grid(int nu,int nv,int closed,float su,float sv,int flip) { static V3 n[GP*GP]; for (int j=0;j<nv;j++) for (int i=0;i<nu;i++) { int a=i?i-1:closed?nu-2:0,b=i<nu-1?i+1:closed?1:nu-1,c=j?j-1:0,d=j<nv-1?j+1:nv-1; V3 e=vsub(gp[j*nu+b],gp[j*nu+a]),f=vsub(gp[d*nu+i],gp[c*nu+i]); if (e.x*e.x+e.y*e.y+e.z*e.z<1e-9f) { int k=j?j-1:1; e=vsub(gp[k*nu+b],gp[k*nu+a]); } V3 q=vnorm(vcross(f,e)); n[j*nu+i]=flip?v3(-q.x,-q.y,-q.z):q; }
	for (int j=0;j<nv-1;j++) for (int i=0;i<nu;i++) for (int k=0;k<2;k++) { int q=(j+k)*nu+i; pt(gp[q],n[q],gb[q],i*su/(nu-1)-(su>7?su/2:0),(j+k)*sv/(nv-1)-(sv>7?sv/2:0),i==0); } }
static void gfill(float b) { for (int i=0;i<GP*GP;i++) gb[i]=b; }
#define FINE(n) (((n)-1)*P_FINE+1) /* how many points a round thing has */
/* a rounded body around the y axis from y0 to y1; r0 r1 how thick at the ends */
static void body(V3 c,float rx,float y0,float y1,float rz,float r0,float r1,int nu,int nv,float su,float sv) { nu=FINE(nu); nv=FINE(nv); for (int j=0;j<nv;j++) { float t=(float)j/(nv-1),k=sinf(t*3.14159f),q=powf(k<0?0:k,.45f)*(r0+(r1-r0)*t),y=y0+(y1-y0)*(.5f-.5f*cosf(t*3.14159f)); for (int i=0;i<nu;i++) { float a=i*6.28318f/(nu-1); gp[j*nu+i]=v3(c.x+rx*q*cosf(a),c.y+y,c.z+rz*q*sinf(a)); } } grid(nu,nv,1,su,sv,1); }
static void face(V3 a,V3 b,V3 c,V3 d,float s,float t,float br) { V3 n=vnorm(vcross(vsub(c,a),vsub(b,a))); n=v3(-n.x,-n.y,-n.z); pt(a,n,br,0,t,1); pt(b,n,br,s,t,1); pt(c,n,br,0,0,0); pt(d,n,br,s,0,0); }
static void pbox(float x,float y,float z,float w,float h,float d,float s,float t) { V3 p[8]; for (int i=0;i<8;i++) p[i]=v3(x+(i&1?w:-w),y+(i&2?h:0),z+(i&4?d:-d)); face(p[1],p[0],p[3],p[2],s,t,1); face(p[4],p[5],p[6],p[7],s,t,1); face(p[0],p[4],p[2],p[6],s,t,1); face(p[5],p[1],p[7],p[3],s,t,1); face(p[2],p[6],p[3],p[7],.4f,.1f,1); }

/* ---- the eye ---- */
typedef struct { float m[3][3]; V3 t; } Mtx; /* columns, then the place */
static Mtx view; static V3 eye; static float fx,fy,znear,zfar,fog0,fog1; static int mirrored; /* view: rows are the directions right, up, ahead */
static V3 lampdir[3]; static float lampcol[3][3],amb[3]; static U32 fogc;
static const Mtx ONE={{{1,0,0},{0,1,0},{0,0,1}},{0,0,0}};
static Mtx rot(float ay,float ax,float az) { float a=sinf(ax),b=cosf(ax),c=sinf(ay),d=cosf(ay),e=sinf(az),f=cosf(az); Mtx m; m.m[0][0]=d*f+c*a*e; m.m[1][0]=c*a*f-d*e; m.m[2][0]=c*b; m.m[0][1]=b*e; m.m[1][1]=b*f; m.m[2][1]=-a; m.m[0][2]=d*a*e-c*f; m.m[1][2]=d*a*f+c*e; m.m[2][2]=d*b; m.t=v3(0,0,0); return m; }
static V3 mdir(const Mtx* m,V3 p) { return v3(m->m[0][0]*p.x+m->m[1][0]*p.y+m->m[2][0]*p.z,m->m[0][1]*p.x+m->m[1][1]*p.y+m->m[2][1]*p.z,m->m[0][2]*p.x+m->m[1][2]*p.y+m->m[2][2]*p.z); }
static V3 mpt(const Mtx* m,V3 p) { V3 q=mdir(m,p); return v3(q.x+m->t.x,q.y+m->t.y,q.z+m->t.z); }
static Mtx mmul(const Mtx* a,const Mtx* b) { Mtx r; for (int i=0;i<3;i++) { V3 q=mdir(a,v3(b->m[i][0],b->m[i][1],b->m[i][2])); r.m[i][0]=q.x; r.m[i][1]=q.y; r.m[i][2]=q.z; } r.t=mpt(a,b->t); return r; }
static Mtx at(V3 p,float ay,float ax,float az) { Mtx m=rot(ay,ax,az); m.t=p; return m; }
static void look(V3 e,V3 to,float roll,float zoom,float n,float f) { V3 d=vnorm(vsub(to,e)),x=vnorm(vcross(v3(0,1,0),d)),y=vcross(d,x); float s=sinf(roll),c=cosf(roll); V3 X=v3(x.x*c+y.x*s,x.y*c+y.y*s,x.z*c+y.z*s),Y=v3(y.x*c-x.x*s,y.y*c-x.y*s,y.z*c-x.z*s); if (mirrored) X=v3(-X.x,-X.y,-X.z);
	view.m[0][0]=X.x; view.m[1][0]=X.y; view.m[2][0]=X.z; view.m[0][1]=Y.x; view.m[1][1]=Y.y; view.m[2][1]=Y.z; view.m[0][2]=d.x; view.m[1][2]=d.y; view.m[2][2]=d.z; eye=e; view.t=v3(0,0,0); V3 q=mdir(&view,e); view.t=v3(-q.x,-q.y,-q.z); fx=zoom*512/P_WIDE; fy=zoom*4/3; znear=n; zfar=f; }
static int seen(V3 p,float rad) { V3 q=mpt(&view,p); if (q.z<-rad||q.z>zfar+rad) return 0; float k=q.z+rad*1.6f; return fabsf(q.x)*fx<k+rad*fx&&fabsf(q.y)*fy<k+rad*fy; }
static int tris;
/* depth in the picture chip: 0 at the near end, 1 at the far end (P_ZGL: -1 to 1) */
#ifdef P_ZGL
#define ZA ((zfar+znear)/(zfar-znear))
#define ZB (-2*zfar*znear/(zfar-znear))
#else
#define ZA (zfar/(zfar-znear))
#define ZB (-zfar*znear/(zfar-znear))
#endif
/* kind: 0 lit, 1 shining (the picture is looked up by the normal), 2 the brightness of a point says how solid it is; 8 added: a wide thing, cut away later */
static void obj(const Mesh* m,const Mtx* w,int kind,float solid) { if (!m->nv||!seen(w->t,m->rad*1.01f*sqrtf(w->m[0][0]*w->m[0][0]+w->m[0][1]*w->m[0][1]+w->m[0][2]*w->m[0][2])*(kind>=8?3:1))) return; kind&=7; Mtx v=mmul(&view,w); Draw d; 
	for (int i=0;i<3;i++) { d.mvp[0][i]=v.m[i][0]*fx*m->s; d.mvp[1][i]=v.m[i][1]*fy*m->s; d.mvp[2][i]=v.m[i][2]*m->s*ZA; d.mvp[3][i]=v.m[i][2]*m->s; } d.mvp[0][3]=v.t.x*fx; d.mvp[1][3]=v.t.y*fy; d.mvp[2][3]=v.t.z*ZA+ZB; d.mvp[3][3]=v.t.z;
	float q=1/sqrtf(w->m[0][0]*w->m[0][0]+w->m[0][1]*w->m[0][1]+w->m[0][2]*w->m[0][2]); for (int k=0;k<3;k++) { for (int i=0;i<3;i++) { d.lamp[k][i]=(lampdir[k].x*w->m[i][0]+lampdir[k].y*w->m[i][1]+lampdir[k].z*w->m[i][2])*q; d.lcol[k][i]=lampcol[k][i]*(1/255.f); } d.amb[k]=amb[k]*(1/255.f); }
	for (int i=0;i<3;i++) { d.env[0][i]=v.m[i][0]*.49f*q; d.env[1][i]=-v.m[i][1]*.49f*q; } d.solid=solid*(1/255.f); d.fog[0]=-1/(fog1-fog0); d.fog[1]=fog1/(fog1-fog0); d.kind=kind; d.fogc=fogc; { V3 e=vsub(eye,w->t); for (int i=0;i<3;i++) d.eye[i]=(e.x*w->m[i][0]+e.y*w->m[i][1]+e.z*w->m[i][2])*q*q/m->s; } 
#ifdef P_WORLD /* for consoles that work out the light in the world itself */
	for (int r=0;r<3;r++) { for (int i=0;i<3;i++) { d.world[r][i]=w->m[i][r]*m->s; d.lampw[r][i]=(&lampdir[r].x)[i]; } d.world[r][3]=(&w->t.x)[r]; d.eyew[r]=(&eye.x)[r]; d.ahead[r]=view.m[r][2]; } d.za=ZA; d.zb=ZB; d.shade=!mirrored;
#endif
	be_draw(m,&d); tris+=m->nv; }
/* how things cover each other: 0 not at all see-through, 1 see-through, 2 light on top */
enum { PLAIN,BLEND,ADD }; static int lighty;
static void state(int t,int p,int mode,int holes,int test,int zwrite) { be_state(texid[t][p],mode,holes,test,zwrite,rough[t]?t:-1); }
#define SOLID PLAIN,0,1,1
static void fogcol(U32 c) { fogc=c; }
/* flat pictures that always face the eye */
static Quad qs[QUADS*4]; static int qn; static void qflush(void) { if (qn) be_quads(qs,qn); qn=0; }
static void q4(float x0,float y0,float x1,float y1,float z,float w,float u0,float v0,float u1,float v1,U32 col) { Quad* q=qs+qn*4; for (int i=0;i<4;i++) { int r=i==1||i==2,b=i>1; q[i].p[0]=r?x1:x0; q[i].p[1]=b?y1:y0; q[i].p[2]=z; q[i].p[3]=w; q[i].t[0]=r?u1:u0; q[i].t[1]=b?v1:v0; QCOL(q[i].c,col); } if (++qn==QUADS) qflush(); }
static void sopen(int t,int p,int mode) { be_state(texid[t][p],mode,0,1,0,-2); qn=0; }
static void sprite(V3 p,float size,U32 col) { V3 q=mpt(&view,p); if (q.z<znear*2||q.z>zfar) return; float x=q.x*fx,y=q.y*fy,w=size*fx,h=size*fy; if (x-w>q.z||x+w<-q.z||y-h>q.z||y+h<-q.z||w>3*q.z) return; q4(x-w,y+h,x+w,y-h,q.z*ZA+ZB,q.z,.003f,.003f,.997f,.997f,col); }
static void sclose(void) { qflush(); }
/* flat things in the plane of the screen, W by H */
#define SX(x) ((x)*(2.f/W)-1)
#define SY(y) (1-(y)*(2.f/H))
static void flatopen(int t) { be_state(texid[t][t],BLEND,0,0,0,-2); qn=0; }
static void rect(float x,float y,float w,float h,U32 c) { q4(SX(x),SY(y),SX(x+w),SY(y+h),0,1,.001f,.001f,.002f,.002f,c); }
static void text(float x,float y,float w,float h,U32 c,const char* s) { for (;*s;s++,x+=w*7/8) { int g=*s-32; if (g>0&&g<64) q4(SX(x),SY(y),SX(x+w*7/8),SY(y+h),0,1,((g&15)*8+.5f)/128,((g>>4)*12+.5f)/128,((g&15)*8+7.5f)/128,((g>>4)*12+11.5f)/128,c); } }
static void rectopen(void) { be_state(-1,BLEND,0,0,0,-2); qn=0; }
