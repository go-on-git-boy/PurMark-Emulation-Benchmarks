/* main.c : Dingoo A320 Benchmark. A game that plays itself the same way every time and counts its pictures.
   The processor does everything by itself: it moves the things, turns the corners, draws every surface as a textured four-cornered picture and mixes nine voices of sound.
   PART=0..3 repeats one scene */
typedef unsigned char u8; typedef signed char s8; typedef unsigned short u16; typedef short s16; typedef unsigned int u32; typedef int s32;
#include "gen.h"
#ifndef PART
#define PART -1
#endif
#define VERSION "2"
#define RIGHT 0x13BCAE70u
#define PACE 2   /* 60ths of a second for a picture: 30 a second */
#define STEPS 300
#define SLOT 630
#define WIDE 320
#define HIGH 240
#define D32(n) ((const s32*)(n))
#define D16(n) D32(n)
#define D8(n) ((const u8*)(n))
static inline s32 sn(int a) { return D32(SINE)[a&255]; } static inline s32 cs(int a) { return D32(SINE)[(a&255)+64]; }
void* memset(void* d,int c,u32 n) { u8* p=d; while (n--) *p++=c; return d; } void* memcpy(void* d,const void* s,u32 n) { u8* p=d; const u8* q=s; while (n--) *p++=*q++; return d; }
/* ---- what the console's system gives */
typedef struct { u32 rate; u16 bits; u8 channels,volume; } Sound;
extern u8 bss_[],bss_end[];
u16* lcd_get_frame(void); void lcd_set_frame(void); u32 GetTickCount(void); void udelay(u32); void* waveout_open(const Sound*); int waveout_can_write(void*); int waveout_write(void*,const void*,u32);

/* ---- the clock, 60 a second, and the music, one piece of sound for each tick, made a little ahead */
static u32 clock0,ticks; static u32 now(void) { return (GetTickCount()-clock0)*3/50000; }
static s32 music,boom; static s32 was,beat,place_; static struct { s32 f,v,l,r,d; } voice[9];
static void play(int n,s32 f,s32 v,s32 l,s32 r,s32 d) { voice[n].f=f; voice[n].v=v; voice[n].l=l; voice[n].r=r; voice[n].d=d; }
void tick(void) { 
	if (music!=was) { was=music; beat=place_=0; for (int i=0;i<9;i++) voice[i].v=0; }
	if (was) { int s=place_; const s32 *T=D32(TUNE),*B=D32(BASS); if (!beat) { play(0,T[s],5200,5,3,150); if (!(s&1)) play(2,T[s]*3>>1,2600,2,5,50); if (!(s&3)) { play(1,B[s>>2],9000,4,4,110); play(6,312,15000,4,4,900); play(4,T[s]>>1,2600,5,2,30); } play(8,0,(s&3)==2?9000:s&1?1800:3000,4,4,(s&3)==2?700:350); }
		if (was==2) { if (beat==4) { play(5,T[s]*2,2400,2,6,140); play(8,0,1500,3,5,300); } if (beat==2&&!(s&1)) play(1,B[s>>2]*2,7000,4,4,160); }
		if (!(beat&1)) play(3,T[(s+(beat>>1)*2)&31]*2>>(was==2&&beat&4?1:0),1900,beat&2?6:2,beat&2?2:6,90);
		if (++beat==8) { beat=0; place_=(s+1)&31; } }
	if (boom) { play(7,478+boom*26,12000,4,4,520); play(8,0,9000,4,4,420); boom=0; }
	if (voice[6].f>128) voice[6].f-=16; if (voice[7].f>110) voice[7].f-=15;
}
#define RATE 24000
#define PIECE (RATE/60)
static void* wave; static u32 made; static s16 piece[PIECE]; static u32 phase[9]; static s32 soft;
static void sound(void) { static s32 mix_[PIECE]; tick(); for (int k=0;k<PIECE;k++) mix_[k]=0;
	for (int i=0;i<8;i++) { s32 v=voice[i].v*(voice[i].l+voice[i].r)>>4; if (v>0) { u32 p=phase[i],f=voice[i].f<<16; for (int k=0;k<PIECE;k++) { p+=f; mix_[k]+=((s32)p>>16)*(v>>2)>>13; } phase[i]=p; } }
	{ static u32 z=1; s32 v=voice[8].v*(voice[8].l+voice[8].r)>>4; if (v>0) for (int k=0;k<PIECE;k++) { z^=z<<13; z^=z>>17; z^=z<<5; mix_[k]+=((s32)z>>16)*(v>>2)>>13; } }
	for (int i=0;i<9;i++) { s32 v=voice[i].v-voice[i].d; voice[i].v=v<0?0:v; }
	for (int k=0;k<PIECE;k++) { soft+=(mix_[k]-soft)*3>>3; s32 v=soft*5>>4; piece[k]=v>32767?32767:v<-32767?-32767:v; } waveout_write(wave,piece,sizeof piece); }
