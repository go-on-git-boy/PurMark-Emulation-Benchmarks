/* 3do.h : how the 3DO draws what scenes.h asks for. scenes.h and the sums behind it are the PlayStation version's (the Dreamcast staging in whole numbers);
   what stood there for the PlayStation's two chips is here for the 3DO's. The matrix unit turns every corner and puts it into the picture (fast.s xform),
   the cel engine draws every face as one four-cornered cel (fast.s quads), sorted into lists by depth. Faces are made ready before the run: color, light and picture.
   How the chips work was learned from the source of the emulator Opera, which goes back to FreeDO (Alexander Troosh, Maxim Grishin, Allen Wright, John Sammons, Felix Lazarev),
   and from the description of the start program in Opera Boot. No code was copied.
   Units, camera, matrices (4.12) and colors (0xBBGGRR) are those of the PlayStation version. */
typedef struct { s32 x,y,z,code; } Pt;
typedef struct Cel { u32 flags; struct Cel* next; const void *src,*plut; s32 x,y,hdx,hdy,vdx,vdy,hddx,hddy; u32 pixc,pre0,pre1,pad; } Cel;
void xform(const s32* corners,s32 n,const s32* moved,Pt* out); Cel* quads(const u32* faces,s32 n,const Pt* corners,Cel* cel,s32 bias);
#define MADAM 0x03300000
#define MI(r,c) (*(vs32*)(MADAM+0x600+(r)*16+(c)*4))
#define MV(i) (*(vs32*)(MADAM+0x640+(i)*4))
#define MO(i) (*(vs32*)(MADAM+0x660+(i)*4))
#define NHI (*(vu32*)(MADAM+0x680))
#define NLO (*(vu32*)(MADAM+0x684))
#define MGO (*(vu32*)(MADAM+0x7FC))

static inline s32 ab(s32 a) { return a<0?-a:a; }
static inline int cut(int v,int a,int b) { return v<a?a:v>b?b:v; }
static int root(u32 v) { u32 r=0,b=1u<<30; while (b>v) b>>=2; while (b) { if (v>=r+b) { v-=r+b; r=(r>>1)+b; } else r>>=1; b>>=2; } return r; }
static inline s32 isin(int a) { return sint[a&1023]; }
static inline s32 icos(int a) { return sint[(a&1023)+256]; }
typedef struct { s16 m[9],pad; s32 t[3]; } M;
static M cam; static s32 cx,cy,cz; static int zm,zx,zy; static const s32 farz=13000; static int fine_;
static void focal(int h) { if (h==zm&&zx) return; zm=h; zx=160*256/h; zy=120*256/h; }
static void turn(M* m,int ax,int ay,int az) { if (!(ax|az)) { s32 c=isin(ay),d=icos(ay); m->m[0]=d; m->m[1]=0; m->m[2]=c; m->m[3]=0; m->m[4]=4096; m->m[5]=0; m->m[6]=-c; m->m[7]=0; m->m[8]=d; return; } s32 a=isin(ax),b=icos(ax),c=isin(ay),d=icos(ay),e=isin(az),f=icos(az);
	s32 ca=c*a>>12,da=d*a>>12; m->m[0]=(d*f+ca*e)>>12; m->m[1]=(ca*f-d*e)>>12; m->m[2]=c*b>>12; m->m[3]=b*e>>12; m->m[4]=b*f>>12; m->m[5]=-a; m->m[6]=(da*e-c*f)>>12; m->m[7]=(da*f+c*e)>>12; m->m[8]=d*b>>12; }
static const M* last_m;
/* r = a * b, the turning part */
static void mmul(M* r,const M* a,const M* b) { s16 o[9]; const s16* p=a->m; for (int i=0;i<9;i+=3,p+=3) { o[i]=(p[0]*b->m[0]+p[1]*b->m[3]+p[2]*b->m[6])>>12; o[i+1]=(p[0]*b->m[1]+p[1]*b->m[4]+p[2]*b->m[7])>>12; o[i+2]=(p[0]*b->m[2]+p[1]*b->m[5]+p[2]*b->m[8])>>12; } for (int i=0;i<9;i++) r->m[i]=o[i]; last_m=a; /* as on the PlayStation, what follows is turned by a */ }
static void mvec_again(s32 x,s32 y,s32 z,s32* o) { const s16* p=last_m->m; o[0]=(p[0]*x+p[1]*y+p[2]*z)>>12; o[1]=(p[3]*x+p[4]*y+p[5]*z)>>12; o[2]=(p[6]*x+p[7]*y+p[8]*z)>>12; }
static void mvec(const M* a,s32 x,s32 y,s32 z,s32* o) { last_m=a; mvec_again(x,y,z,o); }
static inline void setrot(const M* a) { last_m=a; }
static inline void eye(void) { last_m=&cam; }
static void place(M* m,s32 x,s32 y,s32 z) { m->t[0]=x; m->t[1]=y; m->t[2]=z; }
static void look(s32 x,s32 y,s32 z,int yaw,int pitch,int roll) { M t; turn(&t,-pitch,yaw,roll); for (int i=0;i<3;i++) for (int j=0;j<3;j++) cam.m[i*3+j]=t.m[j*3+i]; cx=x; cy=y; cz=z; last_m=&cam; }
/* a place in the world as the eye sees it */
static void seen_(s32 x,s32 y,s32 z,s32* o) { const s16* p=cam.m; x-=cx; y-=cy; z-=cz; x=cut(x,-32000,32000); y=cut(y,-32000,32000); z=cut(z,-32000,32000); o[0]=(p[0]*x+p[1]*y+p[2]*z)>>12; o[1]=(p[3]*x+p[4]*y+p[5]*z)>>12; o[2]=(p[6]*x+p[7]*y+p[8]*z)>>12; }

/* ---- the matrix unit ---- */
static void use_matrix(const s16* m,int sh) { for (int r=0;r<3;r++) for (int c=0;c<3;c++) MI(r,c)=sh>0?((s32)m[r*3+c]<<4)>>sh:(s32)m[r*3+c]<<(4-sh); NHI=zm*16; NLO=0; }
static void use_cam(void) { use_matrix(cam.m,0); }
/* world corners, as they stand: the camera takes them */
static void world(const s32* v,int n,Pt* out) { const s32 t[3]={-cx,-cy,-cz}; use_cam(); xform(v,n,t,out); }

