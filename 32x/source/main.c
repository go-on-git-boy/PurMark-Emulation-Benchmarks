/* main.c : 32X Benchmark. A game that plays itself the same way every time and counts its pictures.
   Both SH2 processors work on every picture: the first moves everything and says what is to be seen, then both turn corners, sort and draw, each its own half of the things and every second line.
   PART=0..3 repeats one scene */
typedef unsigned char u8; typedef signed char s8; typedef unsigned short u16; typedef short s16; typedef unsigned int u32; typedef int s32;
#define DATA 0x02080000
#include "gen.h"
#ifndef PART
#define PART -1
#endif
#define VERSION "1"
#define RIGHT 0x5881B724u
#define PACE 4   /* 60ths of a second for a picture: 15 a second */
#define STEPS 150
#define SLOT 630
#define R16(a) (*(volatile u16*)(a))
#define R32(a) (*(volatile u32*)(a))
#define SYS 0x20004000
#define VID 0x20004100
#define FB ((volatile u16*)0x24000000)
#define D16(n) ((const s16*)(n))
#define D8(n) ((const u8*)(n))
#define LOOKAGAIN(v) (*(volatile __typeof__(v)*)((u32)&(v)|0x20000000)) /* past the processor's own memory */
static inline void forget(void) { *(volatile u8*)0xFFFFFE92|=0x10; } /* empty the processor's own memory: the other one has written */
static inline s32 sn(int a) { return D16(SINE)[a&255]; } static inline s32 cs(int a) { return D16(SINE)[(a&255)+64]; }
#define rec ((const s32*)REC)
#define MH(a,b) ((s32)((long long)(a)*(b)>>32)<<1) /* times one of the REC numbers: divided by w */
static inline s32 m14(s32 a,s32 b) { return (s32)(s16)a*(s16)b>>14; }
static volatile u32 ticks; extern u8 bss_[],bss_end[];

/* ---- what is to be seen */
typedef struct { u8 v[4]; u16 tex; s8 n[3],pad; } Face; typedef struct { s16 nv,nf,rad,pad; s16 v[][3]; } Model;
typedef struct { const Model* m; s16 x,y,z; s16 tint; s16 size; s16 roll; s16 r[9]; } Obj; /* without a model: a picture that always looks at you, tint says which */
#define NOBJ 260
static Obj objs[NOBJ]; static s16 nobj; static s16 view[9],eye[3];
typedef struct { const s16* h; const u8* t; s16 far,on; s16 lift; } Land; static Land land;
typedef struct { s16 on; s16 at; s16 many; } Track; static Track track;
#define NEAR 90
#define FOG 6500
static s16 fogfrom; static u8 fogsh; static s16 lightdir[3];
/* ---- lists of what to draw: one for each processor */
typedef struct { u16 next,tex; s16 xy[8]; u16 part,pad; } Poly; /* part: which piece of the picture, in quarters: left, top, width-1, height-1, 2 bits each */
#define ALL 0xF0
#define NPOLY 900
#define NDEEP 512
static Poly poly[2][NPOLY]; static u16 deep[2][NDEEP]; static s16 npoly[2];
typedef struct { s16 x,y,z,ok; } Pt;

