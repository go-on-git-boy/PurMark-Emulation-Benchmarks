/* gx.h : what shapes.h is on the Dreamcast, for the DS. The 3D unit turns, lights and cuts the corners; the program works out where everything is.
   16 of the unit's own lengths are 1.0 of the scenes. How far away something is, is its w. */
#define HOT __attribute__((section(".itcm"),noinline))
#define FASTDATA __attribute__((section(".dtcm,\"aw\",%nobits @"))) /* 16 KB beside the processor; not cleared at the start */
#define APART __attribute__((noinline))
typedef Fx FX; /* the scenes are written with floats, see fx.h */
/* ---- numbers ---- */
s32 fxdiv(s32 a,s32 b) { R16(0x4000280)=1; R32(0x4000290)=(u32)a<<16; R32(0x4000294)=(u32)(a>>16); R32(0x4000298)=(u32)b; R32(0x400029C)=(u32)(b>>31); while (R16(0x4000280)&0x8000); return (s32)R32(0x40002A0); }
s32 fxroot(s32 a) { if (a<=0) return 0; R16(0x40002B0)=1; R32(0x40002B8)=(u32)a<<16; R32(0x40002BC)=(u32)a>>16; while (R16(0x40002B0)&0x8000); return (s32)R32(0x40002B4); }
static u32 root64(u64 a) { R16(0x40002B0)=1; R32(0x40002B8)=(u32)a; R32(0x40002BC)=(u32)(a>>32); while (R16(0x40002B0)&0x8000); return R32(0x40002B4); }
static FASTDATA s32 sines[1025];
#include "sines.h"
static INL Fx fsin(Fx x) { u32 a=(u32)x.v&65535,i=a>>6; s32 p=sines[i],q=sines[i+1]; return Fx::raw(p+((q-p)*(s32)(a&63)>>6)); } /* period 1 */
static INL Fx fcos(Fx x) { return fsin(Fx::raw(x.v+16384)); }
static INL Fx fabsf_(Fx x) { return x.v<0?-x:x; } static INL Fx fsqrt_(Fx x) { return Fx::raw(fxroot(x.v)); }
static u32 rs=1; static u32 rnd(void) { rs=rs*1103515245u+12345u; return rs>>8; }
static Fx rn(void) { return Fx::raw((s32)(rnd()&0xffff)); }
static Fx hash(int x,int y) { u32 h=(u32)x*374761393u+(u32)y*668265263u; h=(h^(h>>13))*1274126177u; return Fx::raw((s32)((h^(h>>16))&0xffff)); }
/* ---- pictures ---- */
enum { TX_NONE,TX_SKIN0,TX_TONGUE=9,TX_FLOOR,TX_AMP,TX_MAP,TX_SKY,TX_LIVE,TX_GLOW,TX_SMOKE,TX_LID,TX_LITTLE,TX_FIRE,TX_LOGO,TEXTURES };
static u32 texfmt[TEXTURES],texpal[TEXTURES]; static u8 texu[TEXTURES],texv[TEXTURES]; /* what u and v are shifted by */
#define SKIN_T(i) (TX_SKIN0+(i))
#define T565(a) (a)
#define T4444(a) (a)
static u32 live(int) { return TX_LIVE; }
/* ---- what the unit was told last ---- */
static u32 lasttex,lastpoly,pid; static int su,sv;
static INL void tex(u32 t) { if (t!=lasttex) { lasttex=t; GFX_TEX_FORMAT=texfmt[t]; GFX_PAL_FORMAT=texpal[t]; su=texu[t]; sv=texv[t]; } }
static INL void kind(u32 p) { if (p!=lastpoly) GFX_POLY_FORMAT=lastpoly=p; }
#define POLY(alpha,id,extra) ((u32)(alpha)<<16|(u32)(id)<<24|(extra))
#define BOTH (3u<<6)
#define FRONT (1u<<6) /* only what is turned to the eye */
#define FOG (1u<<15)
static u32 fogged=2u<<22,fogbit; static int glassy,added; /* see-through things; light that is added on the Dreamcast becomes cover here */
static u32 glasskind(int a) { a=added?a*3>>5:a>>3; pid=pid+1&31; return POLY(a<1?1:a>30?30:a,8+pid,BOTH); } /* neighbours need other numbers, or only the first of them is seen */
static INL u32 c15(u32 c) { return (c>>19&31)|(c>>11&31)<<5|(c>>3&31)<<10; }
#define V16(x,y,z) do { GFX_VERTEX16=((u32)(x)&0xffff)|(u32)(y)<<16; GFX_VERTEX16=(u32)(z)&0xffff; } while (0)
/* ---- the view ---- */
static FASTDATA Fx M[12],edge[4],LP[12],LL[3]; static Fx zoom=560; static int way,vs,isflat; enum { NOWHERE,OBJECT,EYE_,FLAT };
static void lens(void) { isflat=0; MATRIX_CONTROL=0; const s64 n=16384,f=230*65536; s32 a=(zoom/320).v>>4,b=(zoom/240).v>>4; s32 m[16]={a,0,0,0, 0,b,0,0, 0,0,(s32)(((f+n)<<12)/(f-n)),4096, 0,0,(s32)(-2*f*n/(f-n)),0}; for (int i=0;i<16;i++) MATRIX_LOAD4x4=(u32)m[i]; MATRIX_CONTROL=1; } /* what is in front of the eye onto the screen, .25 to 230 away */
static APART void view(Fx cx,Fx cy,Fx cz,Fx yaw,Fx pitch,Fx roll) { Fx s=fsin(yaw),c=fcos(yaw),sp=fsin(pitch),cp=fcos(pitch),R=fsin(roll),C=fcos(roll);
	Fx a[3]={c,0,-s},b[3]={s*sp,cp,c*sp}; for (int i=0;i<3;i++) { M[i]=a[i]*C+b[i]*R; M[4+i]=b[i]*C-a[i]*R; } M[8]=s*cp; M[9]=-sp; M[10]=c*cp;
	for (int i=0;i<12;i+=4) M[i+3]=-(M[i]*cx+M[i+1]*cy+M[i+2]*cz);
	Fx z=zoom/64,a1=1/fsqrt_(z*z+25),b1=1/fsqrt_(z*z+14.0625_x); edge[0]=z*a1; edge[1]=5*a1; edge[2]=z*b1; edge[3]=3.75_x*b1; way=NOWHERE; lens(); }