/* ---- the lists for the cel engine: what lies behind, the depths from far to near, what lies in front ---- */
#define MAXCEL 3500
#define OTN 2048
static Cel* const celmem[2]={(Cel*)0x278000,(Cel*)0x2B0000}; /* behind the three pictures */
Cel *heads[OTN],*tails[OTN]; static Cel *cp,*cend,*bg_first,*bg_last,*fg_first,*fg_last; static int ab_;
#define FLAT_FLAGS 0x3F660020u
#define TEX_FLAGS 0x3FE60000u
#define SOLID 0x20
#define OPAQUE 0x1F001F00u
#define ADD(m) ((u32)((((m)-1)<<10)|0x380)*0x10001u) /* m/8 of the cel, added to what is there */
#define HALFMIX 0x1F811F81u
#define DARKER 0x8F008F00u /* half of what is there */
#define QUARTER_DARKER 0x87008700u
/* a look: what a cel is made of. shifts, flags, picture, palette, mix, two words about the picture */
typedef struct { u32 shifts,flags; const void *src,*plut; u32 pixc,pre0,pre1; } Look;
#define PRE0(h) ((u32)((h)-1)<<6|5)
#define LINE_(w) ((w)<8?8:((w)+3)/4*4)
#define PRE1(w) ((u32)(LINE_(w)/4-2)<<16|0x1000|((w)-1))
#define LG(n) ((n)==1?0:(n)==2?1:(n)==4?2:(n)==8?3:(n)==16?4:(n)==32?5:(n)==64?6:7)
#define TEXLOOK(w,h,flags,src,plut,mix) {LG(w)|LG(h)<<8,flags,src,plut,mix,PRE0(h),PRE1(w)}
/* colors that are made while it runs: two sets, the cel engine reads one while the next is filled */
#define NCOL 2600
static u32 colmem[2][NCOL]; static int ncol;
static inline u32 c15(u32 c) { u32 v=(c&0xF8)<<7|(c>>6&0x3E0)|(c>>19&31); return v?v:1; } /* c: 0xBBGGRR */
static inline const u32* color(u32 c) { u32* p=&colmem[ab_][ncol<NCOL-1?ncol++:ncol]; u32 v=c15(c); *p=v<<16|v; return p; }
static inline void rec(u32* r,u32 ix,const u32* c) { r[0]=ix; r[1]=0; r[2]=FLAT_FLAGS; r[3]=(u32)c; r[4]=(u32)c; r[5]=OPAQUE; r[6]=0x16; r[7]=0x1000; }
static inline void rec_look(u32* r,u32 ix,const Look* k) { r[0]=ix; r[1]=k->shifts; r[2]=k->flags; r[3]=(u32)k->src; r[4]=(u32)k->plut; r[5]=k->pixc; r[6]=k->pre0; r[7]=k->pre1; }
#define TWO 0x10000 /* seen from both sides */
#define IX(a,b,c,d) ((a)|(b)<<8|(c)<<16|(u32)(d)<<24)
static inline void emit_(const u32* f,int n,const Pt* v,int bias) { if (cp+n>=cend) return; cp=quads(f,n,v,cp,bias); }
static Cel* cel_new(void) { if (cp>=cend) return cp-1; Cel* c=cp; cp+=1; return c; }
static void bg_add(Cel* c) { if (bg_last) bg_last->next=c; else bg_first=c; bg_last=c; c->next=0; }
static void fg_add(Cel* c) { if (fg_last) fg_last->next=c; else fg_first=c; fg_last=c; c->next=0; }
/* a picture straight on the screen: at x, y, so wide and so high */
static void rect(Cel* c,const Look* k,int x,int y,int w,int h,int tw,int th) { c->flags=k->flags; c->src=k->src; c->plut=k->plut; c->x=x<<16; c->y=y<<16; c->hdx=(w<<20)/tw; c->hdy=0; c->vdx=0; c->vdy=(h<<16)/th; c->hddx=c->hddy=0; c->pixc=k->pixc; c->pre0=k->pre0; c->pre1=k->pre1; }
static void flat_rect(Cel* c,int x,int y,int w,int h,u32 col) { const u32* p=color(col); Look k={0,FLAT_FLAGS,p,p,OPAQUE,0x16,0x1000}; rect(c,&k,x,y,w,h,1,1); }
static void list_begin(void) { ab_^=1; cp=celmem[ab_]; cend=cp+MAXCEL; ncol=0; bg_first=bg_last=fg_first=fg_last=0; for (int i=0;i<OTN;i++) heads[i]=0; eye(); }
static Cel* list_end(void) { Cel *first=bg_first,*last=bg_last; for (int z=OTN-1;z>=0;z--) if (heads[z]) { if (last) last->next=heads[z]; else first=heads[z]; last=tails[z]; }
	if (fg_first) { if (last) last->next=fg_first; else first=fg_first; last=fg_last; } if (!first) { Cel* c=cel_new(); flat_rect(c,0,0,320,240,0); first=last=c; } last->flags|=0x40000000u; last->next=0; return first; }

/* ---- the palettes that tint a picture ---- */
#define NPAL 1400
static u16 palmem[NPAL][32]; static int npal; static struct { u32 key; const u16* p; } palmap[512];
/* pal i = picture's color i in the light v (128 leaves it as it is) */
static const u16* tint_new(const u8 (*rgb)[3],u32 v) { u16* p=palmem[npal<NPAL-1?npal++:npal]; for (int i=0;i<16;i++) { int r=cut(rgb[i][0]*(v&255)>>7,0,255),g=cut(rgb[i][1]*(v>>8&255)>>7,0,255),b=cut(rgb[i][2]*(v>>16&255)>>7,0,255); u32 q=(r>>3)<<10|(g>>3)<<5|(b>>3); p[i]=q?q:1; p[16+i]=0; } return p; }
/* a palette with holes: 0 stays a hole, i is i/15 of the color c (0xBBGGRR) */
static const u16* shades(u32 c) { c&=0xF0F0F0; u32 key=c|0x2000000; int h=(key^key>>9^key>>17)&511; for (int n=0;n<64&&palmap[h].key;n++,h=(h+1)&511) if (palmap[h].key==key) return palmap[h].p; if (palmap[h].key||npal>=NPAL-1) return palmem[NPAL-1]; u16* p=palmem[npal++]; c|=c>>4&0x0F0F0F; for (int i=0;i<32;i++) { int r=cut((c&255)*i/15,0,255),g=cut((c>>8&255)*i/15,0,255),b=cut((c>>16&255)*i/15,0,255); u32 q=(r>>3)<<10|(g>>3)<<5|(b>>3); p[i]=i&&i<16?(q?q:1):0; } palmap[h].key=key; palmap[h].p=p; return p; }

/* ---- the light of a scene ---- */
typedef struct { u8 lo[3],hi[3]; s16 d[3]; } Sun; static const Sun FLIGHT_L={{107,66,102},{255,219,184},{1720,-2949,-2253}},RACE_L={{112,66,92},{255,230,199},{1720,-3113,-2048}},CROWD_L={{66,51,87},{255,242,209},{-1024,-3277,-2253}},BATTLE_L={{61,33,66},{255,219,199},{819,-3195,-2458}},INSIDE_L={{61,20,36},{255,209,184},{0,-1229,-3686}};
static u8 sl[64][3]; static const Sun* sun_; static void sun(const Sun s) { static Sun k; static int have; if (have&&!memcmp(&k,&s,sizeof k)) return; have=1; k=s; sun_=&k; for (int c=0;c<3;c++) { s32 v=(s32)s.lo[c]<<8,d=(((s32)s.hi[c]-s.lo[c])<<8)/63; for (int i=0;i<64;i++,v+=d) sl[i][c]=v>>8; } }
static u32 litc(u32 c,int l) { l=cut(l,0,63); return ((c&255)*sl[l][0]>>8)|((c>>8&255)*sl[l][1]>>8)<<8|((c>>16&255)*sl[l][2]>>8)<<16; }
static u32 blend(u32 a,u32 b,int t) { int r=((a&255)*(16-t)+(b&255)*t)>>4,g=((a>>8&255)*(16-t)+(b>>8&255)*t)>>4,bl=((a>>16&255)*(16-t)+(b>>16&255)*t)>>4; return r|g<<8|bl<<16; }
static inline u32 halfc(u32 c) { return c>>1&0x7F7F7F; }