static inline u32 inverse(s32 z) { R32(0xFFFFFF00)=z; R32(0xFFFFFF04)=256<<15; return 0; }
static inline s32 inverted(void) { return R32(0xFFFFFF14); }
static inline void corner(Pt* p,s32 x,s32 y,s32 z) { p->z=z; if (z<NEAR) { p->ok=0; return; } inverse(z); p->ok=1; s32 q=inverted(); x=x*q>>15; y=y*q>>15; if (x>6000) x=6000; if (x<-6000) x=-6000; if (y>6000) y=6000; if (y<-6000) y=-6000; p->x=160+x; p->y=112+y; }
static inline int farther(s32 z,int l) { s32 f=(z-fogfrom)>>fogsh; if (f<=0) return l; f+=5; return f>11?11:f<6?6:f; }
static void face(int me,const Pt* a,const Pt* b,const Pt* c,const Pt* d,int tex,int light,s32 behind,int part) {
	if (!(a->ok&b->ok&c->ok&d->ok)) return; s32 k=(s32)(s16)(c->x-a->x)*(s16)(d->y-b->y)-(s32)(s16)(c->y-a->y)*(s16)(d->x-b->x); if (k<=0) return;
	if (a->x<0&&b->x<0&&c->x<0&&d->x<0) return; if (a->x>=320&&b->x>=320&&c->x>=320&&d->x>=320) return; if (a->y<0&&b->y<0&&c->y<0&&d->y<0) return; if (a->y>=224&&b->y>=224&&c->y>=224&&d->y>=224) return;
	if (npoly[me]>=NPOLY) return; s32 z=(a->z+b->z+c->z+d->z)>>2; u32 n=npoly[me]++; Poly* p=&poly[me][n]; p->tex=tex*12+farther(z,light); p->part=part; z=(z+behind)>>5; if (z>=NDEEP) z=NDEEP-1; if (z<0) z=0; p->next=deep[me][z]; deep[me][z]=n;
	p->xy[0]=a->x; p->xy[1]=a->y; p->xy[2]=b->x; p->xy[3]=b->y; p->xy[4]=c->x; p->xy[5]=c->y; p->xy[6]=d->x; p->xy[7]=d->y; }
static inline void place(s32 x,s32 y,s32 z,s32* o) { x=(s16)(x-eye[0]); y=(s16)(y-eye[1]); z=(s16)(z-eye[2]); o[0]=(x*view[0]+y*view[1]+z*view[2])>>14; o[1]=(x*view[3]+y*view[4]+z*view[5])>>14; o[2]=(x*view[6]+y*view[7]+z*view[8])>>14; }
static Pt pts[2][100];
static void thing(int me,const Obj* o) {
	s32 t[3]; place(o->x,o->y,o->z,t); const Model* m=o->m; s32 rad=m?m->rad:o->size; if (t[2]<-rad||t[2]>fogfrom+(7<<fogsh)) return; s32 lim=(t[2]*5>>3)+rad+(rad>>1); if (t[0]>lim||t[0]<-lim) return; lim=(t[2]>>1)+rad+(rad>>1); if (t[1]>lim||t[1]<-lim) return;
	if (!m) { if (t[2]<NEAR) return; if (npoly[me]>=NPOLY) return; inverse(t[2]); s32 q=inverted(); s32 x=160+(t[0]*q>>15),y=112+(t[1]*q>>15),s=o->size*q>>15; if (s<1||s>400) return; if (x+s*2<0||x-s*2>320||y+s*2<0||y-s*2>224) return; u32 n=npoly[me]++; Poly* p=&poly[me][n]; int see=o->tint>=NCUT; p->tex=o->tint*12+(see?0:farther(t[2],4)); p->part=ALL; s32 z=(t[2]-(see?40:0))>>5; if (z<0) z=0; if (z>=NDEEP) z=NDEEP-1; p->next=deep[me][z]; deep[me][z]=n;
		if (!o->roll) { p->xy[0]=p->xy[6]=x-s; p->xy[2]=p->xy[4]=x+s; p->xy[1]=p->xy[3]=y-s; p->xy[5]=p->xy[7]=y+s; } else { s32 c=s*cs(o->roll)>>14,e=s*sn(o->roll)>>14; p->xy[0]=x-c+e; p->xy[1]=y-e-c; p->xy[2]=x+c+e; p->xy[3]=y+e-c; p->xy[4]=x+c-e; p->xy[5]=y+e+c; p->xy[6]=x-c-e; p->xy[7]=y-e+c; } return; }
	s32 r[9]; for (int i=0;i<9;i+=3) for (int k=0;k<3;k++) r[i+k]=((s32)view[i]*o->r[k]+(s32)view[i+1]*o->r[k+3]+(s32)view[i+2]*o->r[k+6])>>14;
	Pt* P=pts[me]; const s16* v=m->v[0]; for (int i=m->nv;i--;v+=3,P++) { s32 x=v[0],y=v[1],z=v[2]; corner(P,t[0]+((x*(s16)r[0]+y*(s16)r[1]+z*(s16)r[2])>>14),t[1]+((x*(s16)r[3]+y*(s16)r[4]+z*(s16)r[5])>>14),t[2]+((x*(s16)r[6]+y*(s16)r[7]+z*(s16)r[8])>>14)); }
	P=pts[me]; s16 l[3]; for (int k=0;k<3;k++) l[k]=((s32)lightdir[0]*o->r[k]+(s32)lightdir[1]*o->r[k+3]+(s32)lightdir[2]*o->r[k+6])>>14;
	const Face* f=(const Face*)v; for (int i=m->nf;i--;f++) { int b=(l[0]*f->n[0]+l[1]*f->n[1]+l[2]*f->n[2])>>18; b+=3; if (b<1) b=1; if (b>5) b=5; int x=f->tex; if (x&0x8000) x=(x&0x7FFF)+o->tint; face(me,P+f->v[0],P+f->v[1],P+f->v[2],P+f->v[3],x,b,0,ALL); } }