static void listen(void) { u32 n=now(); if ((s32)(made-n)<0) made=n; while ((s32)(made-now())<4&&waveout_can_write(wave)) { made++; sound(); } }
static void until(u32 t) { listen(); while ((s32)(t-now())>0) { u32 us=t*50000/3-(GetTickCount()-clock0); if (us>16000) us=16000; udelay(us<20?20:us); listen(); } }

/* ---- what is to be seen */
typedef struct { u8 v[4]; s32 tex; s32 n[3]; } Face; typedef struct { s32 nv,nf,rad; s32 v[][3]; } Model;
typedef struct { const Model* m; s32 x,y,z; s32 tint; s32 size; s32 roll; s32 r[9]; } Obj; /* without a model: a picture that always looks at you, tint says which */
#define NOBJ 1000
static Obj objs[NOBJ]; static s32 nobj; static s32 view[9],eye[3];
typedef struct { const s32* h; const u8* t; s32 far,on; s32 lift; } Land; static Land land;
typedef struct { s32 on; s32 at; s32 many; } Track; static Track track;
#define NEAR 90
static s32 fogfrom,fogsh; static s32 lightdir[3];
#define MX 160
#define MY 120
/* ---- the list of surfaces, back to front: each depth has a chain */
enum { SOLID,HOLES,GLOWING,MISTY,DARKER };
typedef struct Quad { struct Quad* next; const u8* src; const u16* pal; s16 x[4],y[4]; u8 size,row,mode; } Quad;
#define NQUAD 6000
#define NDEEP 1024
static Quad quads[NQUAD]; static Quad* deep[NDEEP]; static s32 nquad;
static u16* paint; static u16 lit[(NCUT+8)*12][32]; /* the colours of every texture in 12 lights: 0..5 from dark to bright, 6..11 farther and farther into the haze */
static void lights(void) { static const u8 L[12][2]={{3,0},{4,0},{5,0},{7,0},{8,0},{8,3},{7,4},{6,8},{4,12},{3,15},{2,19},{1,22}}; for (int t=0;t<NCUT+5;t++) for (int l=0;l<12;l++) { const u16* p=(const u16*)(TEX+t*TEXBYTES); for (int i=0;i<32;i++) { s32 c=p[i],r=((c>>11)*L[l][0]>>3)+L[l][1],g=((c>>5&63)*L[l][0]>>3)+L[l][1]*2,b=((c&31)*L[l][0]>>3)+L[l][1]; if (r>31) r=31; if (g>63) g=63; if (b>31) b=31; lit[t*12+l][i]=r<<11|g<<5|b; } } }
typedef struct { s32 x,y,z,ok; } Pt;
static inline s32 inverse(s32 z) { return z<2048?D32(INVERSE)[z]:D32(INVERSE)[z<32768?2048-256+(z>>3):5887]; }
static inline void corner(Pt* p,s32 x,s32 y,s32 z) { p->z=z; if (z<NEAR) { p->ok=0; return; } s32 q=inverse(z); p->ok=1; if (x>22000) x=22000; if (x<-22000) x=-22000; /* far beside the picture; more would not fit into the product */ x=x*q>>15; y=y*q>>15; if (x>6000) x=6000; if (x<-6000) x=-6000; if (y>6000) y=6000; if (y<-6000) y=-6000; p->x=MX+x; p->y=MY+y; }
static inline int farther(s32 z,int l) { s32 f=(z-fogfrom)>>fogsh; if (f<=0) return l; f+=5; return f>11?11:f<6?6:f; }
static inline s32 away(s32 a) { return a<0?-a:a; }
/* the picture's own size follows the size on the screen: 128, 64, 32, 16 or 8 points. part: one of 16 pieces of it */
static void surface(s32 ax,s32 ay,s32 bx,s32 by,s32 cx,s32 cy,s32 dx,s32 dy,int tex,int mode,int light,s32 z,int part) {
	s32 hx=bx-ax,hy=by-ay,vx=dx-ax,vy=dy-ay,gx=cx-dx-hx,gy=cy-dy-hy; s32 w=away(hx)+away(hy)+(away(gx)+away(gy)>>1),h=away(vx)+away(vy)+(away(gx)+away(gy)>>1); if (h>w) w=h; int s=w>104?7:w>52?6:w>26?5:w>13?4:3;
	const u8* q=D8(TEX)+tex*TEXBYTES+64; if (s<7) { q+=16384; if (s<6) { q+=4096; if (s<5) { q+=1024; if (s<4) q+=256; } } } int row=s;
	if (part>=0) { if (s<4) { s=row=4; q-=256; } s-=2; q+=(part&3)<<s; q+=(part>>2&3)<<s+row; }
	if (nquad>=NQUAD) return; Quad* c=&quads[nquad++]; c->src=q; c->pal=lit[tex*12+light]; c->x[0]=ax; c->x[1]=bx; c->x[2]=cx; c->x[3]=dx; c->y[0]=ay; c->y[1]=by; c->y[2]=cy; c->y[3]=dy; c->size=s; c->row=row; c->mode=mode;
	if (z>=NDEEP) z=NDEEP-1; if (z<0) z=0; c->next=deep[z]; deep[z]=c; }