static u16 over_[1021]; /* 65536 / n, filled before the run */
/* ---- loose pieces: corners in the world that are gathered and go through the matrix unit together ---- */
#define DN 240
static s32 dv_[DN][3]; static u32 df_[DN/4][8]; static Pt dp_[DN]; static int dnv,dnf,dbias;
static void dyn_flush(void) { if (dnf) { world(&dv_[0][0],dnv,dp_); emit_(&df_[0][0],dnf,dp_,dbias); } dnv=dnf=0; }
static s32 (*dyn(int bias,u32** f))[3] { if (dnv&&(bias!=dbias||dnv+4>DN)) dyn_flush(); dbias=bias; s32 (*v)[3]=dv_+dnv; *f=df_[dnf++]; dnv+=4; return v; }
/* a flat four-cornered piece: corners round it */
static void piece(const s32 (*p)[3],u32 c,int bias) { u32* f; s32 (*v)[3]=dyn(bias,&f); int o=dnv-4; for (int i=0;i<4;i++) for (int k=0;k<3;k++) v[i][k]=p[i][k]; rec(f,IX(o,o+1,o+2,o+3),color(c)); f[1]=TWO; }
static void piece_look(const s32 (*p)[3],const Look* l,int bias) { u32* f; s32 (*v)[3]=dyn(bias,&f); int o=dnv-4; for (int i=0;i<4;i++) for (int k=0;k<3;k++) v[i][k]=p[i][k]; rec_look(f,IX(o,o+1,o+2,o+3),l); f[1]|=TWO; }
/* a picture that always faces the eye: round x, y, z, half sizes w and h in the world. The eye's own right and down give the corners */
static void facing(s32 x,s32 y,s32 z,int w,int h,const Look* l,int bias) { u32* f; s32 (*v)[3]=dyn(bias,&f); int o=dnv-4; const s16* m=cam.m; s32 rx=m[0]*w>>12,ry=m[1]*w>>12,rz=m[2]*w>>12,dx=m[3]*h>>12,dy=m[4]*h>>12,dz=m[5]*h>>12;
	v[0][0]=x-rx-dx; v[0][1]=y-ry-dy; v[0][2]=z-rz-dz; v[1][0]=x+rx-dx; v[1][1]=y+ry-dy; v[1][2]=z+rz-dz; v[2][0]=x+rx+dx; v[2][1]=y+ry+dy; v[2][2]=z+rz+dz; v[3][0]=x-rx+dx; v[3][1]=y-ry+dy; v[3][2]=z-rz+dz; rec_look(f,IX(o,o+1,o+2,o+3),l); f[1]|=TWO; }
/* how large one world unit is at least, so that a thin thing is still one point wide */
static inline int thin(s32 z) { return z/(zm<<1)+1; }
/* a line between two places in the world, half widths ra and rb */
/* the two ends go through the matrix unit, the width is added in the picture: much less to do than a quad standing in the world */
static void line2(const s32* a,const s32* b,int ra,int rb,const Look* l,u32 c,int bias) { s32 v[2][3]={{a[0],a[1],a[2]},{b[0],b[1],b[2]}}; Pt p[2]; world(&v[0][0],2,p); if (p[0].z<250||p[1].z<250||(p[0].code&p[1].code&15)) return; if (p[0].z>16000||p[1].z>16000) return;
	s32 ex=p[1].x-p[0].x,ey=p[1].y-p[0].y,u=ab(ex),w=ab(ey),len=u>w?u+(w>>1):w+(u>>1); if (!len) return; while (len>1020) { len>>=1; ex>>=1; ey>>=1; } if (!len) return; s32 q_=over_[len]; s32 nx=-(ey*q_>>8),ny=ex*q_>>8;
	s32 wa=(ra*zm*(s32)over_[p[0].z>>4])>>16,wb=(rb*zm*(s32)over_[p[1].z>>4])>>16; wa=cut(wa,9,800); wb=cut(wb,9,800);
	s32 ax=nx*wa>>8,ay=ny*wa>>8,bx=nx*wb>>8,by=ny*wb>>8; Pt o[4]={{p[0].x+ax,p[0].y+ay,p[0].z,0},{p[0].x-ax,p[0].y-ay,p[0].z,0},{p[1].x-bx,p[1].y-by,p[1].z,0},{p[1].x+bx,p[1].y+by,p[1].z,0}};
	u32 f[1][8]; if (l) { rec_look(f[0],IX(0,1,2,3),l); f[0][1]|=TWO; } else { rec(f[0],IX(0,1,2,3),color(c)); f[0][1]=TWO; } emit_(&f[0][0],1,o,bias); }
static void line(const s32* a,const s32* b,int thick,u32 c) { line2(a,b,thick,thick,0,c,0); }
static void wire(const s32* a,const s32* b,u32 c) { line2(a,b,1,1,0,c,0); }
static void ribbon(const s32* a,const s32* b,int thick,u32 c,int half_) { (void)half_; line2(a,b,thick,thick,0,c,-2); }
static void curve(const s32* a,const s32* b,const s32* c,u32 k) { s32 p[3],q[3]; for (int i=0;i<=3;i++) { int t=i*1365+(i==3),u=4096-t; int A_=u*u>>12,B_=u*t>>11,C_=t*t>>12; for (int j=0;j<3;j++) q[j]=(a[j]*A_+b[j]*B_+c[j]*C_)>>12; if (i) line2(p,q,1,1,0,k,0); for (int j=0;j<3;j++) p[j]=q[j]; } }

/* ---- soft things ---- */
#define GLOWLOOK(name,m) static const Look name={LG(16)|LG(16)<<8,TEX_FLAGS,0,0,ADD(m),PRE0(16),PRE1(16)}
static Look glowlook(u32 c,int m) { Look k={LG(16)|LG(16)<<8,TEX_FLAGS,glow_white_src,shades(c),ADD(m),PRE0(16),PRE1(16)}; return k; }
/* a ray of light: bright in the middle, dark at the sides, added */
static void ray(const s32* a,const s32* b,int ra,int rb,u32 c0,u32 c1) { (void)c1; u32 c=cut((c0&255)*3>>1,0,255)|cut((c0>>8&255)*3>>1,0,255)<<8|cut((c0>>16&255)*3>>1,0,255)<<16; Look k={LG(8)|LG(2)<<8,TEX_FLAGS,beam_white_src,shades(c),ADD(2),PRE0(2),PRE1(8)}; line2(a,b,ra,rb,&k,0,-30); }
/* shadows: what is there gets darker */
static void dark(s32 x,s32 y,s32 z,int w,int d) { s32 v[4][3]={{x-w+w/4,y,z-d},{x+w+w/4,y,z-d},{x+w+w/4,y,z+d},{x-w+w/4,y,z+d}}; Look k={LG(16)|LG(16)<<8,TEX_FLAGS,shade_src,shade_pal,DARKER,PRE0(16),PRE1(16)}; piece_look((const s32(*)[3])v,&k,30); }
static void blob(s32 x,s32 y,s32 z,int w,int h,int bias) { Look k={LG(16)|LG(16)<<8,TEX_FLAGS,shade_src,shade_pal,DARKER,PRE0(16),PRE1(16)}; facing(x,y,z,w,h,&k,bias); }
static void shadow_on(s32 x,s32 y,s32 z,int w,int h) { blob(x,y,z,w,h,4); }
static void dark_disc(s32 x,s32 y,s32 z,int w) { s32 v[4][3]={{x-w,-y,z-(w>>1)},{x+w,-y,z-(w>>1)},{x+w,-y,z+(w>>1)},{x-w,-y,z+(w>>1)}}; Look k={LG(16)|LG(16)<<8,TEX_FLAGS,shade_src,shade_pal,DARKER,PRE0(16),PRE1(16)}; piece_look((const s32(*)[3])v,&k,40); }
/* clouds and smoke: a soft picture added to what is there. c as on the PlayStation, where 0x808080 is the picture as it is */
static void cloud(s32 x,s32 y,s32 z,int w,int h,u32 c) { u32 k_=cut((c&255)*2,0,255)|cut((c>>8&255)*2,0,255)<<8|cut((c>>16&255)*2,0,255)<<16; Look k={LG(32)|LG(16)<<8,TEX_FLAGS,cloud_src,shades(k_),ADD(8),PRE0(16),PRE1(32)}; s32 d=z-cz; if (d<200&&d>-200) return; facing(x,y,z,w,h,&k,0); }
static void flame(s32 x,s32 z,int w,int h,int f,u32 c) { (void)c; const Look a={LG(16)|LG(32)<<8,TEX_FLAGS,flame0_src,flame0_pal,OPAQUE,PRE0(32),PRE1(16)},b={LG(16)|LG(32)<<8,TEX_FLAGS,flame1_src,flame1_pal,OPAQUE,PRE0(32),PRE1(16)}; facing(x,-(h>>1),z,w,h>>1,f&2?&b:&a,0); }
/* glows and sparks. size: half of it, in the world. c as on the PlayStation */
static void sprite(s32 x,s32 y,s32 z,int size,int cell,u32 c,int abr) { (void)cell; (void)abr; u32 k_=cut((c&255)*2,0,255)|cut((c>>8&255)*2,0,255)<<8|cut((c>>16&255)*2,0,255)<<16; Look k=glowlook(k_,8); if (size<V80(.5f)) { s32 d=z-cz; if (d<250||d>16000) return; s32 m=(d*over_[zm])>>15; if (size<m) size=m; } /* never smaller than one point */ facing(x,y,z,size,size,&k,-40); }