/* the land: cells of 1024 around a place before the eye; each processor does every second pair of rows */
#define CELLS 18
static Pt rows[2][3][CELLS+1];
/* a cell so close that part of it is behind the eye: in 16 pieces */
static void near4(int me,int ci,int cj,int tex,int light) { Pt q[25],*p=q; const s16* H=land.h; s32 a=H[(cj&63)*64+(ci&63)],b=H[(cj&63)*64+((ci+1)&63)],c=H[((cj+1)&63)*64+(ci&63)],d=H[((cj+1)&63)*64+((ci+1)&63)]; for (int j=0;j<5;j++) for (int i=0;i<5;i++,p++) { s32 u=a*(4-i)+b*i,v=c*(4-i)+d*i,o[3]; place((ci<<10)+i*256+(i==4?14:i?0:-14),land.lift-((u*(4-j)+v*j)>>4),(cj<<10)+j*256+(j==4?14:j?0:-14),o); /* a little over the edge, so that no gap shows */ corner(p,o[0],o[1],o[2]); }
	for (int j=0;j<4;j++) for (int i=0;i<4;i++) { p=q+j*5+i; face(me,p+5,p+6,p+1,p,tex,light,420,i|(3-j)<<2); } }
static void lands(int me) { const Land* L=&land; s32 r=L->far; s32 cx=eye[0]+(view[6]*(s32)r*720>>14),cz=eye[2]+(view[8]*(s32)r*720>>14); /* far: half the cells in a row */
	int i0=(cx>>10)-r,j0=(cz>>10)-r,n=r*2; s32 dx0=view[0]>>4,dx1=view[3]>>4,dx2=view[6]>>4; /* one cell across: view*1024>>14 */
	for (int j=me*2;j<n;j+=4) for (int k=0;k<3;k++) { if (j+k>n) break; Pt* P=rows[me][k]; s32 z=(s16)(((j0+j+k)<<10)-eye[2]),x=(s16)((i0<<10)-eye[0]); const s16* h=L->h+(((j0+j+k)&63)<<6); s32 a=(x*view[0]+z*view[2])>>14,b=(x*view[3]+z*view[5])>>14,c=(x*view[6]+z*view[8])>>14;
		for (int i=0;i<=n;i++,P++) { s32 y=-h[(i0+i)&63]-eye[1]+L->lift; corner(P,a+(y*view[1]>>14),b+(y*view[4]>>14),c+(y*view[7]>>14)); a+=dx0; b+=dx1; c+=dx2; }
		if (k) { const u8* t=L->t+(((j0+j+k-1)&63)<<6); const s16* h0=L->h+(((j0+j+k-1)&63)<<6); Pt *A=rows[me][k],*B=rows[me][k-1]; for (int i=0;i<n;i++) if (A[i].ok|A[i+1].ok) { int c0=(i0+i)&63; int l=3+((h0[c0]-h0[(c0+1)&63]+h[c0]-h0[c0])>>8); if (l<1) l=1; if (l>5) l=5; Pt *a0=A+i,*b0=B+i; if (a0->ok&a0[1].ok&b0->ok&b0[1].ok) face(me,a0,a0+1,b0+1,b0,t[c0],l,420,ALL); else if (a0->z>-1400) near4(me,i0+i,j0+j+k-1,t[c0],l); } } } }