/* ---- light: a color for each of 64 steps from shade to sun ---- */
static Fx LX=0.48_x,LY=0.72_x,LZ=-0.5_x; static FASTDATA u32 lit[64]; static FASTDATA u16 lit5[64]; static Fx ambient=24; static u32 lightcol,shadecol_;
static APART void lights(Fx r0,Fx g0,Fx b0,Fx r1,Fx g1,Fx b1) { s32 a[3]={r0.v,g0.v,b0.v},d[3]={(r1.v-r0.v)/63,(g1.v-g0.v)/63,(b1.v-b0.v)/63}; for (int i=0;i<64;i++) { u32 c=0xff; for (int k=0;k<3;k++) { s32 v=a[k]*255>>16; c=c<<8|(u32)(v>255?255:v); a[k]+=d[k]; } lit[i]=c; lit5[i]=(u16)c15(c); } int e=(int)ambient; u32 p=c15(lit[e-9]),q=c15(lit[e+34>63?63:e+34]); u32 l=0; for (int k=0;k<15;k+=5) { int v=(int)(q>>k&31)-(int)(p>>k&31); l|=(u32)(v<0?0:v)<<k; } GFX_LIGHT_COLOR=0x7fff; GFX_DIFFUSE_AMBIENT=l; GFX_SPECULAR_EMISSION=p<<16; }
/* ---- poses: three rows of turned x, y, z and the place ---- */
typedef struct { Fx m[12]; } Pose; typedef struct { Fx x,y,z; } P3;
static P3 v3(Fx x,Fx y,Fx z) { P3 p={x,y,z}; return p; }
static Pose placed(Fx x,Fx y,Fx z,Fx turn,Fx size) { Fx s=fsin(turn)*size,c=fcos(turn)*size; Pose p={{c,0,s,x, 0,size,0,y, -s,0,c,z}}; return p; }
/* a part that turns around its own point: around z, then x, then y */
HOT static void turned(Pose* o,const Pose* p,Fx x,Fx y,Fx z,Fx rx,Fx ry,Fx rz,Fx size) { Fx s=fsin(rx),c=fcos(rx),S=fsin(ry),C=fcos(ry),t=fsin(rz),k=fcos(rz); Fx a[9]={C,S*s,S*c, 0,c,-s, -S,C*s,C*c},q[9]; for (int i=0;i<9;i+=3) { q[i]=(a[i]*k+a[i+1]*t)*size; q[i+1]=(a[i+1]*k-a[i]*t)*size; q[i+2]=a[i+2]*size; }
	Pose r; for (int i=0;i<12;i+=4) { const Fx* m=p->m+i; for (int e=0;e<3;e++) r.m[i+e]=m[0]*q[e]+m[1]*q[3+e]+m[2]*q[6+e]; r.m[i+3]=m[0]*x+m[1]*y+m[2]*z+m[3]; } *o=r; }