/* ---- a tile of four corners of the world: the finish line and the truss ---- */
static void pane(s32 (*c)[3],int cell,u32 k) { s32 v[4][3]; for (int i=0;i<3;i++) { v[0][i]=c[0][i]; v[1][i]=c[1][i]; v[2][i]=c[3][i]; v[3][i]=c[2][i]; } if (cell==12) { const Look l={LG(64)|LG(32)<<8,TEX_FLAGS,check_src,check_pal,OPAQUE,PRE0(32),PRE1(64)}; piece_look((const s32(*)[3])v,&l,0); } else { Look l={LG(32)|LG(32)<<8,TEX_FLAGS,truss_src,truss_pal,k==0x181418?0x03000300u:OPAQUE,PRE0(32),PRE1(32)}; piece_look((const s32(*)[3])v,&l,0); } }

/* ---- a board with the tired eye on it: one of 16 pictures, 30 a second ---- */
static void screen(s32 x,s32 y,s32 z,int w,int a,int frame) { s32 c=icos(a)*w>>12,s=-isin(a)*w>>12; static const u32 *const SRC[16]={eye0_src,eye1_src,eye2_src,eye3_src,eye4_src,eye5_src,eye6_src,eye7_src,eye8_src,eye9_src,eye10_src,eye11_src,eye12_src,eye13_src,eye14_src,eye15_src},*const PAL_[16]={eye0_pal,eye1_pal,eye2_pal,eye3_pal,eye4_pal,eye5_pal,eye6_pal,eye7_pal,eye8_pal,eye9_pal,eye10_pal,eye11_pal,eye12_pal,eye13_pal,eye14_pal,eye15_pal};
	int f=(now>>2)&15; Look l={LG(64)|LG(32)<<8,TEX_FLAGS|SOLID,SRC[f],PAL_[f],OPAQUE,PRE0(32),PRE1(64)}; s32 v[4][3]={{x-c,y-w,z-s},{x+c,y-w,z+s},{x+c,y+w,z+s},{x-c,y+w,z-s}}; piece_look((const s32(*)[3])v,&l,-4); if (frame) { s32 cc=c*34/32,ss=s*34/32,ww=w*34/32; s32 u[4][3]={{x-cc,y-ww,z-ss+(w>>3)},{x+cc,y-ww,z+ss+(w>>3)},{x+cc,y+ww,z+ss+(w>>3)},{x-cc,y+ww,z-ss+(w>>3)}}; piece((const s32(*)[3])u,0x18081A,0); } }

/* ---- things ---- */
static s32 mx_scale(s32 dot,s32 q) { /* dot*4096/q, with the matrix unit's own division */
	MV(0)=dot; MV(1)=0; MV(2)=q; MGO=3; MGO=3; return MO(0); }
static void thing_at(const Thing* t,const M* r,int k) { int sh=t->sh-fine_; s32 x=r->t[0]-cx,y=r->t[1]-cy,z=r->t[2]-cz; s32 reach=(t->reach*(k>>2)>>10)<<fine_; if (x>15000||x<-15000||z>15000||z<-15000) return;
	s32 o[3]; seen_(r->t[0],r->t[1],r->t[2],o); s32 d=o[2],qx=ab(o[0]),qy=ab(o[1]); s32 dr=cut(d+reach,0,32000); if (d+reach<200||d-reach>farz||qx>(dr*zx>>8)+reach||qy>(dr*zy>>8)+reach) return;
	M w; mmul(&w,&cam,r); s32 m[9]; for (int i=0;i<9;i++) m[i]=sh>0?w.m[i]>>sh:w.m[i]<<-sh;
	/* how far to move the thing's own corners, so that the matrix puts them where it stands: the matrix turned back */
	s32 T[3],dot[3],q[3]; for (int j=0;j<3;j++) { dot[j]=m[j]*o[0]+m[3+j]*o[1]+m[6+j]*o[2]; q[j]=m[j]*m[j]+m[3+j]*m[3+j]+m[6+j]*m[6+j]; if (q[j]<64) return; }
	MI(0,0)=65536; MI(0,1)=0; MI(0,2)=0; MI(1,0)=0; MI(1,1)=65536; MI(1,2)=0; MI(2,0)=0; MI(2,1)=0; MI(2,2)=65536; NHI=4096; NLO=0; for (int j=0;j<3;j++) T[j]=mx_scale(dot[j],q[j]);
	for (int i=0;i<9;i++) MI(i/3,i%3)=m[i]<<4; NHI=zm*16; NLO=0;
	static Pt pts[256]; for (int i=0;i<t->n;i++) { const Part* p=&t->p[i]; xform(p->v,p->nv,T,pts); emit_(p->f,p->nf,pts,0); } }
static void thing(const Thing* t,const M* r,int k) { thing_at(t,r,k); }

/* ---- what lies behind everything ---- */
static void fill(u32 c) { Cel* q=cel_new(); flat_rect(q,0,0,320,240,c); bg_add(q); }
static void shade4(int z,int x,int y,int w,int h,u32 a,u32 b) { (void)z; int n=h>>3; if (n>24) n=24; for (int i=0;i<n;i++) { Cel* q=cel_new(); int y0=y+h*i/n,y1=y+h*(i+1)/n; flat_rect(q,x,y0,w,y1-y0,blend(a,b,i*16/n)); bg_add(q); } }
/* the sky: one picture as wide as the screen and a little more, it moves slowly to the side */
static void sky(int n,int at,int low) { at&=255; const u32* src=n?sky1_src:sky0_src; const u32* pal=n?sky1_pal:sky0_pal; int rows=low*128/240; if (rows>128) rows=128; int x=-(at*5>>2);
	/* two pictures side by side, each 320 wide; only the part on the screen is given to the cel engine, in steps of 4 points of the picture (5 of the screen) */
	for (int i=0;i<2;i++,x+=320) { int t0=0,x0=x; while (x0<-4) { x0+=5; t0+=4; } int t1=t0,x1=x0; while (t1<256&&x1<320) { x1+=5; t1+=4; } if (t1<=t0) continue; Cel* c=cel_new(); Look l={0,TEX_FLAGS|SOLID,(const u8*)src+t0,pal,OPAQUE,PRE0(rows),(u32)(256/4-2)<<16|0x1000|(t1-t0-1)}; rect(c,&l,x0,0,0,low,256,rows); c->hdx=(1<<20)+(1<<18); c->vdy=(240<<16)/128; bg_add(c); }
	if (low<240) { Cel* c=cel_new(); flat_rect(c,0,low,320,240-low,n?SKY1_UNDER:SKY0_UNDER); bg_add(c); } }
/* ---- letters, the name, bars ---- */
static const u32* textpal(u32 c) { static struct { u32 c; u16 p[32]; } m[12]; static int n; for (int i=0;i<n;i++) if (m[i].c==c) return (const u32*)m[i].p; int i=n<12?n++:11; m[i].c=c; for (int k=0;k<32;k++) m[i].p[k]=0; m[i].p[1]=0x0401; m[i].p[2]=c15(c); return (const u32*)m[i].p; }
static void words(int x,int y,int step_,u32 c,const char* t,int middle) { if (middle) { int n=0; while (t[n]) n++; x-=n*step_>>1; } const u32* p=textpal(c); for (;*t;t++,x+=step_) { int q=*t-32; if (q<=0||q>63) continue; Look l={0,TEX_FLAGS,GLYPH[q],p,OPAQUE,PRE0(10),PRE1(8)}; Cel* cl=cel_new(); rect(cl,&l,x,y,8,10,8,10); fg_add(cl); } }
static void name(int x,int y) { Look l={0,TEX_FLAGS,logo_src,logo_pal,OPAQUE,PRE0(logo_H),PRE1(logo_W)}; Cel* c=cel_new(); rect(c,&l,x,y,logo_W,logo_H,logo_W,logo_H); fg_add(c); }
#define mode(a,b) ((void)0)
static void fg_box(int x,int y,int w,int h,u32 col) { Cel* c=cel_new(); flat_rect(c,x,y,w,h,col); fg_add(c); }
static void hud(void) { fg_box(250,13,58,5,0x100814); int w=step*56/600; if (w) fg_box(251,14,w,3,0x40D0FF); }