/* the road: 8 stripes across, one piece for each place of the course */
static const s16 ACROSS[9]={-3600,-1900,-800,-640,0,640,800,1900,3600}; static Pt edge_[2][2][9];
static void roads(int me) { static const u8 T_[8]={T_GRASS,T_GRASS2,T_KERB,T_ROADL,T_ROADR,T_KERB,T_GRASS2,T_GRASS}; for (int j=me;j<track.many;j+=2) { s16 way[2][9][3]; for (int k=0;k<2;k++) { const s16* c=D16(TRACK)+((track.at+j+k)&127)*6; s32 o[3]; place(c[0],c[1],c[2],o); s32 nx=-c[4],nz=c[3]; s32 a=(nx*view[0]>>14)+(nz*view[2]>>14),b=(nx*view[3]>>14)+(nz*view[5]>>14),d=(nx*view[6]>>14)+(nz*view[8]>>14); /* to the left of the way */
			for (int i=0;i<9;i++) { s32 w=-ACROSS[i]; s16* q=way[k][i]; q[0]=o[0]+(a*w>>14); q[1]=o[1]+(b*w>>14)+(i==0||i==8?(view[4]*500>>14):0); q[2]=o[2]+(d*w>>14); corner(&edge_[me][k][i],q[0],q[1],q[2]); } }
		Pt *A=edge_[me][1],*B=edge_[me][0]; int al=(track.at+j)&1; for (int i=0;i<8;i++) { if (A[i].ok&A[i+1].ok&B[i].ok&B[i+1].ok) face(me,A+i,A+i+1,B+i+1,B+i,T_[i],3+(al&(i!=3&&i!=4)),500,ALL); else if (A[i].z>NEAR||A[i+1].z>NEAR) { Pt e[2][2]; for (int k=0;k<=4;k++) { Pt* w=e[k&1]; for (int m=0;m<2;m++) { const s16 *a=way[0][i+m],*b=way[1][i+m]; corner(w+m,(a[0]*(4-k)+b[0]*k)>>2,(a[1]*(4-k)+b[1]*k)>>2,(a[2]*(4-k)+b[2]*k)>>2); } if (k) face(me,w,w+1,e[~k&1]+1,e[~k&1],T_[i],3+(al&(i!=3&&i!=4)),500,(4-k)<<2|3<<4); } } } } }
static void geometry(int me) { npoly[me]=0; for (int i=0;i<NDEEP;i++) deep[me][i]=0xFFFF; if (land.on) lands(me); if (track.on) roads(me); for (int i=me;i<nobj;i+=2) thing(me,&objs[i]); }