/* the same for a cat seen from behind, in one go: placed, nodding and leaning. Not mirrored as on the Dreamcast: that would show the insides here */
HOT static void seated(Pose* o,Fx x,Fx y,Fx z,Fx turn,Fx size,Fx rx,Fx rz) { Fx s=fsin(turn)*size,c=fcos(turn)*size,S=fsin(rx),C=fcos(rx),t=fsin(rz),k=fcos(rz),q6=S*t,q7=S*k; Fx* m=o->m; m[0]=c*k+s*q6; m[1]=s*q7-c*t; m[2]=s*C; m[3]=x; m[4]=size*(C*t); m[5]=size*(C*k); m[6]=-(size*S); m[7]=y; m[8]=c*q6-s*k; m[9]=s*t+c*q7; m[10]=c*C; m[11]=z; }
static const Pose* now_at;
HOT static void at(const Pose* p) { now_at=p; const Fx* q=p->m; for (int i=0;i<3;i++) { const Fx* v=M+i*4; for (int k=0;k<4;k++) { s64 e=(s64)v[0].v*q[k].v+(s64)v[1].v*q[4+k].v+(s64)v[2].v*q[8+k].v; LP[i*4+k]=Fx::raw((s32)(e>>16)+(k==3?v[3].v:0)); } } Fx l=36/fsqrt_(q[0]*q[0]+q[4]*q[4]+q[8]*q[8]); for (int k=0;k<3;k++) LL[k]=(q[k]*LX+q[4+k]*LY+q[8+k]*LZ)*l; way=NOWHERE; }
/* the place where corners are given from now on, 1.0 of them is 2^s */
static void ready(int s) { if (way==OBJECT&&vs==s) return; if (isflat) lens(); way=OBJECT; vs=s; for (int k=0;k<4;k++) for (int i=0;i<3;i++) MATRIX_LOAD4x3=k==3?LP[i*4+3].v:LP[i*4+k].v<<s; }
static void readyeye(int s) { if (way==EYE_&&vs==s) return; if (isflat) lens(); way=EYE_; vs=s; for (int i=0;i<12;i++) MATRIX_LOAD4x3=i<9&&i%4==0?65536<<s:0; }
#define NEAR_ 3 /* corners up to 64 away */
#define WIDE_ 5 /* up to 256 */
static void usexf(void) {}
static P3 world(P3 a) { const Fx* m=now_at->m; P3 r={m[0]*a.x+m[1]*a.y+m[2]*a.z+m[3],m[4]*a.x+m[5]*a.y+m[6]*a.z+m[7],m[8]*a.x+m[9]*a.y+m[10]*a.z+m[11]}; return r; }
/* can a ball at this place be seen */
static int seen(Fx x,Fx y,Fx z,Fx r) { Fx d=M[8]*x+M[9]*y+M[10]*z+M[11]; if (d<0.3_x-r) return 0; Fx s=fabsf_(M[0]*x+M[1]*y+M[2]*z+M[3]); if (s*edge[0]-d*edge[1]>=r) return 0; Fx h=fabsf_(M[4]*x+M[5]*y+M[6]*z+M[7]); return h*edge[2]-d*edge[3]<r; }
/* ---- corners ---- */
static INL u32 shorts(Fx u,Fx v) { return ((u32)(u.v>>8)&0xffff)<<16|((u32)(v.v>>8)&0xffff); } /* places in the picture: 8 bits behind the point */
static INL u32 uvreg(u32 p) { return ((u32)((s32)p>>16)<<su&0xffff)|((u32)(s32)(s16)p<<sv)<<16; }
static INL void uv_(u32 p) { GFX_TEX_COORD=((u32)((s32)p>>16)<<su&0xffff)|((u32)(s32)(s16)p<<sv)<<16; }
typedef struct { Fx x,y,z,iz; u32 c,uv; } RP; static int isopen;
static INL RP moved(Fx x,Fx y,Fx z) { RP p; p.x=x; p.y=y; p.z=z; p.iz=1; p.c=0; p.uv=0; return p; }
static void open_(u32 c) { if (glassy) kind(glasskind(c>>24)); GFX_BEGIN=2; isopen=1; }
static void give(const RP* p,int end) { if (!isopen) { if (way!=OBJECT) ready(NEAR_); open_(p->c); } int s=4+vs; GFX_COLOR=c15(p->c); uv_(p->uv); V16(p->x.v>>s,p->y.v>>s,p->z.v>>s); if (end) isopen=0; }
static void solid(u32 tcw,int,int,int) { glassy=0; tex(tcw); fogbit=fogged?0:FOG; kind(POLY(31,4,BOTH|fogbit)); isopen=0; }
static void band(const RP* a,const RP* b,int n,int step) { for (int i=0;i<n;i+=step) { give(b+i,0); give(a+i,i+step>=n); } }
enum { OPAQUE=0, SEETHROUGH=2, CUTOUT=4 };
static void hdr(int list,int src,int dst,int depth,int write,u32 tcw,int us,int vs_,int cull) { (void)src; (void)depth; (void)write; (void)us; (void)vs_; (void)cull; glassy=list!=OPAQUE; added=dst==1; tex(tcw); isopen=0; if (!glassy) kind(POLY(31,3,BOTH)); }
static void eol(void) {}
/* haze from near to far in one color */
static void haze(Fx from,Fx to,u32 color) { GFX_FOG_COLOR=c15(color)|31u<<16; int f=(int)from,n=(int)to-f; GFX_FOG_OFFSET=(u16)(f*128); static int was; if (was!=f*1000+n) { was=f*1000+n; for (int i=0;i<32;i++) { int v=(i+1)*8*127/n; GFX_FOG_TABLE[i]=(u8)(v>127?127:v); } } fogged=0; }
/* the flat screen, 640 by 480 as on the Dreamcast. near_: before everything, or behind it */
static s32 flatw; static void flat(s32 w) { if (way==FLAT&&w==flatw) return; way=FLAT; isflat=1; flatw=w; MATRIX_CONTROL=0; s32 m[16]={0}; m[0]=(s32)(((s64)w*4096)/2560); m[5]=-(s32)(((s64)w*4096)/1920); m[12]=-w; m[13]=w; m[15]=w; for (int i=0;i<16;i++) MATRIX_LOAD4x4=m[i]; MATRIX_CONTROL=1; MATRIX_IDENTITY=0; }
static s32 front;
static void quad(Fx x,Fx y,Fx w,Fx h,Fx z,Fx u0,Fx v0,Fx u1,Fx v1,u32 a,u32 b) { if (z>1) { front-=8; flat(front); } else flat(225*65536); if (glassy) kind(a>>24==255?POLY(31,2,BOTH):glasskind(a>>24)); else kind(POLY(31,2,BOTH)); GFX_BEGIN=1; isopen=0; s32 X=x.v>>13,Y=y.v>>13,X1=(x+w).v>>13,Y1=(y+h).v>>13; u32 p=c15(a),q=c15(b); GFX_COLOR=p; uv_(shorts(u0,v0)); V16(X,Y,0); GFX_COLOR=q; uv_(shorts(u0,v1)); V16(X,Y1,0); uv_(shorts(u1,v1)); V16(X1,Y1,0); GFX_COLOR=p; uv_(shorts(u1,v0)); V16(X1,Y,0); }
static void flatend(void) { if (isflat) { lens(); way=NOWHERE; } }
/* ---- clay: bent tubes and balls ---- */
enum { EYE,PINK,TOOTH,DARK,MOUTH,LIP,TONGUE,GOLD,STRING,FLESH,WINE,NECK,METAL,BLACK,GUM,BONE,WOOD,VELVET,NIGHT,BILE,BRUISE,WHITE,RED,SKIN,WOUND,WOUNDG,COLORS,FUR=64 };
static u32 skin;
static INL u32 cell(int c,Fx u,Fx v) { if (c==FUR) return shorts(0.008_x+0.484_x*u,0.008_x+0.484_x*v); return shorts((Fx(c&7)+0.06_x+0.88_x*u)*0.125_x,0.5_x+(Fx(c>>3)+0.06_x+0.88_x*v)*0.125_x); }
#define RING 9
static s32 ring_c[8][RING],ring_s[8][RING];
static void clay_start(void) { for (int k=0;k<8;k++) for (int i=0;i<RING;i++) { Fx r=1+(hash(i&7,k+40)-0.5_x)*0.13_x; ring_c[k][i]=(fcos(Fx(i)/8)*r).v>>2; ring_s[k][i]=(fsin(Fx(i)/8)*r).v>>2; } }
static int fine=1; enum { PLAIN,BALL }; enum { SIDE_X,SIDE_Z,SIDE_Y };
static void unit3(s32* o,s32 x,s32 y,s32 z) { u32 l=root64((u64)((s64)x*x+(s64)y*y+(s64)z*z)); if (l<1024) l=1024; R16(0x4000280)=1; R32(0x4000290)=0; R32(0x4000294)=1<<8; R32(0x4000298)=l; R32(0x400029C)=0; while (R16(0x4000280)&0x8000); s32 k=(s32)R32(0x40002A0); o[0]=(s32)((s64)x*k>>24); o[1]=(s32)((s64)y*k>>24); o[2]=(s32)((s64)z*k>>24); }
static INL s32 fm(s32 a,s32 b) { return (s32)((s64)a*b>>16); }
/* a tube from a over b to c. The color changes at ring "change". Thin and far ones get fewer sides */
/* where a color lies in the picture of the skins, for every corner of a ring */
static const u32 (*places(int c))[RING] { static u32 t[COLORS+1][2][RING]; static u8 have[COLORS+1]; int k=c==FUR?COLORS:c; if (!have[k]) { have[k]=1; for (int i=0;i<=4;i++) for (int v=0;v<2;v++) t[k][v][i]=t[k][v][8-i]=uvreg(cell(c,Fx::raw((4-i)*16384),v?0.9_x:0.1_x)); } return t[k]; }
HOT static void tube(P3 a,P3 b,P3 c,Fx ra,Fx rb,Fx rc,Fx flat_,int kind_,int rings,int c0,int change,int c1,int side) {
	Fx d=LP[8]*b.x+LP[9]*b.y+LP[10]*b.z+LP[11],big=(rb>ra?rb:ra)*fsqrt_(LP[0]*LP[0]+LP[4]*LP[4]+LP[8]*LP[8])*zoom; if (d<-Fx(60)) return; if (d<1) d=1; big=big/d; /* half its width on the screen of 640 */
	int step=big>TUBE_ROUND?1:big>TUBE_THIN?2:4; if (big<TUBE_ROUND*2&&rings>4&&rings<99) { rings=(rings+1)/2; change=(change+1)/2; } if (big<TUBE_ROUND&&rings<=9&&rings>3) { rings=3; change=change>4?change:1; } int inv=65536/(rings-1);
	Fx far_=fabsf_(a.x)>fabsf_(c.x)?fabsf_(a.x):fabsf_(c.x); if (a.z>far_) far_=a.z; if (c.y>far_) far_=c.y; int s=far_>60?WIDE_:NEAR_; ready(s); s+=4; kind(POLY(31,4,(step==4?BOTH:FRONT)|fogbit)); static FASTDATA s16 pt[2][RING][3]; static FASTDATA u16 pc[2][RING]; const u32 (*uv2[2])[RING]={places(c0),places(c1)}; int now=0,good=0;
	s32 e[3],E[3],w0[3],u0_[3],l1_=0,l2_=0; for (int k=0;k<rings;k++,now^=1) { s32 w[3],u[3]; s32 t=k*inv,o=65536-t,A=fm(o,o),B=2*fm(o,t),C=fm(t,t); if (rings>3||!k) { /* a short one has the same direction at all of its rings */ if (rings>3) { e[0]=fm(o,b.x.v-a.x.v)+fm(t,c.x.v-b.x.v); e[1]=fm(o,b.y.v-a.y.v)+fm(t,c.y.v-b.y.v); e[2]=fm(o,b.z.v-a.z.v)+fm(t,c.z.v-b.z.v); } else { e[0]=c.x.v-a.x.v; e[1]=c.y.v-a.y.v; e[2]=c.z.v-a.z.v; } unit3(E,e[0],e[1],e[2]);
		s32 dd=E[side==SIDE_X?0:side==SIDE_Z?2:1]; for (int i=0;i<3;i++) w[i]=(i==(side==SIDE_X?0:side==SIDE_Z?2:1)?65536:0)-fm(E[i],dd); unit3(w,w[0],w[1],w[2]); u[0]=fm(E[1],w[2])-fm(E[2],w[1]); u[1]=fm(E[2],w[0])-fm(E[0],w[2]); u[2]=fm(E[0],w[1])-fm(E[1],w[0]);
		l1_=fm(w[0],LL[0].v)+fm(w[1],LL[1].v)+fm(w[2],LL[2].v); l2_=fm(u[0],LL[0].v)+fm(u[1],LL[1].v)+fm(u[2],LL[2].v); for (int i=0;i<3;i++) { w0[i]=w[i]; u0_[i]=u[i]; } } else for (int i=0;i<3;i++) { w[i]=w0[i]; u[i]=u0_[i]; }
		s32 r=kind_==BALL?fm(rb.v,fxroot(65667-fm(2*t-65536,2*t-65536))):t<32768?ra.v+fm(rb.v-ra.v,t*2):rb.v+fm(rc.v-rb.v,t*2-65536),r2=fm(r,flat_.v); s32 p[3]={fm(a.x.v,A)+fm(b.x.v,B)+fm(c.x.v,C),fm(a.y.v,A)+fm(b.y.v,B)+fm(c.y.v,C),fm(a.z.v,A)+fm(b.z.v,B)+fm(c.z.v,C)};
		s32 l1=l1_,l2=l2_; for (int i=0;i<3;i++) { w[i]=fm(w[i],r)>>s; u[i]=fm(u[i],r2)>>s; p[i]>>=s; } l1>>=2; l2>>=2; int f=(k*3+rings+c0)&7; const s32* cc=ring_c[f],*ss=ring_s[f]; s16 (*q)[3]=pt[now];
		for (int i=0;i<RING;i+=step) { s32 x=cc[i],y=ss[i]; for (int m=0;m<3;m++) q[i][m]=(s16)(p[m]+(w[m]*x+u[m]*y>>14)); int l=(ambient.v+(l1>>8)*(x>>2)+(l2>>8)*(y>>2))>>16; pc[now][i]=lit5[l<0?0:l>63?63:l]; }
		if (good) { int col=k>change&&c0!=c1; const u32* u1=uv2[col][k&1],*u0=uv2[col][~k&1]; GFX_BEGIN=3; for (int i=0;i<RING;i+=step) { GFX_COLOR=pc[now][i]; GFX_TEX_COORD=u1[i]; V16(q[i][0],q[i][1],q[i][2]); s16* g=pt[now^1][i]; GFX_COLOR=pc[now^1][i]; GFX_TEX_COORD=u0[i]; V16(g[0],g[1],g[2]); } } good=1; } }