typedef struct { s32 x,u,v; } Edge; static Edge edges[HIGH][2]; static u8 count[HIGH];
static void quad(const Quad* q) { int s=q->size,row=q->row; s32 end=(1<<s+16)-1; const s32 U[4]={0,end,end,0},V[4]={0,0,end,end}; int top=HIGH,low=0;
	for (int i=0;i<4;i++) { int y=q->y[i]; if (y<top) top=y; if (y>low) low=y; } if (top<0) top=0; if (low>HIGH) low=HIGH; for (int y=top;y<low;y++) count[y]=0;
	for (int i=0;i<4;i++) { int j=i+1&3,a=i,b=j; if (q->y[a]>q->y[b]) { a=j; b=i; } int y=q->y[a],e=q->y[b]; if (y==e||y>=HIGH||e<=0) continue; s32 n=e-y,x=(q->x[a]<<16)+0x8000,dx=((q->x[b]-q->x[a])<<16)/n,u=U[a],du=(U[b]-u)/n,v=V[a],dv=(V[b]-v)/n; if (y<0) { x-=dx*y; u-=du*y; v-=dv*y; y=0; } if (e>HIGH) e=HIGH;
		for (;y<e;y++) { int c=count[y]; if (c<2) { Edge* g=&edges[y][c]; g->x=x; g->u=u; g->v=v; count[y]=c+1; } x+=dx; u+=du; v+=dv; } }
	const u8* src=q->src; const u16* pal=q->pal; int mode=q->mode; u32 m=(1<<s)-1;
	for (int y=top;y<low;y++) { if (count[y]<2) continue; const Edge *l=&edges[y][0],*r=l+1; if (l->x>r->x) { r=l; l=&edges[y][1]; } s32 x=l->x>>16,e=r->x>>16,w=e-x; if (w<=0||e<=0||x>=WIDE) continue; s32 u=l->u,v=l->v,du=(r->u-u)/w,dv=(r->v-v)/w; if (x<0) { u-=du*x; v-=dv*x; x=0; } if (e>WIDE) e=WIDE; u16 *o=paint+y*WIDE+x,*z=paint+y*WIDE+e;
#define POINT(...) u32 c=src[((v>>16&m)<<row)+(u>>16&m)]; u+=du; v+=dv; __VA_ARGS__;
		if (mode==SOLID) do { POINT(*o=pal[c]) } while (++o<z); else if (mode==HOLES) do { POINT(if (c) *o=pal[c]) } while (++o<z);
		else if (mode==GLOWING) do { POINT(if (c) { u32 a=pal[c],b=*o,t=a+b,k=(a^b^t)&0x10820; /* what went over the top of each colour */ *o=t-k|k-((k&0x10020)>>5)-((k&0x800)>>6); }) } while (++o<z);
		else if (mode==MISTY) do { POINT(if (c) { u32 a=pal[c],b=*o; *o=(a&b)+(((a^b)&0xF7DE)>>1); }) } while (++o<z); else do { POINT(if (c) *o=(*o&0xF7DE)>>1) } while (++o<z); } }