/* ---- drawing: four-cornered pieces of 64 x 64 pictures, line by line, each processor every second line */
typedef struct { s32 x,u,v,dx,du,dv; s16 end; } Side; /* v is 64 times larger: rows of the picture are 64 long */
#define LINE(y) ((u8*)0x24000200+(y)*320)
void span_whole(u8* to,s32 n,const u8* tex,u32 u,u32 v,s32 du,s32 dv); void span_holes(u8* to,s32 n,const u8* tex,u32 u,u32 v,s32 du,s32 dv);
static void span_through(u8* to,s32 n,const u8* tex,s32 u,s32 v,s32 du,s32 dv) { const u8* B=D8(BLEND); do { u32 c=tex[((u32)v>>16&0xFC0)|((u32)u>>16)]; if (c) *to=B[c<<8|*to]; to++; u+=du; v+=dv; } while (--n); }
static void span_dark(u8* to,s32 n,const u8* tex,s32 u,s32 v,s32 du,s32 dv) { const u8* B=D8(BLEND); do { if (tex[((u32)v>>16&0xFC0)|((u32)u>>16)]) { u32 b=*to; if (b) *to=B[b]; } to++; u+=du; v+=dv; } while (--n); }
static inline int side(Side* s,const s16* xy,const s32* CU,const s32* CV,int from,int to,int y,int twice) { s32 y0=xy[from*2+1],h=xy[to*2+1]-y0; if (h<=0) return 0; s32 r=rec[h<1024?h:1023]; s32 dx=MH((xy[to*2]-xy[from*2])<<16,r),du=MH(CU[to]-CU[from],r),dv=MH(CV[to]-CV[from],r); s32 k=y-y0; s->x=(xy[from*2]<<16)+dx*k+0x8000; s->u=CU[from]+du*k; s->v=CV[from]+dv*k; s->dx=dx*twice; s->du=du*twice; s->dv=dv*twice; s->end=xy[to*2+1]; return 1; }
static void piece(const Poly* p,int me) { const s16* q=p->xy; int t=0,y0=q[1],y1=q[1]; for (int i=1;i<4;i++) { int y=q[i*2+1]; if (y<y0) { y0=y; t=i; } if (y>y1) y1=y; } if (y0<0) y0=0; if (y1>224) y1=224; int y=y0+((y0^me)&1); if (y>=y1) return;
	const u8* tex=D8(TEX)+((u32)p->tex<<12); void (*draw)(u8*,s32,const u8*,u32,u32,s32,s32)=span_whole; if (p->tex>=NWHOLE*12) draw=p->tex<NCUT*12?span_holes:p->tex>=T_SHADE*12?(void*)span_dark:(void*)span_through;
	s32 cu[4],cv[4]; { int w=p->part; s32 a=((w&3)<<20)+0x4000,b=a+(((w>>4&3)+1)<<20)-0x8000; cu[0]=cu[3]=a; cu[1]=cu[2]=b; a=((w>>2&3)<<20)+0x4000; b=a+(((w>>6&3)+1)<<20)-0x8000; cv[0]=cv[1]=a<<6; cv[2]=cv[3]=b<<6; }
	Side L,R; int l=t,r=t; L.end=R.end=-9999; u8* line=LINE(y);
	for (;y<y1;y+=2,line+=640) { while (y>=L.end) { int k=(l+3)&3; if (k==t&&l!=t) return; if (!side(&L,q,cu,cv,l,k,y,2)) L.end=q[k*2+1]; l=k; if (l==t) break; } while (y>=R.end) { int k=(r+1)&3; if (k==t&&r!=t) return; if (!side(&R,q,cu,cv,r,k,y,2)) R.end=q[k*2+1]; r=k; if (r==t) break; }
		s32 a=L.x>>16,b=R.x>>16,w=b-a; if (w>0&&a<320&&b>0) { s32 k=rec[w<1024?w:1023]; s32 du=MH(R.u-L.u,k),dv=MH(R.v-L.v,k),u=L.u,v=L.v; if (a<0) { u-=du*a; v-=dv*a; a=0; } if (b>320) b=320; draw(line+a,b-a,tex,u,v,du,dv); }
		L.x+=L.dx; L.u+=L.du; L.v+=L.dv; R.x+=R.dx; R.u+=R.du; R.v+=R.dv; } }
static void raster(int me) { for (int z=NDEEP;z--;) { for (u32 n=deep[0][z];n!=0xFFFF;) { const Poly* p=&poly[0][n]; piece(p,me); n=p->next; } for (u32 n=deep[1][z];n!=0xFFFF;) { const Poly* p=&poly[1][n]; piece(p,me); n=p->next; } } }

/* ---- the two processors take turns */
static u32 job,done; /* only looked at with LOOKAGAIN */
static u32 shownfb;
static void clear(void) { while ((R16(VID+0xA)&1)!=LOOKAGAIN(shownfb)); R16(VID+4)=255; for (int y=0;y<140;y++) { while (R16(VID+0xA)&2); R16(VID+6)=0x100+y*256; R16(VID+8)=0; } while (R16(VID+0xA)&2); }
void slave(void) { *(volatile u8*)0xFFFFFE92=0x11; u32 is=0; for (;;) { u32 j; while ((j=LOOKAGAIN(job))==is); is=j; forget(); switch (j&3) { case 1: clear(); break; case 2: geometry(1); break; case 3: raster(1); break; } LOOKAGAIN(done)=is; } }
static u32 jobs; static void tell(int k) { jobs=((jobs>>2)+1)<<2|k; LOOKAGAIN(job)=jobs; } static void together(void) { while (LOOKAGAIN(done)!=jobs); }
void __attribute__((interrupt_handler)) picture(void) { R16(SYS+0x16)=0; ticks++; if (!(R32(0xFFFFFF9C)&2)) return; (void)R32(0xFFFFFF9C); R32(0xFFFFFF9C)=0; R32(0xFFFFFF90)=PWMLOOP; R32(0xFFFFFF98)=PWMLOOP_n; R32(0xFFFFFF9C)=0x18E1; }
#define now() (*(volatile u32*)&ticks)