static int boxsides=31; HOT static void box(Fx,Fx,Fx,Fx,Fx,Fx,int);
static void ball(Fx x,Fx y,Fx z,Fx rx,Fx ry,int rings,int c) { Fx d=LP[8]*x+LP[9]*y+LP[10]*z+LP[11]; if (rings<6&&rx*zoom<d*6) { boxsides=1; box(x-rx*0.8_x,y-ry*0.8_x,z-rx,x+rx*0.8_x,y+ry*0.8_x,z+rx,c); boxsides=31; return; } tube(v3(x,y-ry,z),v3(x,y,z),v3(x,y+ry,z),0,rx,0,1,BALL,rings,c,99,c,SIDE_X); }
static void clayhead(void) { solid(skin,5,5,0); }
static void bothsides(void) { kind(POLY(31,4,BOTH|fogbit)); isopen=0; }
/* a box with flat sides in one color */
HOT static void box(Fx x0,Fx y0,Fx z0,Fx x1,Fx y1,Fx z1,int col) { static const u8 s[5][4]={{0,2,3,1},{5,7,6,4},{4,6,2,0},{1,3,7,5},{2,6,7,3}}; ready(NEAR_); kind(POLY(31,4,FRONT|fogbit)); s32 X[2]={x0.v>>7,x1.v>>7},Y[2]={y0.v>>7,y1.v>>7},Z[2]={z0.v>>7,z1.v>>7}; uv_(cell(col,0.5_x,0.5_x)); GFX_BEGIN=1; for (int k=0;k<5;k++) if (boxsides>>k&1) { Fx n=ambient+(k==0?-LL[2]:k==1?LL[2]:k==2?-LL[0]:k==3?LL[0]:LL[1]); int l=(int)n; GFX_COLOR=lit5[l<0?0:l>63?63:l]; for (int i=0;i<4;i++) { int q=s[k][i]; V16(X[q&1],Y[q>>1&1],Z[q>>2]); } } }
/* ---- shadows: a dark stain on the ground below the limb, along the light ---- */
typedef struct { P3 a,b; Fx r,ground; } Shadow; static Shadow shadows_[160]; static int nshadow; static Fx ground;
static void cast(P3 a,P3 b,Fx r) { if (nshadow<160) { Shadow* s=&shadows_[nshadow++]; s->a=world(a); s->b=world(b); s->r=r; s->ground=ground; } }
static APART void shadows(void) { Pose w=placed(0,0,0,0,1); at(&w); ready(NEAR_); tex(TX_NONE); kind(POLY(13,1,BOTH)); GFX_COLOR=0; GFX_BEGIN=1; Fx kx=LX/LY,kz=LZ/LY; for (int n=0;n<nshadow;n++) { const Shadow* s=shadows_+n; Fx h0=s->a.y-s->ground,h1=s->b.y-s->ground,x0=s->a.x-h0*kx,z0=s->a.z-h0*kz,x1=s->b.x-h1*kx,z1=s->b.z-h1*kz,dx=x1-x0,dz=z1-z0,l=fsqrt_(dx*dx+dz*dz)+0.01_x,q=s->r/l,wx=-dz*q,wz=dx*q,gx=dx*q,gz=dz*q,y=s->ground+0.06_x; 
	V16((x0-gx+wx).v>>7,y.v>>7,(z0-gz+wz).v>>7); V16((x0-gx-wx).v>>7,y.v>>7,(z0-gz-wz).v>>7); V16((x1+gx-wx).v>>7,y.v>>7,(z1+gz-wz).v>>7); V16((x1+gx+wx).v>>7,y.v>>7,(z1+gz+wz).v>>7); } }