static __attribute__((noinline)) void seen(const Pt* a,const Pt* b,const Pt* c,const Pt* d,int tex,int light,s32 behind,int part) {
	s32 ax=a->x,ay=a->y,bx=b->x,by=b->y,cx=c->x,cy=c->y,dx=d->x,dy=d->y; if ((ax&bx&cx&dx)<0||(ay&by&cy&dy)<0) return; if (ax>=320&&bx>=320&&cx>=320&&dx>=320) return; if (ay>=240&&by>=240&&cy>=240&&dy>=240) return;
	s32 z=(a->z+b->z+c->z+d->z)>>2; surface(ax,ay,bx,by,cx,cy,dx,dy,tex,SOLID,farther(z,light),(z+behind)>>5,part); }
static inline int front(const Pt* a,const Pt* b,const Pt* c,const Pt* d) { return a->ok&b->ok&c->ok&d->ok&&(c->x-a->x)*(d->y-b->y)>(c->y-a->y)*(d->x-b->x); }
static void face(const Pt* a,const Pt* b,const Pt* c,const Pt* d,int tex,int light,s32 behind,int part) { if (front(a,b,c,d)) seen(a,b,c,d,tex,light,behind,part); }
static inline void place(s32 x,s32 y,s32 z,s32* o) { x=(s16)(x-eye[0]); y=(s16)(y-eye[1]); z=(s16)(z-eye[2]); o[0]=(x*view[0]+y*view[1]+z*view[2])>>14; o[1]=(x*view[3]+y*view[4]+z*view[5])>>14; o[2]=(x*view[6]+y*view[7]+z*view[8])>>14; }
static Pt pts[100]; static s32 turned_[101][3];
static s32 matrix[9]; static void turnby(const s32* w) { for (int i=0;i<9;i++) matrix[i]=w[i]; }
static void many(const s32* p,s32 n,s32* o) { const s32* m=matrix; for (;n--;p+=3,o+=3) { s32 x=p[0],y=p[1],z=p[2]; o[0]=(x*m[0]+y*m[1]+z*m[2])>>14; o[1]=(x*m[3]+y*m[4]+z*m[5])>>14; o[2]=(x*m[6]+y*m[7]+z*m[8])>>14; } }
static s32 where[NOBJ+1][3];
static void thing(const Obj* o,const s32* t) {
	const Model* m=o->m; s32 rad=m?m->rad:o->size; if (t[2]<-rad||t[2]>fogfrom+(7<<fogsh)) return; s32 lim=(t[2]*5>>3)+rad+(rad>>1); if (t[0]>lim||t[0]<-lim) return; lim=(t[2]>>1)+rad+(rad>>1); if (t[1]>lim||t[1]<-lim) return;
	if (!m) { if (t[2]<NEAR) return; s32 q=inverse(t[2]); s32 x=MX+(t[0]*q>>15),y=MY+(t[1]*q>>15),s=o->size*q>>15; if (s<1||s>400) return; if (x+s*2<0||x-s*2>320||y+s*2<0||y-s*2>240) return; int k=o->tint; int mode=k<NCUT?HOLES:k==T_SHADE?DARKER:k==T_SMOKE?MISTY:GLOWING,light=k<NCUT?farther(t[2],4):4; s32 z=(t[2]-(k>=NCUT?40:0))>>5;
		if (k>=NCUT||!o->roll) { /* see-through things stay upright, so that no point is drawn twice; they are turned over instead */ s32 h=o->roll&32?-s:s,v=o->roll&64?-s:s; surface(x-h,y-v,x+h,y-v,x+h,y+v,x-h,y+v,k,mode,light,z,-1); } else { s32 c=s*cs(o->roll)>>14,e=s*sn(o->roll)>>14; surface(x-c+e,y-e-c,x+c+e,y+e-c,x+c-e,y+e+c,x-c-e,y-e+c,k,mode,light,z,-1); } return; }
	{ static s32 c[3][3],d[4][3]; const s32* r=o->r; c[0][0]=r[0]; c[1][0]=r[1]; c[2][0]=r[2]; c[0][1]=r[3]; c[1][1]=r[4]; c[2][1]=r[5]; c[0][2]=r[6]; c[1][2]=r[7]; c[2][2]=r[8]; turnby(view); many(c[0],3,d[0]); s32* M=matrix; for (int k=0;k<3;k++,M+=3) { M[0]=d[0][k]; M[1]=d[1][k]; M[2]=d[2][k]; } }
	many(m->v[0],m->nv,turned_[0]); Pt* P=pts; const s32* q=turned_[0]; for (int i=m->nv;i--;q+=3,P++) corner(P,t[0]+q[0],t[1]+q[1],t[2]+q[2]);
	P=pts; s32 l[3]; for (int k=0;k<3;k++) l[k]=(lightdir[0]*o->r[k]+lightdir[1]*o->r[k+3]+lightdir[2]*o->r[k+6])>>14;
	const Face* f=(const Face*)m->v[m->nv]; for (int i=m->nf;i--;f++) { const Pt *a=P+f->v[0],*b_=P+f->v[1],*c=P+f->v[2],*d=P+f->v[3]; if (!front(a,b_,c,d)) continue; int b=(l[0]*f->n[0]+l[1]*f->n[1]+l[2]*f->n[2])>>18; b+=3; if (b<1) b=1; if (b>5) b=5; int x=f->tex; if (x&0x8000) x=(x&0x7FFF)+o->tint; seen(a,b_,c,d,x,b,0,-1); } }