/* ---- a bent tube from a over b to c with n sides; its corners stand in the world ---- */
static int pipe_near;
static void pipe(const s32* a,const s32* b,const s32* c,int ra,int rb,int rc,int rings,int n,u32 col,int cell) { s32 o[3]; seen_(b[0],b[1],b[2],o); s32 big=ra+rb+ab(c[1]-a[1])+ab(c[0]-a[0]); if (o[2]+big<200||o[2]>farz||ab(o[0])>o[2]*2+big||ab(o[1])>o[2]*2+big) return;
	static s32 v[64][3]; static u32 f[56][8]; static Pt p_[64]; static struct { u32 col; const Sun* s; u32 c[16]; } rc_[16]; static int rn; u32* ramp=0; for (int i=0;i<16;i++) if (rc_[i].s==sun_&&rc_[i].col==col+(cell<0)) { ramp=rc_[i].c; break; }
	if (!ramp) { int m=rn++&15; rc_[m].s=sun_; rc_[m].col=col+(cell<0); ramp=rc_[m].c; for (int i=0;i<16;i++) { u32 q=litc(col,i*4+2); q=c15(cell<0?q:blend(q,0,3)); ramp[i]=q<<16|q; } } u8 lum[2][8]; int nf=0; const s16* L=sun_->d; s16 ring[8][2]; for (int k=0;k<n;k++) { ring[k][0]=icos(k*1024/n); ring[k][1]=isin(k*1024/n); }
	for (int i=0;i<=rings;i++) { int t=i*4096/rings,u=4096-t,A_=u*u>>12,B_=u*t>>11,C_=t*t>>12; s32 d[3],p[3]; for (int k=0;k<3;k++) { p[k]=(a[k]*A_+b[k]*B_+c[k]*C_)>>12; d[k]=((b[k]-a[k])*u+(c[k]-b[k])*t)>>12; }
		while (ab(d[0])>16000||ab(d[1])>16000||ab(d[2])>16000) { d[0]>>=1; d[1]>>=1; d[2]>>=1; }
		int l=root(d[0]*d[0]+d[1]*d[1]+d[2]*d[2]); if (!l) l=1; for (int k=0;k<3;k++) d[k]=(d[k]<<12)/l; s32 w[3]={4096-(d[0]*d[0]>>12),-(d[0]*d[1]>>12),-(d[0]*d[2]>>12)}; l=root(w[0]*w[0]+w[1]*w[1]+w[2]*w[2]); if (!l) l=1; for (int k=0;k<3;k++) w[k]=(w[k]<<12)/l; s32 x[3]={(d[1]*w[2]-d[2]*w[1])>>12,(d[2]*w[0]-d[0]*w[2])>>12,(d[0]*w[1]-d[1]*w[0])>>12};
		int R=t<2048?ra+((rb-ra)*t>>11):rb+((rc-rb)*(t-2048)>>11); int lw=(w[0]*L[0]+w[1]*L[1]+w[2]*L[2])>>12,lx=(x[0]*L[0]+x[1]*L[1]+x[2]*L[2])>>12;
		for (int k=0;k<n;k++) { s32 co=ring[k][0],si=ring[k][1]; s32* q=v[i*n+k]; for (int j=0;j<3;j++) q[j]=p[j]+((((w[j]*co+x[j]*si)>>12)*R)>>12); int y=24+((((co*lw+si*lx)>>12)*36)>>8); lum[i&1][k]=cut(y>>2,0,15); }
		if (i) for (int k=0;k<n;k++) { int e=k+1==n?0:k+1,A=(i-1)*n+k,B=(i-1)*n+e,C=i*n+k,D=i*n+e; rec(f[nf++],IX(A,B,D,C),&ramp[(lum[0][k]+lum[0][e]+lum[1][k]+lum[1][e])>>2]); } }
	world(&v[0][0],(rings+1)*n,p_); emit_(&f[0][0],nf,p_,-pipe_near); }

/* ---- FLIGHT: the land. Squares get larger with the distance, 5 by 4 steps of the Dreamcast version near the eye, 20 by 16 far away ---- */
static s32 lp[3][50][15][3]; static u8 ll[3][50][16]; static const u16* landpal[16][16];
static void speakers_in(void);
static void land_in(void) { static int done; sun(FLIGHT_L); if (done) return; done=1; for (int i=1;i<1021;i++) over_[i]=i<2?65535:65536/i; for (int l=0;l<3;l++) for (int j=0;j<(l?26:50);j++) { int r=(j<<(l+2))-20; s32 q[3][3]; for (int k=0;k<3;k++) { int w=r+k*4-4; q[k][0]=icos(w*3329>>8); q[k][1]=icos(w*5427>>8); q[k][2]=isin(w*5427>>8); } for (int i=0;i<15;i++) { int x=(i-7)*(5<<l); s32 p[3][3]; for (int k=0;k<3;k++) { int y=x+k*5-5; p[k][0]=isin((y*14995>>10)+163)*3328>>12; p[k][1]=isin(y*35021>>10)*1536>>12; p[k][2]=icos(y*35021>>10)*1536>>12; }
		#define H_(a,b) ((p[a][0]*q[b][0]+p[a][1]*q[b][1]+p[a][2]*q[b][2])>>16)
		s32* v=lp[l][j][i]; v[0]=x*80; v[1]=-H_(1,1); v[2]=r*80; ll[l][j][i]=cut(19+(((H_(0,1)-H_(2,1))*28+(H_(1,2)-H_(1,0))*35)>>10),0,31); } }
	for (int f=0;f<16;f++) for (int i=0;i<16;i++) landpal[f][i]=tint_new(leather_RGB,blend(halfc(litc(0xFFFFFF,i*4+2)),0x4D6C6F,f));
	speakers_in(); }
static void land(void) { static const s16 from[4]={6,28,70,154}; int z0=cz*205>>14; static Pt pt[2][15]; static u32 f[14][8];
	for (int l=0;l<3;l++) { int k=l+2,r=(z0+from[l]+20)>>k,e=((z0+from[l+1]+20)>>k)+1,j=0,first=1; if (e>(l?25:49)) e=l?25:49; if (r<0) r=0; for (;r<=e;r++,j^=1) { const s32 (*v)[3]=(const s32(*)[3])lp[l][r]; world(&v[0][0],15,pt[j]); if (first) { first=0; continue; }
		/* the row before and this one */ static Pt both[30]; for (int i=0;i<15;i++) { both[i]=pt[j^1][i]; both[15+i]=pt[j][i]; } const u8 *lb=ll[l][r-1],*la=ll[l][r]; int fg=cut((v[0][2]-cz-3200)*101>>16,0,15);
		for (int i=0;i<14;i++) { int li=(la[i]+lb[i+1]+la[i+1]+lb[i])>>3; if (li>15) li=15; u32* q=f[i]; q[0]=IX(15+i,16+i,i+1,i); q[1]=LG(leather_W)|LG(leather_H)<<8|TWO; q[2]=TEX_FLAGS|SOLID; q[3]=(u32)leather_src; q[4]=(u32)landpal[fg][li]; q[5]=OPAQUE; q[6]=PRE0(leather_H); q[7]=PRE1(leather_W); }
		emit_(&f[0][0],14,both,10+l*6); } } }