/* ---- models: lists in the unit's own language, made by lod.py ---- */
typedef struct { int first,words,shift; Fx at[3]; } Part;
#include "models_ds.h"
HOT static void model(const Part* p,const Pose* o,u32 tcw,int,int) { at(o); if (LP[11]<-3) return; isopen=0; glassy=0; ready(p->shift); tex(tcw); GFX_LIGHT_VECTOR=((u32)(LL[0].v*-14>>16)&1023)|((u32)(LL[1].v*-14>>16)&1023)<<10|((u32)(LL[2].v*-14>>16)&1023)<<20; while (DMA_CR(0)&DMA_BUSY); DMA_SRC(0)=(u32)&lists[p->first]; DMA_DEST(0)=0x04000400; DMA_CR(0)=DMA_FIFO|(u32)p->words; while (DMA_CR(0)&DMA_BUSY); lastpoly=~0u; }
/* ---- pictures that always look at the camera ---- */
HOT static void card3(Fx x,Fx y,Fx z,Fx w,Fx h,Fx u0,Fx v0,Fx u1,Fx v1,u32 a,u32 b) { Fx d=M[8]*x+M[9]*y+M[10]*z+M[11]; if (d<0.4_x) return; Fx X=M[0]*x+M[1]*y+M[2]*z+M[3]; if (fabsf_(X)-w>d*320/zoom) return; Fx Y=M[4]*x+M[5]*y+M[6]*z+M[7]; int s=d<60?NEAR_:WIDE_; readyeye(s); s+=4; kind(a>>24==255&&!added?POLY(31,2,BOTH):glasskind((a>>25)+(b>>25))); s32 x0=(X-w).v>>s,x1=(X+w).v>>s,y0=(Y+h).v>>s,y1=(Y-h).v>>s,D=d.v>>s; GFX_BEGIN=1; GFX_COLOR=c15(a); uv_(shorts(u0,v0)); V16(x0,y0,D); uv_(shorts(u1,v0)); V16(x1,y0,D); GFX_COLOR=c15(b); uv_(shorts(u1,v1)); V16(x1,y1,D); uv_(shorts(u0,v1)); V16(x0,y1,D); }
/* a ray of light from one place to another */
static void ray(P3 a,P3 b,Fx ra,Fx rb,u32 c0,u32 c1) { P3 p[2]={a,b}; Fx X[2],Y[2],Z[2]; for (int i=0;i<2;i++) { P3 q=p[i]; X[i]=M[0]*q.x+M[1]*q.y+M[2]*q.z+M[3]; Y[i]=M[4]*q.x+M[5]*q.y+M[6]*q.z+M[7]; Z[i]=M[8]*q.x+M[9]*q.y+M[10]*q.z+M[11]; if (Z[i]<0.4_x) return; } Fx dx=X[1]/Z[1]-X[0]/Z[0],dy=Y[1]/Z[1]-Y[0]/Z[0],l=fsqrt_(dx*dx+dy*dy)+0.002_x; dx/=l; dy/=l; readyeye(NEAR_); kind(glasskind((c0>>25)+(c1>>25))); Fx r[2]={ra,rb}; u32 c[2]={c0,c1}; GFX_BEGIN=2; for (int i=0;i<2;i++) for (int e=0;e<2;e++) { Fx s=e?r[i]:-r[i]; GFX_COLOR=c15(c[i]); uv_(shorts(e,0.5_x)); V16((X[i]-dy*s).v>>7,(Y[i]+dx*s).v>>7,Z[i].v>>7); } }