/* the land: cells of 1024 around a place before the eye */
#define CELLS 36
static Pt rows[2][CELLS+1];
/* a cell so close that part of it is behind the eye: in 16 pieces */
static s32 ways[2][5][3]; static void near4_(void) { static const s32 O[5]={-14,256,512,768,1038}; /* a little over the edge, so that no gap shows */ for (int i=0;i<5;i++) for (int k=0;k<3;k++) { ways[0][i][k]=O[i]*view[k*3]>>14; ways[1][i][k]=O[i]*view[k*3+2]>>14; } }
static void near4(int ci,int cj,int tex,int light) { Pt q[25],*p=q; const s32* H=land.h; s32 a=H[(cj&63)*64+(ci&63)],b=H[(cj&63)*64+((ci+1)&63)],c=H[((cj+1)&63)*64+(ci&63)],d=H[((cj+1)&63)*64+((ci+1)&63)],o[3]; place(ci<<10,land.lift,cj<<10,o);
	for (int j=0;j<5;j++) { const s32* m=ways[1][j]; s32 x=o[0]+m[0],y=o[1]+m[1],z=o[2]+m[2],u=a*(4-j)+c*j,v=(b*(4-j)+d*j-u)>>2; for (int i=0;i<5;i++,p++,u+=v) { s32 h=-(u>>2); const s32* n=ways[0][i]; corner(p,x+n[0]+(h*view[1]>>14),y+n[1]+(h*view[4]>>14),z+n[2]+(h*view[7]>>14)); } }
	for (int j=0;j<4;j++) for (int i=0;i<4;i++) { p=q+j*5+i; face(p+5,p+6,p+1,p,tex,light,420,i|(3-j)<<2); } }