/* the loudspeakers: boxes that breathe. A box's corners are sums, its front has the picture of a loudspeaker */
static const u16* spkpal[16]; static const u32* spkside[16][3];
static u32 spkcol[16][3];
static void speakers_in(void) { static const u8 e[4]={43,9,38,49}; for (int f=0;f<16;f++) { u32 front=f<6?blend(halfc(litc(0xFFFFFF,e[0])),0x4D6C6F,f):blend(litc(0x3C2C3C,e[0]),0x5870C8,f); if (f>=6) front=blend(0x606060,front,8); spkpal[f]=tint_new(speaker_RGB,front); for (int k=1;k<4;k++) { u32 q=c15(blend(litc(0x3C2C3C,e[k]),0x5870C8,f)); spkcol[f][k-1]=q<<16|q; spkside[f][k-1]=&spkcol[f][k-1]; } } }
#define SPK_MAX 130
static void boxes_out(void) { static s32 v[SPK_MAX*8][3]; static Pt pt[SPK_MAX*8]; static u32 f[4][8]; static u8 fog[SPK_MAX]; int nb=0; int base=(cz+1360)/480;
	for (int k=base;k<base+SPEAKER_ROWS&&k<23;k++) { const s16* b=boxes+k*13*8; for (int i=0;i<13&&nb<SPK_MAX;i++,b+=8) { s32 d=b[1]-cz,z=d-1360,x=b[0]; if (x<480&&x>-480&&z<1760) continue; if (d<200||cut(ab(x-cx),0,30000)*185>(d+b[3])*160+b[3]*200) continue;
		int far_=d>2400; int S=b[3],w=isin((now*2621>>8)+b[4]),h=(S*(b[6]+(w*205>>12)))>>12,bow=z<1120&&x<1120&&x>-1120?(1120-z)*440>>10:0; s32 sn=isin(b[5]),cs=icos(b[5]); int fg=d<3850?0:(d-3200)*101>>16; if (fg>15) fg=15;
		s32 ax=cs*S>>13,az=-sn*S>>13,bx=(sn*S>>6)*41>>13,bz=(cs*S>>6)*41>>13,sk=b[7]*S>>13,y0=b[2]+bow; s32 (*q)[3]=v+nb*8;
		for (int e=0;e<8;e++) { int p=e&1?1:-1,r=e&4?1:-1; q[e][0]=x+p*ax+r*bx; q[e][2]=b[1]+p*az+r*bz; q[e][1]=y0-p*sk-(e&2?0:h); } fog[nb++]=fg|far_<<7; } }
	world(&v[0][0],nb*8,pt);
	for (int n=0;n<nb;n++) { int fg=fog[n]&127,far_=fog[n]>>7; const Pt* p=pt+n*8; /* corners: 1 right, 2 low, 4 far */
		u32* q=f[0]; q[0]=IX(0,1,3,2); q[1]=LG(16)|LG(16)<<8|TWO; q[2]=TEX_FLAGS|SOLID; q[3]=(u32)speaker_src; q[4]=(u32)spkpal[fg]; q[5]=OPAQUE; q[6]=PRE0(16); q[7]=PRE1(16);
		if (!far_) { rec(f[1],IX(0,4,6,2),spkside[fg][0]); rec(f[2],IX(5,1,3,7),spkside[fg][1]); } rec(f[3],IX(5,4,0,1),spkside[fg][2]); if (far_) { for (int i=0;i<8;i++) f[1][i]=f[3][i]; } emit_(&f[0][0],far_?2:4,p,0); /* far away the sides are too thin to see */ } }

/* ---- RACE: the road of tongue, nine points across, rows that stand still in the world, further apart far away ---- */
static s32 bendx(s32 z); static s32 bendy(s32 z); static const u16* roadpal[16][2]; static u32 jawc[16][8];
static void road(void) { static const s16 ux[9]={-600,-400,-200,-100,0,100,200,400,600},uy[9]={-25,-65,-88,-94,-36,-94,-88,-65,-25}; s32 tr_=now*22*80/60; int r=(tr_-V80(8.2f))/112,first=1,j=0; static int dep[2]; static s32 row[9][3]; static Pt pt[2][9],both[18]; static u32 f[8][8];
	for (;;) { s32 z=r*112-tr_; if (z>V80(126)) break; s32 x=bendx(z),y=bendy(z); s32 a=isin(r*538),b=isin(r*1137); for (int i=0;i<9;i++) { row[i][0]=x+ux[i]; row[i][1]=-y+uy[i]-((i&1?a:b)>>10); row[i][2]=z; } world(&row[0][0],9,pt[j]); dep[j]=z-cz<3200?0:cut((z-cz-3200)*119>>16,0,15);
		if (!first) { for (int i=0;i<9;i++) { both[i]=pt[j][i]; both[9+i]=pt[j^1][i]; } for (int i=0;i<8;i++) { u32* q=f[i]; q[0]=IX(i,i+1,10+i,9+i); q[1]=LG(leather_W)|LG(leather_H)<<8|TWO; q[2]=TEX_FLAGS|SOLID; q[3]=(u32)leather_src; q[4]=(u32)roadpal[(dep[0]+dep[1])>>1][i==3||i==4]; q[5]=OPAQUE; q[6]=PRE0(leather_H); q[7]=PRE1(leather_W); }
			emit_(&f[0][0],8,both,14); }
		first=0; j^=1; int st=1; if (z>-V80(1)&&!(r&1)) st=2; if (z>V80(22)&&!(r&3)) st=4; r+=st; } }
static void tooth_in(void);
static void teeth_in(void) { static int done; sun(RACE_L); if (done) return; done=1; for (int f=0;f<16;f++) { roadpal[f][0]=tint_new(leather_RGB,blend(halfc(litc(0xFFFFFF,54)),0x545F6F,f)); roadpal[f][1]=tint_new(leather_RGB,blend(halfc(litc(0xFFFFFF,30)),0x545F6F,f)); static const u8 e[8]={47,37,54,41,44,30,34,18}; for (int k=0;k<8;k++) { u32 q=c15(blend(litc(k<4?0xBEDFEA:0x4A30A6,e[k]),0x6050C8,f)); jawc[f][k]=q<<16|q; } } tooth_in(); }
static s32 toothv[3][2][12][3];
static void tooth_in(void) { for (int n=0;n<3;n++) for (int e=0;e<2;e++) { int hh=104+n*14,g=e?1:-1; s32 (*v)[3]=toothv[n][e];
		for (int p=0;p<8;p++) { int up=p&2?-hh:hh; v[p][0]=(p&1?-g*60:g*60)-g*up/8; v[p][1]=-56-up; v[p][2]=p&4?68:-68; }
		for (int p=0;p<4;p++) { v[8+p][0]=-g*(p&2?100:76); v[8+p][2]=(p&1?1:-1)*(p&2?112:62); v[8+p][1]=p&2?8:-84; } } }
static void jaws(void) { s32 tr_=now*22*80/60; int f0=tr_/200; s32 z=-V80(12)-(tr_-f0*200); static s32 v[TEETH*2*12][3]; static Pt pt[TEETH*2*12]; static struct { u8 fg,e; } t_[TEETH*2]; int n=0;
	for (int i=0;i<TEETH;i++,z+=200) { if (z-cz<200) continue; int k=i+f0; s32 x0=bendx(z),y0=-bendy(z); int fg=z-cz<3200?0:cut((z-cz-3200)*119>>16,0,15); int hn=(k*7)%3; for (int e=0;e<2;e++) { int g=e?1:-1; s32 x=x0+g*688; if (cut(ab(x-cx),0,30000)*192>(z-cz)*160+60000) continue; int jt=(dice[(k&63)+64*(e+1)]-128)>>4;
		s32 (*q)[3]=v+n*12; const s32 (*s)[3]=(const s32(*)[3])toothv[hn][e]; for (int p=0;p<12;p++) { q[p][0]=x+s[p][0]; q[p][1]=y0+s[p][1]; q[p][2]=z+s[p][2]+(p<8&&(p&1)?jt:-jt); } t_[n].fg=fg; t_[n].e=e; n++; } }
	world(&v[0][0],n*12,pt);
	for (int i=0;i<n;i++) { int e=t_[i].e; const u32* c=jawc[t_[i].fg]; static u32 f[5][8]; int few=pt[i*12].z>2600; rec(f[0],e?IX(3,2,0,1):IX(2,3,1,0),&c[3]); rec(f[1],e?IX(7,3,1,5):IX(3,7,5,1),&c[e?1:0]); rec(f[2],e?IX(6,7,3,2):IX(7,6,2,3),&c[2]); rec(f[3],IX(8,9,11,10),&c[e?5:4]); rec(f[4],IX(9,8,10,11),&c[e?5:4]); emit_(&f[0][0],few?3:5,pt+i*12,0); } }