/* ---- writing */
static void put(int x,int y,const char* t,int c,int big) { for (;*t;t++,x+=big?14:7) { if (*t==' ') continue; const u8* f=D8(FONT)+((*t-32)&63)*12; for (int r=0;r<12;r++) for (int b=f[r],i=0;b;b>>=1,i++) if (b&1) { if (big) for (int k=0;k<4;k++) LINE(y+r*2+(k>>1))[x+i*2+(k&1)]=c; else LINE(y+r)[x+i]=c; } } }
static void bar(int x,int y,int w,int h,int c) { for (int j=0;j<h;j++) { volatile u16* p=(volatile u16*)(LINE(y+j)+x); for (int i=w>>1;i--;) *p++=c<<8|c; } }
static char* num(char* e,s32 v) { *e=0; do { *--e='0'+v%10; v/=10; } while (v); return e; }
static char* tenth(char* e,s32 v) { *e=0; *--e='0'+v%10; *--e='.'; v/=10; do { *--e='0'+v%10; v/=10; } while (v); return e; }

#include "scenes.h"

/* ---- the run */
static const char* const NAME[4]={"FLIGHT","RACE","CROWD","BATTLE"}; static u16 fps[4],low[4],spare[4],least[4];
static u32 idle,last;
#ifdef TIME /* how long the parts of a step take, in thousands of clocks */
static u32 lap_[4][5]; static u8 lapt; static u8 frt(void) { return *(volatile u8*)0xFFFFFE81; }
#define LAP(k) { u8 t=frt(); lap_[part][k]+=(u8)(t-lapt); lapt=t; }
#else
#define LAP(k)
#endif
static void flip(int pace) { idle=0; while (now()-last<(u32)pace) idle++; last=now(); shownfb^=1; LOOKAGAIN(shownfb)=shownfb; R16(VID+0xA)=shownfb; }
static void settle(void) { while ((R16(VID+0xA)&1)!=shownfb); }
static void back(int k,int music) { R16(SYS+0x26)=music; R16(SYS+0x20)=k; while (R16(SYS+0x2A)!=k); }
static void page(void) { settle(); bar(0,0,320,224,C_NIGHT); }
static void scene(int part) { u32 t0=now(); seed=77+part; step=0; page(); flip(1); settle(); back(part+1,1+(part&1)); fogfrom=5200; fogsh=10; land.on=track.on=0; begin[part](); while (now()-t0<30-PACE); last=now(); settle(); tell(1); u32 t1=0,sec=0,secp=0; low[part]=999; u32 sum=0; least[part]=0xFFFF;
	for (;;) { LAP(0); nobj=0; move[part](); step++; if (part!=0||1) { R16(SYS+0x22)=across; R16(SYS+0x24)=down; } together(); LAP(1); tell(2); geometry(0); LAP(2); together(); forget(); LAP(3); tell(3); raster(0); together(); LAP(4);
		bar(10,206,46,12,C_NIGHT); put(12,206,NAME[part],C_WHITE,0); bar(240,210,68,6,C_NIGHT); bar(241+1,211,step*64/STEPS&~1,4,C_GOLD);
		if (step==1) { flip(PACE); t1=sec=last; tell(1); continue; } int end=step>STEPS&&PART<0; flip(PACE); secp++; sum+=idle; if (idle<least[part]) least[part]=idle; if (last-sec>=60) { u32 k=(secp*60+30)/(last-sec); if (k<low[part]) low[part]=k; sec=last; secp=0; }
		if (end) break; tell(1); if (PART>=0&&step>=STEPS) step=2; }
	fps[part]=(STEPS*600+(last-t1)/2)/(last-t1); spare[part]=sum/STEPS; settle(); shownfb^=1; R16(VID+0xA)=shownfb; settle(); /* the last picture again: a sum of all its points */
	{ u32 h=check; const u16* p=(const u16*)LINE(0); for (int i=0;i<320*200/2;i++) h=((h<<5)|(h>>27))+*p++; check=h^part; } shownfb^=1; R16(VID+0xA)=shownfb; while (now()-t0<SLOT); }