static void lands(void) { const Land* L=&land; s32 r=L->far; s32 cx=eye[0]+(view[6]*r*672>>14),cz=eye[2]+(view[8]*r*672>>14); /* far: half the cells in a row */
	int i0=(cx>>10)-r,j0=(cz>>10)-r,n=r*2; s32 dx0=view[0]>>4,dx1=view[3]>>4,dx2=view[6]>>4; /* one cell across: view*1024>>14 */
	for (int k=0;k<=n;k++) { Pt* P=rows[k&1]; s32 z=(s16)(((j0+k)<<10)-eye[2]),x=(s16)((i0<<10)-eye[0]); const s32* h=L->h+(((j0+k)&63)<<6); s32 a=(x*view[0]+z*view[2])>>14,b=(x*view[3]+z*view[5])>>14,c=(x*view[6]+z*view[8])>>14;
		for (int i=0;i<=n;i++,P++) { s32 y=-h[(i0+i)&63]-eye[1]+L->lift; corner(P,a+(y*view[1]>>14),b+(y*view[4]>>14),c+(y*view[7]>>14)); a+=dx0; b+=dx1; c+=dx2; }
		if (k) { const u8* t=L->t+(((j0+k-1)&63)<<6); const s32* h0=L->h+(((j0+k-1)&63)<<6); Pt *A=rows[k&1],*B=rows[~k&1]; for (int i=0;i<n;i++) if (A[i].ok|A[i+1].ok) { int c0=(i0+i)&63; int l=3+((h0[c0]-h0[(c0+1)&63]+h[c0]-h0[c0])>>8); if (l<1) l=1; if (l>5) l=5; Pt *a0=A+i,*b0=B+i; if (a0->ok&a0[1].ok&b0->ok&b0[1].ok) face(a0,a0+1,b0+1,b0,t[c0],l,420,-1); else if (a0->z>-1400) near4(i0+i,j0+k-1,t[c0],l); } } } }
/* the road: 8 stripes across, one piece for each place of the course */
static const s32 ACROSS[9]={-3600,-1900,-800,-640,0,640,800,1900,3600}; static Pt edge_[2][9];
static void roads(void) { static const u8 T_[8]={T_GRASS,T_GRASS2,T_KERB,T_ROADL,T_ROADR,T_KERB,T_GRASS2,T_GRASS}; static s32 way[2][9][3]; for (int j=0;j<=track.many;j++) { int k=j&1; { const s32* c=D32(TRACK)+((track.at+j)&127)*6; s32 o[3]; place(c[0],c[1],c[2],o); s32 nx=-c[4],nz=c[3]; s32 a=(nx*view[0]>>14)+(nz*view[2]>>14),b=(nx*view[3]>>14)+(nz*view[5]>>14),d=(nx*view[6]>>14)+(nz*view[8]>>14); /* to the left of the way */
			for (int i=0;i<9;i++) { s32 w=-ACROSS[i]; s32* q=way[k][i]; q[0]=o[0]+(a*w>>14); q[1]=o[1]+(b*w>>14)+(i==0||i==8?(view[4]*500>>14):0); q[2]=o[2]+(d*w>>14); corner(&edge_[k][i],q[0],q[1],q[2]); } }
		if (!j) continue; Pt *A=edge_[k],*B=edge_[k^1]; int al=(track.at+j-1)&1; for (int i=0;i<8;i++) { if (A[i].ok&A[i+1].ok&B[i].ok&B[i+1].ok) face(A+i,A+i+1,B+i+1,B+i,T_[i],3+(al&(i!=3&&i!=4)),500,-1); else if (A[i].z>NEAR||A[i+1].z>NEAR) { Pt e[2][2]; for (int f=0;f<=4;f++) { Pt* w=e[f&1]; for (int m=0;m<2;m++) { const s32 *a=way[k^1][i+m],*b=way[k][i+m]; corner(w+m,(a[0]*(4-f)+b[0]*f)>>2,(a[1]*(4-f)+b[1]*f)>>2,(a[2]*(4-f)+b[2]*f)>>2); } if (f) face(w,w+1,e[~f&1]+1,e[~f&1],T_[i],3+(al&(i!=3&&i!=4)),500,-1); } } } } }