/* ---- a surface of w by h points, rows one after another, each square a picture tinted by its own color ---- */
static void surface(const s32* v,const u16* const* pals,const u32* src,int tw,int th,int w,int h,int bias) { static Pt pt[80]; static u32 f[24][8];
	world(v,w*h,pt); for (int j=1;j<h;j++) { for (int i=0;i+1<w;i++) { u32* q=f[i]; q[0]=IX(i,i+1,w+i+1,w+i); q[1]=LG(tw)|LG(th)<<8|TWO; q[2]=TEX_FLAGS|SOLID; q[3]=(u32)src; q[4]=(u32)*pals++; q[5]=OPAQUE; q[6]=PRE0(th); q[7]=PRE1(tw); } emit_(&f[0][0],w-1,pt+(j-1)*w,bias); } }

/* ---- CROWD: the room ---- */
#define W_(f) ((int)((f)*160))
static s32 wallp[6][6][3],topp[4][17][3],sidep[2][17][3],curt[3][24][3]; static const u16 *wallpal[25],*toppal[48],*sidepal[16],*curtpal[16];
static u32 warm(int l) { l=cut(l,0,4096); return (4+(l*124>>12))|(u32)(2+(l*105>>12))<<8|(u32)(4+(l*80>>12))<<16; }
static void room_in(void) { static int done; sun(CROWD_L); if (done) return; done=1; u32 wallc[6][6],topc[4][17],sidec[2][17]; for (int j=0;j<6;j++) for (int i=0;i<6;i++) { int x=i*4-10,y=j*3-6; wallp[j][i][0]=x*160; wallp[j][i][1]=-(y+5)*160; wallp[j][i][2]=W_(12); int d=4096-(x*x+y*y)*31; wallc[j][i]=warm(d<205?205:d); }
	for (int i=0;i<17;i++) { for (int j=0;j<4;j++) { topp[j][i][0]=(icos(i*64)*(j*336))>>12; topp[j][i][1]=-W_(.45f); topp[j][i][2]=W_(8)+((isin(i*64)*(j*336))>>12); topc[j][i]=warm(4096-j*819); } for (int j=0;j<2;j++) { sidep[j][i][0]=(icos(i*64)*1024)>>12; sidep[j][i][1]=-W_(.45f)+j*W_(1.1f); sidep[j][i][2]=W_(8)+((isin(i*64)*1024)>>12); sidec[j][i]=warm(1311-j*410); } }
	for (int j=0;j<5;j++) for (int i=0;i<5;i++) wallpal[j*5+i]=tint_new(brick_RGB,blend(blend(wallc[j][i],wallc[j][i+1],8),blend(wallc[j+1][i],wallc[j+1][i+1],8),8));
	for (int j=0;j<3;j++) for (int i=0;i<16;i++) toppal[j*16+i]=tint_new(boards_RGB,blend(topc[j][i],topc[j+1][i+1],8)); for (int i=0;i<16;i++) sidepal[i]=tint_new(boards_RGB,blend(sidec[0][i],sidec[1][i+1],8));
	static const u8 a[3]={31,0,10},b[3]={242,41,76}; for (int i=0;i<16;i++) { u32 c=0; for (int k=0;k<3;k++) c|=(u32)((a[k]+(b[k]-a[k])*i/15)*(k?8:14)>>5)<<(k*8); curtpal[i]=tint_new(leather_RGB,c); } }
static void room(void) { surface(&wallp[0][0][0],wallpal,brick_src,32,32,6,6,60);
	/* the stage: a round top, in three rings, and its side */ for (int j=0;j<3;j++) surface(&topp[j][0][0],toppal+j*16,boards_src,16,16,17,2,40);
	surface(&sidep[0][0][0],sidepal,boards_src,16,16,17,2,20);
	static const u16* cp_[2][23]; for (int g=-1;g<2;g+=2) { for (int j=0;j<3;j++) for (int i=0;i<24;i++) { int p=i*301+(now*524>>8)+j*256; s32 w=isin(p); s32* q=curt[j][i]; q[0]=g*(W_(8.2f)+i*62); q[1]=-W_(13)+j*W_(7); q[2]=W_(10.3f)+(w*88>>12)-i*15; if (j<2&&i<23) { int l=1434+(icos(p)*1147>>12)+j*600+300; cp_[j][i]=curtpal[cut(l>>8,0,15)]; } }
		surface(&curt[0][0][0],&cp_[0][0],leather_src,8,8,24,3,10); } }
/* the back of a cat's head is one picture; k: how large (4096 is 1.0) */
#define NHEAD 480
static s32 headv[NHEAD*4][3]; static u32 headf[NHEAD][8]; static Pt headp[DN]; static int nhead;
static void backs(void) { }
static void heads_flush(void) { for (int i=0;i<nhead;i+=60) { int n=nhead-i<60?nhead-i:60; world(&headv[i*4][0],n*4,headp); emit_(&headf[i][0],n,headp,0); } nhead=0; }
static const u32* head_pic=head_src;
static void head_at(int k,s32 x,s32 y,s32 z,int fur) { if (nhead>=NHEAD) return;
	int w=170*k>>12,up=212*k>>12,dn=114*k>>12; const s16* m=cam.m; s32 rx=m[0]*w>>12,ry=m[1]*w>>12,rz=m[2]*w>>12,ux=m[3]*up>>12,uy=m[4]*up>>12,uz=m[5]*up>>12,dx=m[3]*dn>>12,dy=m[4]*dn>>12,dz=m[5]*dn>>12; s32 (*v)[3]=headv+nhead*4; int b=(nhead%60)*4;
	v[0][0]=x-rx-ux; v[0][1]=y-ry-uy; v[0][2]=z-rz-uz; v[1][0]=x+rx-ux; v[1][1]=y+ry-uy; v[1][2]=z+rz-uz; v[2][0]=x+rx+dx; v[2][1]=y+ry+dy; v[2][2]=z+rz+dz; v[3][0]=x-rx+dx; v[3][1]=y-ry+dy; v[3][2]=z-rz+dz;
	u32* f=headf[nhead++]; f[0]=IX(b,b+1,b+2,b+3); f[1]=LG(16)|LG(32)<<8|TWO; f[2]=TEX_FLAGS; f[3]=(u32)head_pic; f[4]=(u32)headpal[fur]; f[5]=OPAQUE; f[6]=PRE0(32); f[7]=PRE1(16); }
static void seats_out(void) { int laugh=(now>192&&now<234)||now>552,eyes=now>474?cut((now-474)*273,0,4096):0; head_pic=eyes>2200?head2_src:eyes?head1_src:head_src;
	for (int i=0;i<(int)(sizeof seats/8);i++) { const s16* q=seats+i*4; int r=q[3]>>8,n=q[3]>>3&31; if (r>=CAT_ROWS) break; s32 d=q[2]-cz; if (cut(ab(q[0]-cx),0,30000)*225>d*160+W_(1.7f)*225) continue; s32 y=q[1]-(gs[n]>>17); if (laugh) y-=ab(isin((now*9612>>8)+n*133))*26>>12; head_at(2048,q[0],y,q[2],q[3]&7);
		}
	heads_flush(); head_pic=head_src; }