int main(void) { *(volatile u8*)0xFFFFFE92=0x11; *(volatile u16*)0xFFFFFE80=0xA53F; for (u32* p=(u32*)bss_;p<(u32*)bss_end;) *p++=0; LOOKAGAIN(job)=0;
	R16(VID)=0; while (!(R16(VID+0xA)&0x8000)); for (int i=0;i<256;i++) R16(0x20004200+i*2)=i?D16(PALETTE)[i]:0x8000; /* 0 lets the Mega Drive's picture through */ for (int b=0;b<2;b++) { while (!(R16(VID+0xA)&0x8000)); R16(VID+0xA)=b; while ((R16(VID+0xA)&1)!=b); for (int i=0;i<256;i++) FB[i]=0x100+(i<224?i:0)*160; } shownfb=1; LOOKAGAIN(shownfb)=1;
	R16(SYS+0x30)=0x185; R16(SYS+0x32)=PWMCYC; for (int i=0;i<3;i++) R16(SYS+0x38)=PWMCYC/2; R32(0xFFFFFFB0)=1; R32(0xFFFFFF94)=0x20004034; (void)R32(0xFFFFFF9C); R32(0xFFFFFF9C)=0; R32(0xFFFFFF90)=PWMLOOP; R32(0xFFFFFF98)=PWMLOOP_n; R32(0xFFFFFF9C)=0x18E1;
	__asm__ volatile("ldc %0,sr"::"r"(0xA0)); R16(SYS)=0x8008; lightdir[0]=-6000; lightdir[1]=-13000; lightdir[2]=-7800;
	page(); if (PART<0) { put(24,18,"32X BENCHMARK",C_GOLD,1); put(24,60,"FOUR SCENES, ABOUT 10 SECONDS EACH.",C_WHITE,0); put(24,74,"IT PLAYS BY ITSELF, NOTHING TO PRESS.",C_WHITE,0); put(24,98,"TAKE THE TIME WITH A WATCH FROM THE",C_CYAN,0); put(24,112,"FIRST SCENE TO THE RESULTS.",C_CYAN,0); put(24,150,"VERSION " VERSION,C_GREY,0); }
	flip(1); R16(VID)=0x81; /* 256 colours, in front of the Mega Drive */ while (now()<240&&PART<0); u32 first=now(); if (PART>=0) for (;;) scene(PART); for (int p=0;p<4;p++) scene(p); u32 took=now()-first; page(); flip(1); settle(); back(5,0); page();
	char b[16]; char* e=b+14; put(90,10,"RESULTS",C_GOLD,1); put(24,46,"SCENE          GAME FPS     LOWEST",C_GREY,0); for (int p=0;p<4;p++) { int y=60+p*14; put(24,y,NAME[p],C_WHITE,0); char* s=tenth(e,fps[p]); put(185-(e-s)*7,y,s,C_GOLD,0); s=num(e,low[p]); put(262-(e-s)*7,y,s,C_WHITE,0);
#ifdef TIME
	for (int k=0;k<5;k++) put(30+k*56,y+116,num(e,lap_[p][k]*8/STEPS),C_CYAN,0);
#endif
	}
	put(24,124,"FULL SPEED SHOWS 15 15 15 15",C_CYAN,0); put(24,138,"FIRST SCENE TO HERE       SECONDS IF FAST",C_CYAN,0); put(164,138,tenth(e,took/6),C_WHITE,0); put(24,162,"SAME RUN CHECK",C_GREY,0); for (int i=0;i<8;i++) b[i]="0123456789ABCDEF"[check>>(28-i*4)&15]; b[8]=0; put(136,162,b,C_WHITE,0); if (check==RIGHT) put(206,162,"AS IT SHOULD BE",C_GREEN,0); put(24,186,"VERSION " VERSION,C_GREY,0); put(24,200,"FINISHED. THIS PAGE STAYS.",C_GREY,0); flip(1); for (;;); }