/* the picture behind: pieces of 128 x 64, above and below one colour */
static u32 backs; static u16 topc,lowc; static s32 across,down;
static void behind(void) { s32 y0=MY-104-down; u16* o=paint; for (int y=0;y<HIGH;y++) { s32 r=y-y0; if (r<0||r>=128) { u16 c=r<0?topc:lowc; for (int i=WIDE;i--;) *o++=c; continue; } s32 x=across&511; int left=WIDE; while (left) { const u8* q=(const u8*)backs+((x>>7)+(r>>6)*4)*(64+8192); const u16* pal=(const u16*)q; int n=128-(x&127); if (n>left) n=left; const u8* p=q+64+(r&63)*128+(x&127); left-=n; x=(x+n)&511; for (;n--;) *o++=pal[*p++]; } } }
static void geometry(void) { nquad=0; for (int i=0;i<NDEEP;i++) deep[i]=0; if (land.on) { near4_(); lands(); } if (track.on) roads(); static s32 w[NOBJ][3]; s32* q=w[0]; const Obj* o=objs; for (int i=nobj;i--;o++,q+=3) { q[0]=(s16)(o->x-eye[0]); q[1]=(s16)(o->y-eye[1]); q[2]=(s16)(o->z-eye[2]); } if (nobj) { turnby(view); many(w[0],nobj,where[0]); } for (int i=0;i<nobj;i++) thing(&objs[i],where[i]); }
static void draw(void) { behind(); listen(); for (int z=NDEEP;z--;) { if (!(z&31)) listen(); for (const Quad* q=deep[z];q;q=q->next) quad(q); } }

/* ---- writing */
static inline void dot(int x,int y,int c) { paint[y*WIDE+x]=c; }
static void put(int x,int y,const char* t,int c,int big) { for (;*t;t++,x+=big?14:7) { if (*t==' ') continue; const u8* f=(const u8*)FONT+((*t-32)&63)*12; for (int r=0;r<12;r++) for (int b=f[r],i=0;b;b>>=1,i++) if (b&1) { if (big) for (int k=0;k<4;k++) dot(x+i*2+(k&1),y+r*2+(k>>1),c); else dot(x+i,y+r,c); } } }
static void bar(int x,int y,int w,int h,u32 c) { for (;h--;y++) { u16* p=paint+y*WIDE+x; for (int i=w;i--;) *p++=c; } }
static char* num(char* e,s32 v) { *e=0; do { *--e='0'+v%10; v/=10; } while (v); return e; }
static char* tenth(char* e,s32 v) { *e=0; *--e='0'+v%10; *--e='.'; v/=10; do { *--e='0'+v%10; v/=10; } while (v); return e; }

#include "scenes.h"