/* ---- BATTLE: the stage ---- */
static s32 deckp[5][11][3],frontp[2][11][3],ampp[28][6][3]; static u32 deckc[5][11],frontc[2][11]; static s8 ampside[28]; static const u16 *deckpal[2][40],*frontpal[10],*amppal; static u32 ampcol[3];
static void stage_in(void) { static int done; sun(BATTLE_L); if (done) return; done=1; for (int j=0;j<5;j++) for (int i=0;i<11;i++) { int x=i*3-15; deckp[j][i][0]=x*160; deckp[j][i][1]=0; deckp[j][i][2]=W_(2.6f)+j*W_(3.25f); int l=50-x*x*22/100; deckc[j][i]=halfc(litc(0xFFFFFF,l)); if (j<2) { frontp[j][i][0]=x*160; frontp[j][i][1]=j*W_(2.2f); frontp[j][i][2]=W_(2.6f); frontc[j][i]=halfc(litc(0xFFFFFF,22-j*8)); } }
	for (int j=0;j<4;j++) for (int i=0;i<10;i++) { u32 c=blend(blend(deckc[j][i],deckc[j][i+1],8),blend(deckc[j+1][i],deckc[j+1][i+1],8),8); deckpal[0][j*10+i]=tint_new(boards_RGB,c); deckpal[1][j*10+i]=(j*11+i)&1?tint_new(boards_RGB,c+0x0E0E0E):deckpal[0][j*10+i]; }
	for (int i=0;i<10;i++) frontpal[i]=tint_new(boards_RGB,blend(frontc[0][i],frontc[1][i+1],8)); amppal=tint_new(speaker_RGB,0x625064);
	{ u32 a=c15(0x20141E),b=c15(0x302030),c=c15(0x9C949C); ampcol[0]=a<<16|a; ampcol[1]=b<<16|b; ampcol[2]=c<<16|c; }
	int n=0; for (int e=0;e<2;e++) for (int i=0;i<4;i++) for (int j=0;j<3;j++,n++) { int g=e?1:-1; s32 x=g*(W_(10.4f)+j*W_(2.7f)),z=W_(9.8f)-j*W_(1.1f),y=-i*W_(3.3f); int a=g*51; s32 c=icos(a),s=isin(a); for (int k=0;k<6;k++) { s32 u=(k&1?1:-1)*W_(1.6f),w=k<4?-W_(1.02f):W_(1.02f); if (k>3) u=-g*W_(1.6f); s32* v=ampp[n][k]; v[0]=x+((c*u+s*w)>>12); v[2]=z+((-s*u+c*w)>>12); v[1]=y-((k<4?k&2:k&1)?0:W_(3.2f)); } ampside[n]=g; }
	for (int i=0;i<4;i++,n++) { static const s16 bx[4]={-W_(8.25f),-W_(4.95f),W_(4.95f),W_(8.25f)}; for (int k=0;k<6;k++) { s32* v=ampp[n][k]; v[0]=bx[i]+(k&1?W_(1.7f):-W_(1.7f)); v[2]=W_(13.4f); v[1]=k&2?0:-W_(3.4f); } ampside[n]=0; } }
static void stage(void) { fill(0x0C0A14); shade4(0,0,0,320,128,0x0A0406,0x260C22);
	surface(&deckp[0][0][0],deckpal[(shake>>10)&1],boards_src,16,16,11,5,60); surface(&frontp[0][0][0],frontpal,boards_src,16,16,11,2,30);
	static Pt pt[28*6]; world(&ampp[0][0][0],28*6,pt); for (int n=0;n<28;n++) { int g=ampside[n]; static u32 f[2][8]; u32* q=f[0]; q[0]=IX(0,1,3,2); q[1]=LG(16)|LG(16)<<8|TWO; q[2]=TEX_FLAGS|SOLID; q[3]=(u32)speaker_src; q[4]=(u32)amppal; q[5]=OPAQUE; q[6]=PRE0(16); q[7]=PRE1(16); if (g) rec(f[1],g>0?IX(0,4,5,2):IX(4,1,3,5),&ampcol[g>0?0:1]); emit_(&f[0][0],g?2:1,pt+n*6,8); }
	/* the frame above */ for (int e=0;e<2;e++) for (int i=0;i<6;i++) { s32 c[4][3]; for (int k=0;k<4;k++) { c[k][0]=(i+(k&1))*W_(5.36f)-W_(16.1f); c[k][1]=k&2?-W_(12.35f):-W_(13.85f); c[k][2]=W_(7)+e*W_(1.4f); } pane(c,13,e?0x181418:0x605860); }
	for (int e=0;e<4;e++) { s32 x=(e&2?W_(15.6f):-W_(15.6f))+(e&1)*W_(.9f); s32 a[3]={x,-W_(13.8f),W_(7)},b[3]={x,0,W_(7)}; line(a,b,W_(.08f),0x9C949C); } }
static void candles(void) { static const Look fa={LG(16)|LG(32)<<8,TEX_FLAGS,flame0_src,flame0_pal,OPAQUE,PRE0(32),PRE1(16)},fb={LG(16)|LG(32)<<8,TEX_FLAGS,flame1_src,flame1_pal,OPAQUE,PRE0(32),PRE1(16)}; for (int i=0;i<7;i++) for (int k=0;k<3;k++) { int h=56+((k*5+i)&3)*16; s32 x=(i-3)*640+k*56-72,z=W_(3.2f)+(k&1)*32; s32 a[3]={x+22,-h,z},b[3]={x+22,0,z}; line2(a,b,22,22,0,0x90C0D8,-6); facing(x+22,-h-34,z-2,30,48,(now>>3)+k+i&1?&fa:&fb,-2); } }
static void pit(void) { for (int r=0;r<PIT_ROWS;r++) for (int i=-10;i<=10;i++) { int k=(i+10)*13+r*29,n=k%24; s32 x=(i*2+(r&1))*136+((gs[n]>>8)*48>>12),z=-32-r*248,j=ab(isin((now*8738>>8)+n*113)),y=-240+((j*(88*(128+dice[(r&15)*64+((i+20)&63)])/256))>>12)-r*19; if (z-cz<480||cut(ab(x-cx),0,30000)*208>(z-cz)*160+40000) continue; head_at(3137,x,-y,z,k%5?0:(1+k%6)%7); } heads_flush(); }
/* ---- the inside of the mouth ---- */
static void bowl(void) { static s32 v[7][13][3],t[3][9][3]; static const u16 *vp[72],*tp[16]; static int done; if (!done) { done=1; u32 c[7][13],k[3][9]; for (int j=0;j<7;j++) for (int i=0;i<13;i++) { int a=(i-6)*62+256,b=(j-3)*70; s32 r=W_(10)+(i*7+j*5)%4*12; v[j][i][0]=((icos(a)*icos(b)>>12)*r)>>12; v[j][i][1]=-((isin(b)*r)>>12); v[j][i][2]=(((isin(a)*icos(b)>>12)*r)>>12)-160; c[j][i]=halfc(litc(0xFFFFFF,28+j*2-ab(i-6)*3/2)); } for (int j=0;j<3;j++) for (int i=0;i<9;i++) { int a=i*64; t[j][i][0]=-(icos(a)*W_(5.6f))>>12; t[j][i][1]=W_(7.6f)-((isin(a)*W_(3.5f))>>12); t[j][i][2]=-W_(3)+j*W_(5); k[j][i]=litc(0x7864A8,16+((isin(a)*20)>>12)); }
		for (int j=0;j<6;j++) for (int i=0;i<12;i++) vp[j*12+i]=tint_new(leather_RGB,blend(c[j][i],c[j+1][i+1],8)); for (int j=0;j<2;j++) for (int i=0;i<8;i++) tp[j*8+i]=tint_new(leather_RGB,blend(k[j][i],k[j+1][i+1],8)); }
	surface(&v[0][0][0],vp,leather_src,8,8,13,7,60); surface(&t[0][0][0],tp,leather_src,8,8,9,3,20); }