/* ---- the run */
static const char* const NAME[4]={"FLIGHT","RACE","CROWD","BATTLE"}; static u32 hash; static s32 fps[4],low[4];
static u32 last;
/* drawn in our own memory: the console may show its picture while it is still being drawn */
static u32 own[WIDE*HIGH/2];
static void flip(int pace) { until(last+pace); last=now(); u32* d=(u32*)lcd_get_frame(); const u32* q=own; for (int i=WIDE*HIGH/16;i--;d+=8,q+=8) { d[0]=q[0]; d[1]=q[1]; d[2]=q[2]; d[3]=q[3]; d[4]=q[4]; d[5]=q[5]; d[6]=q[6]; d[7]=q[7]; } lcd_set_frame(); }
static void settle(void) { paint=(u16*)own; } /* where to draw */
static void page(void) { settle(); bar(0,0,WIDE,HIGH,C_NIGHT); }
static void back(int k,int m) { static const u32 B[4][3]={{BACK0,BACK0_TOP,BACK0_LOW},{BACK1,BACK1_TOP,BACK1_LOW},{BACK2,BACK2_TOP,BACK2_LOW},{BACK3,BACK3_TOP,BACK3_LOW}}; backs=B[k][0]; u32 a=B[k][1],b=B[k][2]; topc=a; lowc=b; music=m; }
static void scene(int part) { u32 t0=now(); seed=77+part; step=0; page(); flip(1); back(part,1+(part&1)); fogfrom=5200; fogsh=10; land.on=track.on=0; begin[part](); until(t0+20); last=now(); settle(); u32 t1=0,sec=0,secp=0; low[part]=999;
	for (;;) { nobj=0; move[part](); step++; geometry(); settle(); draw();
		bar(12,218,46,14,C_NIGHT); put(14,219,NAME[part],C_WHITE,0); bar(238,222,68,6,C_NIGHT); bar(240,224,step*64/STEPS,2,C_GOLD);
		if (step==1) { flip(PACE); t1=sec=last; continue; } int end=step>STEPS&&PART<0; if (end) { u32 h=check; const u16* p=paint; for (int i=0;i<WIDE*HIGH;i+=2,p+=2) h=((h<<5)|(h>>27))+(p[0]|(u32)p[1]<<16); hash=h^part; } flip(PACE); secp++; if (last-sec>=60) { u32 k=(secp*60+30)/(last-sec); if (k<low[part]) low[part]=k; sec=last; secp=0; }
		if (end) break; if (PART>=0&&step>=STEPS) step=2; }
	fps[part]=(STEPS*600+(last-t1)/2)/(last-t1); check=hash; until(t0+SLOT); }
int main(void) { static const Sound S={RATE,16,1,100}; for (u8* p=bss_;p<bss_end;p++) *p=0; clock0=GetTickCount(); wave=waveout_open(&S); seed=1; lights(); last=now(); lightdir[0]=-6000; lightdir[1]=-13000; lightdir[2]=-7800; last=now();
	page(); if (PART<0) { put(24,24,"DINGOO BENCHMARK",C_GOLD,1); put(24,68,"FOUR SCENES, ABOUT 10 SECONDS EACH.",C_WHITE,0); put(24,82,"IT PLAYS BY ITSELF, NOTHING TO PRESS.",C_WHITE,0); put(24,106,"TAKE THE TIME WITH A WATCH FROM THE",C_CYAN,0); put(24,120,"FIRST SCENE TO THE RESULTS.",C_CYAN,0); put(24,158,"VERSION " VERSION,C_GREY,0); }
	flip(1); if (PART<0) until(now()+240); u32 first=now(); if (PART>=0) for (;;) scene(PART); for (int p=0;p<4;p++) scene(p); u32 took=now()-first; page(); music=0;
	char b[16]; char* e=b+14; put(90,16,"RESULTS",C_GOLD,1); put(24,54,"SCENE          GAME FPS     LOWEST",C_GREY,0); for (int p=0;p<4;p++) { int y=68+p*14; put(24,y,NAME[p],C_WHITE,0); char* s=tenth(e,fps[p]); put(185-(e-s)*7,y,s,C_GOLD,0); s=num(e,low[p]); put(262-(e-s)*7,y,s,C_WHITE,0);
	}
	put(24,132,"FULL SPEED SHOWS 30 30 30 30",C_CYAN,0); put(24,146,"FIRST SCENE TO HERE       SECONDS IF FAST",C_CYAN,0); put(164,146,tenth(e,took/6),C_WHITE,0); put(24,170,"SAME RUN CHECK",C_GREY,0); for (int i=0;i<8;i++) b[i]="0123456789ABCDEF"[check>>(28-i*4)&15]; b[8]=0; put(136,170,b,C_WHITE,0); if (check==RIGHT) put(206,170,"AS IT SHOULD BE",C_GREEN,0); put(24,194,"VERSION " VERSION,C_GREY,0); put(24,208,"FINISHED. THIS PAGE STAYS.",C_GREY,0); flip(1); for (;;) until(now()+60); }
