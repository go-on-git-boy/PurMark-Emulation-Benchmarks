/* jag.h : how the Jaguar draws what scenes.h asks for. scenes.h and the sums behind it are the PlayStation version's (the Dreamcast staging in whole numbers);
   what stood there for the PlayStation's two chips is here for the Jaguar's graphics processor and blitter. The 68000 only says where things stand: every corner is turned,
   put into the picture and every triangle filled by the graphics processor (gpu.s) with a depth buffer, so nothing has to be sorted.
   Units, camera, matrices (4.12) and colors (0xBBGGRR) are those of the PlayStation version; colors become the console's own 16 bit ones at the last moment. */
/* the 68000's 16 by 16 multiply. Written out, or the compiler calls a slow 32 bit one when it knows that a number is small */
static inline __attribute__((always_inline)) s32 ms(s32 a,s32 b) { if (__builtin_constant_p(a)&&__builtin_constant_p(b)) return (s32)(s16)a*(s16)b; s16 b_=b; __asm__("muls.w %1,%0":"+d"(a):"dmi"(b_)); return a; }
static s32 ab(s32 a) { return a<0?-a:a; }
static int cut(int v,int a,int b) { return v<a?a:v>b?b:v; }
static int root(u32 v) { u32 r=0,b=1ul<<30; while (b>v) b>>=2; while (b) { if (v>=r+b) { v-=r+b; r=(r>>1)+b; } else r>>=1; b>>=2; } return r; }
static s32 isin(int a) { return sint[a&1023]; }
static s32 icos(int a) { return sint[(a&1023)+256]; }
typedef struct { s16 m[9],pad; s32 t[3]; } M;
static M cam; static s32 cx,cy,cz; static int zm,zx,zy; static const s32 farz=13000; static int fine_;
/* the 68000's own division: 32 by 16 bits, the answer has to fit 16 */
static inline s32 dv(s32 a,s16 b) { __asm__("divs.w %1,%0":"+d"(a):"dm"(b)); return (s16)a; }
static void focal(int h) { if (h==zm&&zx) return; zm=h; zx=160*256/h; zy=120*256/h; }
static void turn(M* m,int ax,int ay,int az) { if (!(ax|az)) { s16 c=isin(ay),d=icos(ay); m->m[0]=d; m->m[1]=0; m->m[2]=c; m->m[3]=0; m->m[4]=4096; m->m[5]=0; m->m[6]=-c; m->m[7]=0; m->m[8]=d; return; } s16 a=isin(ax),b=icos(ax),c=isin(ay),d=icos(ay),e=isin(az),f=icos(az);
	s16 ca=ms(c,a)>>12,da=ms(d,a)>>12; m->m[0]=(ms(d,f)+ms(ca,e))>>12; m->m[1]=(ms(ca,f)-ms(d,e))>>12; m->m[2]=ms(c,b)>>12; m->m[3]=ms(b,e)>>12; m->m[4]=ms(b,f)>>12; m->m[5]=-a; m->m[6]=(ms(da,e)-ms(c,f))>>12; m->m[7]=(ms(da,f)+ms(c,e))>>12; m->m[8]=ms(d,b)>>12; }
/* r = a * b, the turning part */
static void mmul(M* r,const M* a,const M* b) { s16 o[9]; const s16* p=a->m; for (int i=0;i<9;i+=3,p+=3) { o[i]=(ms(p[0],b->m[0])+ms(p[1],b->m[3])+ms(p[2],b->m[6]))>>12; o[i+1]=(ms(p[0],b->m[1])+ms(p[1],b->m[4])+ms(p[2],b->m[7]))>>12; o[i+2]=(ms(p[0],b->m[2])+ms(p[1],b->m[5])+ms(p[2],b->m[8]))>>12; } memcpy(r->m,o,18); }
static const M* last_m;
static void mvec_again(s32 x,s32 y,s32 z,s32* o) { const s16* p=last_m->m; o[0]=(ms(p[0],x)+ms(p[1],y)+ms(p[2],z))>>12; o[1]=(ms(p[3],x)+ms(p[4],y)+ms(p[5],z))>>12; o[2]=(ms(p[6],x)+ms(p[7],y)+ms(p[8],z))>>12; }
static void mvec(const M* a,s32 x,s32 y,s32 z,s32* o) { last_m=a; mvec_again(x,y,z,o); }
static void setrot(const M* a) { last_m=a; }
static void eye(void) { last_m=&cam; }
static void place(M* m,s32 x,s32 y,s32 z) { m->t[0]=x; m->t[1]=y; m->t[2]=z; }
static void eye_job(void);
static void look(s32 x,s32 y,s32 z,int yaw,int pitch,int roll) { M t; turn(&t,-pitch,yaw,roll); for (int i=0;i<3;i++) for (int j=0;j<3;j++) cam.m[i*3+j]=t.m[j*3+i]; cx=x; cy=y; cz=z; last_m=&cam; eye_job(); }
/* a place in the world as the eye sees it */
static __attribute__((noinline)) void seen_(s32 x,s32 y,s32 z,s32* o) { x-=cx; y-=cy; z-=cz; x=cut(x,-32000,32000); y=cut(y,-32000,32000); z=cut(z,-32000,32000); const s16* p=cam.m; s32 a,b;
	#define ROW_(i) __asm__ volatile("move.w (%1)+,%0\n\tmuls.w %3,%0\n\tmove.w (%1)+,%2\n\tmuls.w %4,%2\n\tadd.l %2,%0\n\tmove.w (%1)+,%2\n\tmuls.w %5,%2\n\tadd.l %2,%0\n\tasr.l #8,%0\n\tasr.l #4,%0":"=&d"(a),"+a"(p),"=&d"(b):"d"((s16)x),"d"((s16)y),"d"((s16)z)); o[i]=a;
	ROW_(0) ROW_(1) ROW_(2) }

/* ---- the color table and the light of a scene ---- */
extern const u16 cry_t[];
static inline u16 cry(u32 c) { return cry_t[(c>>9&0x7C00)|(c>>6&0x3E0)|(c>>3&31)]; } /* c: 0xBBGGRR */
typedef struct { u8 lo[3],hi[3]; s16 d[3]; } Sun; static const Sun FLIGHT_L={{107,66,102},{255,219,184},{1720,-2949,-2253}},RACE_L={{112,66,92},{255,230,199},{1720,-3113,-2048}},CROWD_L={{66,51,87},{255,242,209},{-1024,-3277,-2253}},BATTLE_L={{61,33,66},{255,219,199},{819,-3195,-2458}},INSIDE_L={{61,20,36},{255,209,184},{0,-1229,-3686}};
static u8 sl[64][3]; static const Sun* sun_; static void sun(const Sun s) { static Sun k; static int have; if (have&&!memcmp(&k,&s,sizeof k)) return; have=1; k=s; sun_=&k; for (int c=0;c<3;c++) { s32 v=(s32)s.lo[c]<<8,d=(((s32)s.hi[c]-s.lo[c])<<8)/63; for (int i=0;i<64;i++,v+=d) sl[i][c]=v>>8; } }
static u32 rgb(int r,int g,int b) { return (u32)cut(r,0,255)|(u32)cut(g,0,255)<<8|(u32)cut(b,0,255)<<16; }
static u32 litc(u32 c,int l) { l=cut(l,0,63); return (ms(c&255,sl[l][0])>>8)|(u32)(ms(c>>8&255,sl[l][1])>>8)<<8|(u32)(ms(c>>16&255,sl[l][2])>>8)<<16; }
static u32 blend(u32 a,u32 b,int t) { int r=(ms(a&255,16-t)+ms(b&255,t))>>4,g=(ms(a>>8&255,16-t)+ms(b>>8&255,t))>>4,bl=(ms(a>>16&255,16-t)+ms(b>>16&255,t))>>4; return r|(u32)g<<8|(u32)bl<<16; }
static inline u32 halfc(u32 c) { return c>>1&0x7F7F7F; }
/* what the PlayStation's textures did to a color (color * picture * 2), as three numbers of 128ths for each picture */
static u32 tex(u32 c,int r,int g,int b) { return rgb(ms(c&255,r)>>7,ms(c>>8&255,g)>>7,ms(c>>16&255,b)>>7); }
#define LEATHER(c) tex(c,226,131,143)
#define BRICK(c) tex(c,160,80,70)
#define BOARDS(c) tex(c,132,84,66)
#define FURT(c) tex(c,210,210,208)

/* ---- the list for the graphics processor. Two are made in turn: one is drawn while the next one is made. Corners that change and their triangles lie at the end of the same memory ---- */
#define ARENA 60000
static u32 arena[2][ARENA] __attribute__((aligned(8))); static u32 *jp,*jtop,*jstart; static int ab_; static u32 fb; static u32 njob,ntri,overflow;
static void* alloc_(int longs) { if (jtop-longs<=jp+64) { overflow++; return 0; } jtop-=longs; return jtop; }
#define HOW_BOTH 1ul
#define HOW_HALF (1ul<<8)
#define HOW_QUARTER (3ul<<8)
#define HOW_ADD (2ul<<8)
/* job 2 is a row of things given by their places in the world (gpu.s turns them itself); any other job ends it */
static int popen_;
static inline void prim_end(void) { if (popen_) { *jp++=0; popen_=0; } }
static void mesh_job(const V3* v,int nv,const u32* f,int nf,const s16* m,const s32* t,u32 how,int bias,u16 color) { prim_end(); if (jp+24>=jtop||!nf) { if (nf) overflow++; return; } u32* j=jp; *j++=1; *j++=nv; *j++=nf; *j++=(u32)v; *j++=(u32)f; for (int i=0;i<9;i++) *j++=m[i]; *j++=t[0]; *j++=t[1]; *j++=t[2]; *j++=(u32)zm<<13; *j++=how; *j++=bias; *j++=color; jp=j; njob++; ntri+=nf; }
static const s16 ONE[9]={4096,0,0,0,4096,0,0,0,4096}; static const s32 ZERO[3];
/* a mesh whose corners stand in the world */
static void world_job(const V3* v,int nv,const u32* f,int nf,u32 how,int bias) { s32 t[3]; seen_(0,0,0,t); mesh_job(v,nv,f,nf,cam.m,t,how,bias,0); }
static inline void face_(u32* f,int a,int b,int c,u32 ca,u32 cb,u32 cc) { u16 x=cry(ca); f[0]=(u32)a<<24|(u32)b<<16|(u32)c<<8|(x&255); f[1]=(u32)(x&0xFF00)<<16|(u32)(cry(cb)&255)<<16|(u32)(cry(cc)&255)<<8; }
/* one color all over */
static inline void flat_(u32* f,int a,int b,int c,u16 x) { u32 l=x&255; f[0]=(u32)a<<24|(u32)b<<16|(u32)c<<8|l; f[1]=(u32)(x&0xFF00)<<16|l<<16|l<<8; }
/* the same from colors that are the console's own already */
static inline void face3_(u32* f,int a,int b,int c,u16 x,u16 y,u16 z) { f[0]=(u32)a<<24|(u32)b<<16|(u32)c<<8|(x&255); f[1]=(u32)(x&0xFF00)<<16|(u32)(y&255)<<16|(u32)(z&255)<<8; }
/* a quad in the order of the PlayStation (two of one side, then two of the other) */
static inline void quad_(u32* f,int a,int b,int c,int d,u16 x) { flat_(f,a,b,c,x); flat_(f+2,c,b,d,x); }
/* the corners of a round, a diamond and a flame, in 64ths of half the width and height: x << 16 | y */
static const u32 corners_[17]={0,0x00400000,0x002D002D,0x00000040,0xFFD3002D,0xFFC00000,0xFFD3FFD3,0x0000FFC0,0x002DFFD3, 0xFFC00000,0x0000FFC0,0x00000040,0x00400000, 0x0000FFC0,0xFFC00010,0x00400010,0x00000040};
static void eye_job(void) { prim_end(); if (jp+20>=jtop) return; *jp++=3; for (int i=0;i<9;i++) *jp++=cam.m[i]; *jp++=cx; *jp++=cy; *jp++=cz; *jp++=(u32)zm<<13; *jp++=zm<<1; *jp++=(u32)corners_; }
/* ---- loose pieces in the eye's own space: they are gathered and go out together ---- */
#define DN 64
#define DVS 5000
static V3 dv_[2][DVS]; static u32 df_[2][DVS*3]; static V3 *dvr,*dvend; static u32 *dfr,*dfend; static int dnv,dnf; static u32 dhow; static int dbias;
static void dyn_flush(void) { if (dnf) { mesh_job(dvr,dnv,dfr,dnf,ONE,ZERO,dhow,dbias,0); dvr+=dnv; dfr+=dnf*2; } dnf=dnv=0; }
static inline __attribute__((always_inline)) V3* dyn(int nv,int nf,u32 how,int bias,u32** f) { if (dnv&&(how!=dhow||bias!=dbias||dnv+nv>DN||dnf+nf>DN)) dyn_flush(); if (dvr>=dvend||dfr>=dfend) { overflow++; return 0; } dhow=how; dbias=bias; V3* v=dvr+dnv; *f=dfr+dnf*2; dnf+=nf; dnv+=nv; return v; }
static inline s16 s16_(s32 a) { if (__builtin_expect(a!=(s16)a,0)) return a<0?-32000:32000; return a; }
/* one record of the row, longs long */
static inline __attribute__((always_inline)) u32* rec_(int longs) { if (dnf) dyn_flush(); if (jp+longs+3>=jtop) { overflow++; return 0; } if (!popen_) { *jp++=2; popen_=1; } u32* r=jp; jp+=longs; return r; }
#define HEAD_(kind,how,bias) ((u32)(kind)<<28|(u32)((bias)+512)<<16|(how))
/* a round that looks at the eye: w, h half of the size, mid and rim its colors, far_ further away by so much */
static void round_(s32 x,s32 y,s32 z,int w,int h,u16 mid,u16 rim,u32 how,int bias,int far_) { if (w<1) return; u32* r=rec_(7); if (!r) return; *r++=HEAD_(2,how|HOW_BOTH,bias); *r++=x; *r++=y; *r++=z; *r++=(u32)w<<16|(u16)h; *r++=(u32)mid<<16|rim; *r=far_; }
/* a line between two places of the world, half widths ra and rb */
static void line2(const s32* a,const s32* b,int ra,int rb,u16 c0,u16 c1,u32 how,int bias) { u32* r=rec_(9); if (!r) return; *r++=HEAD_(1,how|HOW_BOTH,bias); *r++=a[0]; *r++=a[1]; *r++=a[2]; *r++=b[0]; *r++=b[1]; *r++=b[2]; *r++=(u32)ra<<16|(u16)rb; *r=(u32)c0<<16|c1; }
/* a matrix for the things that follow, and one of them: at x y z */
static void shared_(int k) { u32* r=rec_(10); if (!r) return; *r++=HEAD_(5,0,0); for (int i=0;i<9;i++) *r++=(i&3)?0:k; }
static inline void thing_at(s32 x,s32 y,s32 z,const V3* v,int nv,const u32* f,int nf) { u32* r=rec_(7); if (!r) return; *r++=HEAD_(6,HOW_BOTH,0); *r++=x; *r++=y; *r++=z; *r++=(u32)v; *r++=(u32)f; *r=(u32)nv<<16|nf; }
static inline u32* thing_own(s32 x,s32 y,s32 z,const V3* v,int nv,const u32* f,int nf,u32 how) { u32* r=rec_(16); if (!r) return 0; *r++=HEAD_(7,how,0); *r++=x; *r++=y; *r++=z; *r++=(u32)v; *r++=(u32)f; *r++=(u32)nv<<16|nf; return r; }
static inline void vset(V3* v,s32 x,s32 y,s32 z) { v->x=s16_(x); v->y=s16_(y); v->z=s16_(z); v->pad=0; }
/* four places in the eye's space, PlayStation order */
static void vquad(const s32 (*p)[3],u32 color,u32 how,int bias) { if (p[0][2]<200&&p[1][2]<200&&p[2][2]<200&&p[3][2]<200) return; u32* f; V3* v=dyn(4,2,how,bias,&f); if (!v) return; int o=dnv-4; for (int i=0;i<4;i++) vset(v+i,p[i][0],p[i][1],p[i][2]); quad_(f,o,o+1,o+2,o+3,cry(color)); }
static void vshade(const s32 (*p)[3],const u32* c,u32 how,int bias) { u32* f; V3* v=dyn(4,2,how,bias,&f); if (!v) return; int o=dnv-4; for (int i=0;i<4;i++) vset(v+i,p[i][0],p[i][1],p[i][2]); face_(f,o,o+1,o+2,c[0],c[1],c[2]); face_(f+2,o+2,o+1,o+3,c[2],c[1],c[3]); }
/* a flat picture that looks at the eye: 8 corners round a middle. w, h: half of the size. rim: the color at the edge */
static void disc(const s32* c,int w,int h,u32 mid,u32 rim,u32 how,int bias) { static const s8 k[8][2]={{64,0},{45,45},{0,64},{-45,45},{-64,0},{-45,-45},{0,-64},{45,-45}}; if (c[2]<220||w<1) return; if (ab(c[0])>c[2]*2+w||ab(c[1])>c[2]*2+h) return; u32* f; V3* v=dyn(9,8,how|HOW_BOTH,bias,&f); if (!v) return; int o=dnv-9; vset(v,c[0],c[1],c[2]); for (int i=0;i<8;i++) vset(v+1+i,c[0]+(ms(k[i][0],w)>>6),c[1]+(ms(k[i][1],h)>>6),c[2]); for (int i=0;i<8;i++) face_(f+i*2,o,o+1+i,o+1+((i+1)&7),mid,rim,rim); }
static void diamond(const s32* c,int w,int h,u32 color,u32 how,int bias) { if (c[2]<220) return; u32* f; V3* v=dyn(4,2,how|HOW_BOTH,bias,&f); if (!v) return; int o=dnv-4; vset(v,c[0]-w,c[1],c[2]); vset(v+1,c[0],c[1]-h,c[2]); vset(v+2,c[0],c[1]+h,c[2]); vset(v+3,c[0]+w,c[1],c[2]); quad_(f,o,o+1,o+2,o+3,cry(color)); }
/* the smallest half width that still is a line in the picture */
static inline int thin(s32 z) { return dv(z,zm<<1)+1; }
/* a line between two places of the eye's space, half widths ra and rb */
static void vline(const s32* a,const s32* b,int ra,int rb,u32 c0,u32 c1,u32 how,int bias) { if (a[2]<250||b[2]<250) return; s32 dx=b[0]-a[0],dy=b[1]-a[1]; s32 u=ab(dx),w=ab(dy),l=u>w?u+(w>>1):w+(u>>1); if (!l) return; while (l>255) { l>>=1; dx>>=1; dy>>=1; } int nx=dv(-dy<<8,l),ny=dv(dx<<8,l); ra=cut(ra,thin(a[2]),4000); rb=cut(rb,thin(b[2]),4000);
	u32* f; V3* v=dyn(4,2,how|HOW_BOTH,bias,&f); if (!v) return; int o=dnv-4; { s32 px=ms(nx,ra)>>8,py=ms(ny,ra)>>8,qx=ms(nx,rb)>>8,qy=ms(ny,rb)>>8;
	vset(v,a[0]+px,a[1]+py,a[2]); vset(v+1,b[0]+qx,b[1]+qy,b[2]); vset(v+2,a[0]-px,a[1]-py,a[2]); vset(v+3,b[0]-qx,b[1]-qy,b[2]); }
	if (c0==c1) quad_(f,o,o+1,o+2,o+3,cry(c0)); else { u16 x=cry(c0),y=cry(c1); face3_(f,o,o+1,o+2,x,y,x); face3_(f+2,o+2,o+1,o+3,x,y,y); } }
static void line(const s32* a,const s32* b,int thick,u32 c) { u16 x=cry(c); line2(a,b,thick,thick,x,x,0,0); }
static void wire(const s32* a,const s32* b,u32 c) { line(a,b,1,c); }
static void ribbon(const s32* a,const s32* b,int thick,u32 c,int half_) { (void)half_; line(a,b,thick,c); }
static void curve(const s32* a,const s32* b,const s32* c,u32 k) { s32 p[3],q[3]; for (int i=0;i<=4;i++) { int t=i<<10,u=4096-t; int A_=ms(u,u)>>12,B_=ms(u,t)>>11,C_=ms(t,t)>>12; for (int j=0;j<3;j++) q[j]=(ms(a[j],A_)+ms(b[j],B_)+ms(c[j],C_))>>12; if (i) line(p,q,1,k); memcpy(p,q,sizeof p); } }
/* white light is added to the picture; colored beams keep their color as a quarter of the pixels */
static void ray(const s32* a,const s32* b,int ra,int rb,u32 c0,u32 c1) { int r=c0&255,g=c0>>8&255,bl_=c0>>16&255,hi=r>g?r:g,lo=r<g?r:g; if (bl_>hi) hi=bl_; if (bl_<lo) lo=bl_; u32 how=hi-lo<32?HOW_ADD:HOW_QUARTER; c0=rgb((c0&255)*3,(c0>>8&255)*3,(c0>>16&255)*3); c1=rgb((c1&255)*3,(c1>>8&255)*3,(c1>>16&255)*3); line2(a,b,ra,rb,cry(c0),cry(c1),how,0); }
static void dark_disc(s32 x,s32 y,s32 z,int w) { round_(x,-y,z,w,(w>>2)+2,cry(0),cry(0),HOW_HALF,40,0); }
static void shadow_on(s32 x,s32 y,s32 z,int w,int h) { u16 c=cry(0x100408); round_(x,y,z,w,h,c,c,HOW_HALF,0,30); }
/* smoke and the like: a round that is added to the picture. The flame: two triangles from the red tip to the yellow foot */
static u32 flamef[4];
static void flame_in(void) { face_(flamef,0,1,2,0x1840D8,0x1888FF,0x1888FF); face_(flamef+2,2,1,3,0x1888FF,0x1888FF,0x80F0FF); }
static void card(s32 x,s32 y,s32 z,int w,int h,int cell,u32 c,int flip_,int near_) { (void)flip_;
	if (cell==16||cell==20) { u32* r=rec_(6); if (!r) return; *r++=HEAD_(4,HOW_BOTH,near_); *r++=x; *r++=y; *r++=z; *r++=(u32)w<<16|(u16)h; *r=(u32)flamef; return; }
	round_(x,y,z,w,h,cry(rgb((c&255)*5,(c>>8&255)*5,(c>>16&255)*5)),cry(rgb((c&255)*3,(c>>8&255)*3,(c>>16&255)*3)),HOW_ADD,near_,0); }
static void cloud(s32 x,s32 y,s32 z,int w,int h,u32 c) { card(x,y,z,w,h,11,c,0,0); }
static void flame(s32 x,s32 z,int w,int h,int f,u32 c) { card(x,-h/2,z,w,h/2,f&2?16:20,c,f&1,0); }
/* glows and sparks. size: half of it, in the world. c as on the PlayStation, where 0x808080 is white */
static void sprite(s32 x,s32 y,s32 z,int size,int cell,u32 c,int abr) { (void)cell; (void)abr; int r=c&255,g=c>>8&255,b=c>>16&255;
	if (size>=V80(2)) { round_(x,y,z,size*3/4,size*3/4,cry(rgb(r*2,g*2,b*2)),cry(rgb(r,g,b)),HOW_QUARTER,-60,0); return; } u16 k=cry(rgb(r*2,g*2,b*2));
	if (size>=V80(.5f)) { round_(x,y,z,size/2,size/2,k,cry(rgb(r,g,b)),0,0,0); return; } u32* q=rec_(6); if (!q) return; int s=size>>1; *q++=HEAD_(3,HOW_BOTH,0); *q++=x; *q++=y; *q++=z; *q++=(u32)s<<16|s; *q=k; }
/* a tile of four corners of the world: the finish line's eight fields by three, and the truss with its zigzag */
static void pane(s32 (*c)[3],int cell,u32 k) { s32 q[4][3]; for (int i=0;i<4;i++) seen_(c[i][0],c[i][1],c[i][2],q[i]); if (q[0][2]<250||q[1][2]<250||q[2][2]<250||q[3][2]<250) return;
	static const s16 F8[9]={0,512,1024,1536,2048,2560,3072,3584,4096},F12[13]={0,341,683,1024,1365,1707,2048,2389,2731,3072,3413,3755,4096},V6[7]={0,683,1365,2048,2731,3413,4096};
	#define AT_(o,fu,v) for (int i_=0;i_<3;i_++) { s32 t_=q[0][i_]+(ms(q[1][i_]-q[0][i_],fu)>>12),b_=q[2][i_]+(ms(q[3][i_]-q[2][i_],fu)>>12); o[i_]=t_+(ms(b_-t_,V6[v])>>12); }
	if (cell==12) { static u16 sq[2]; if (!sq[0]) { sq[0]=cry(0x20141C); sq[1]=cry(0xC8E4F0); } s32 g_[4][9][3]; for (int j=0;j<4;j++) for (int i=0;i<9;i++) AT_(g_[j][i],F8[i],j*2)
		u32* f; V3* v=0; for (int j=0;j<3;j++) for (int i=0;i<8;i++) { int light=((i+j)&1)&&!(j==1&&i>=1&&i<7); v=dyn(4,2,HOW_BOTH,0,&f); if (!v) return; int o=dnv-4; vset(v,g_[j][i][0],g_[j][i][1],g_[j][i][2]); vset(v+1,g_[j][i+1][0],g_[j][i+1][1],g_[j][i+1][2]); vset(v+2,g_[j+1][i][0],g_[j+1][i][1],g_[j+1][i][2]); vset(v+3,g_[j+1][i+1][0],g_[j+1][i+1][1],g_[j+1][i+1][2]); quad_(f,o,o+1,o+2,o+3,sq[light]); } return; }
	u32 col=tex(k,170,166,180); for (int e=0;e<2;e++) { s32 a[3],b[3]; AT_(a,0,e?6:0) AT_(b,4096,e?6:0) vline(a,b,8,8,col,col,0,0); } for (int i=0;i<6;i++) { s32 a[3],b[3],d[3]; AT_(a,F12[i*2],0) AT_(b,F12[i*2+1],6) AT_(d,F12[i*2+2],0) vline(a,b,6,6,col,col,0,0); vline(b,d,6,6,col,col,0,0); }
	#undef AT_
}

static void dark(s32 x,s32 y,s32 z,int w,int d) { s32 p[4][3]; for (int k=0;k<4;k++) { seen_(x+(k&1?w:-w)+w/4,y,z+(k&2?-d:d),p[k]); if (p[k][2]<250) return; } vquad((const s32(*)[3])p,0,HOW_HALF|HOW_BOTH,30); }

/* ---- a board with the tired eye on it. It blinks and looks round as the film of the PlayStation version does (16 pictures, 30 a second) ---- */
static void screen(s32 x,s32 y,s32 z,int w,int a,int frame) { s32 c=icos(a)*w>>12,s=-isin(a)*w>>12; s32 o[3],ex[3],ey[3],t[3]; seen_(x,y,z,o); if (o[2]<400) return; seen_(x+c,y,z+s,t); for (int i=0;i<3;i++) ex[i]=t[i]-o[i]; seen_(x,y+w,z,t); for (int i=0;i<3;i++) ey[i]=t[i]-o[i]; if (ab(o[0])>o[2]*2+w*2) return;
	static u16 K[6]; if (!K[0]) { static const u32 k_[6]={0xB8D4F0,0x8894D0,0x709E4F,0x080406,0xFFFFFF,0x2C3C1C}; for (int i=0;i<6;i++) K[i]=cry(k_[i]); }
	static const signed char LOOK[16]={0,3,7,11,14,16,16,15,12,8,3,-3,-9,-12,-9,-4}; int f=(now>>2)&15,lid=f==14?29:f==15?32:64; int lx=LOOK[f];
	#define PT_(p,u,v) for (int i_=0;i_<3;i_++) p[i_]=o[i_]+((ms(ex[i_],u)+ms(ey[i_],v))>>6);
	{ s32 p[4][3]; PT_(p[0],-64,-64) PT_(p[1],64,-64) PT_(p[2],-64,64) PT_(p[3],64,64) u32 k[4]={0x6E62C8,0x6E62C8,0x9080F4,0x9080F4}; vshade((const s32(*)[3])p,k,HOW_BOTH,0); if (frame) { PT_(p[0],-68,-68) PT_(p[1],68,-68) PT_(p[2],-68,68) PT_(p[3],68,68) for (int i=0;i<4;i++) p[i][2]+=w>>3; vquad((const s32(*)[3])p,0x18081A,HOW_BOTH,0); } }
	{ static const signed char E[8][2]={{-60,0},{-36,-30},{0,-40},{36,-30},{60,0},{36,30},{0,40},{-36,30}}; s32 p[9][3]; u32* fc; V3* v=dyn(9,8,HOW_BOTH,8,&fc); if (!v) return; int n=dnv-9; PT_(p[0],0,0) vset(v,p[0][0],p[0][1],p[0][2]); for (int i=0;i<8;i++) { PT_(p[1+i],E[i][0],E[i][1]*lid>>6) vset(v+1+i,p[1+i][0],p[1+i][1],p[1+i][2]); } for (int i=0;i<8;i++) face3_(fc+i*2,n,n+1+i,n+1+((i+1)&7),K[0],K[1],K[1]); }
	static const signed char R[8][2]={{64,0},{45,45},{0,64},{-45,45},{-64,0},{-45,-45},{0,-64},{45,-45}};
	for (int q=0;q<3;q++) { int rr=q==0?27:q==1?14:4,ou=q==2?lx+9:lx,ov=q==2?-10:-4; u32* fc; V3* v=dyn(9,8,HOW_BOTH,16+q*8,&fc); if (!v) return; int n=dnv-9; s32 p[3]; int hh=ov*lid>>6; PT_(p,ou,hh) vset(v,p[0],p[1],p[2]); for (int i=0;i<8;i++) { int vv=ov+(R[i][1]*rr>>6); PT_(p,ou+(R[i][0]*rr>>6),vv*lid>>6) vset(v+1+i,p[0],p[1],p[2]); } u16 col=K[2+q],edge=q==0?K[5]:col; for (int i=0;i<8;i++) face3_(fc+i*2,n,n+1+i,n+1+((i+1)&7),col,edge,edge); }
	#undef PT_
}

/* ---- things: the matrix of the thing into the eye's space, then every part goes to the graphics processor as it lies in the cartridge ---- */
static void thing(const Thing* t,const M* r,int k) { int sh=t->sh-fine_; s32 x=r->t[0]-cx,y=r->t[1]-cy,z=r->t[2]-cz; s32 reach=(ms(t->reach,k>>2)>>10)<<fine_; if (x>15000||x<-15000||z>15000||z<-15000) return;
	s32 o[3]; seen_(r->t[0],r->t[1],r->t[2],o); s32 d=o[2],qx=ab(o[0]),qy=ab(o[1]); s32 dr=cut(d+reach,0,32000); if (d+reach<200||d-reach>farz||qx>(ms(dr,zx)>>8)+reach||qy>(ms(dr,zy)>>8)+reach) return;
	M w; if (sh) { M s; for (int i=0;i<9;i++) s.m[i]=sh>0?r->m[i]>>sh:r->m[i]<<-sh; mmul(&w,&cam,&s); } else mmul(&w,&cam,r); for (int i=0;i<t->n;i++) { const Part* p=&t->p[i]; mesh_job(p->v,p->nv,p->f,p->nt,w.m,o,0,0,0); } }

/* ---- what lies behind everything, and the words and bars in front of it ---- */
static struct { u32 fill,top,bot; int high,sky,at,low; } back_;
static void fill(u32 c) { back_.fill=c; }
static void shade4(int z,int x,int y,int w,int h,u32 a,u32 b) { (void)z; (void)x; (void)y; (void)w; back_.top=a; back_.bot=b; back_.high=h; }
static void sky(int n,int at,int low) { back_.sky=n+1; back_.at=at&255; back_.low=low; }
static struct { s16 x,y,step; u16 c; char t[40]; } word_[40]; static int nword,logo_x,logo_y;
static void words(int x,int y,int step_,u32 c,const char* t,int middle) { if (nword>=40) return; int n=0; while (t[n]) n++; if (middle) x-=n*step_>>1; word_[nword].x=x; word_[nword].y=y; word_[nword].step=step_; word_[nword].c=cry(c==GREY?0x908890:c); if (n>39) n=39; memcpy(word_[nword].t,t,n); word_[nword].t[n]=0; nword++; }
static void name(int x,int y) { logo_x=x; logo_y=y; }
#define mode(a,b) ((void)0)
static void hud(void) { }

/* ---- a bent tube from a over b to c with n sides, as the PlayStation makes it; its corners stand in the world ---- */
static int pipe_near;
static void pipe(const s32* a,const s32* b,const s32* c,int ra,int rb,int rc,int rings,int n,u32 col,int cell) { s32 o[3]; seen_(b[0],b[1],b[2],o); s32 big=ra+rb+ab(c[1]-a[1])+ab(c[0]-a[0]); if (o[2]+big<200||o[2]>farz||ab(o[0])>o[2]*2+big||ab(o[1])>o[2]*2+big) return;
	V3* v=alloc_((rings+1)*n*2); u32* f=alloc_(rings*n*4); if (!v||!f) return; static struct { u32 col; int cell; const Sun* s; u16 c[16]; } rc_[10]; static int rn; u16* ramp=0; for (int i=0;i<10;i++) if (rc_[i].s==sun_&&rc_[i].col==col&&rc_[i].cell==cell) { ramp=rc_[i].c; break; }
	if (!ramp) { int m=rn++%10; rc_[m].s=sun_; rc_[m].col=col; rc_[m].cell=cell; ramp=rc_[m].c; for (int i=0;i<16;i++) { u32 q=litc(col,i*4+2); ramp[i]=cry(cell<0?q:FURT(halfc(q))); } } u8 lum[2][12]; const s16* L=sun_->d; int nf=0; s16 ring[12][2]; for (int k=0;k<n;k++) { ring[k][0]=icos(k*1024/n); ring[k][1]=isin(k*1024/n); }
	for (int i=0;i<=rings;i++) { int t=i*4096/rings,u=4096-t,A_=ms(u,u)>>12,B_=ms(u,t)>>11,C_=ms(t,t)>>12; s32 d[3],p[3]; for (int k=0;k<3;k++) { p[k]=(ms(a[k],A_)+ms(b[k],B_)+ms(c[k],C_))>>12; d[k]=(ms(b[k]-a[k],u)+ms(c[k]-b[k],t))>>12; }
		while (ab(d[0])>16000||ab(d[1])>16000||ab(d[2])>16000) { d[0]>>=1; d[1]>>=1; d[2]>>=1; }
		int l=root(ms(d[0],d[0])+ms(d[1],d[1])+ms(d[2],d[2])); if (!l) l=1; for (int k=0;k<3;k++) d[k]=dv(d[k]<<12,l>32767?32767:l); s32 w[3]={4096-(ms(d[0],d[0])>>12),-(ms(d[0],d[1])>>12),-(ms(d[0],d[2])>>12)}; l=root(ms(w[0],w[0])+ms(w[1],w[1])+ms(w[2],w[2])); if (!l) l=1; for (int k=0;k<3;k++) w[k]=dv(w[k]<<12,l); s32 x[3]={(ms(d[1],w[2])-ms(d[2],w[1]))>>12,(ms(d[2],w[0])-ms(d[0],w[2]))>>12,(ms(d[0],w[1])-ms(d[1],w[0]))>>12};
		int R=t<2048?ra+((ms(rb-ra,t))>>11):rb+((ms(rc-rb,t-2048))>>11); int lw=(ms(w[0],L[0])+ms(w[1],L[1])+ms(w[2],L[2]))>>12,lx=(ms(x[0],L[0])+ms(x[1],L[1])+ms(x[2],L[2]))>>12;
		for (int k=0;k<n;k++) { s32 co=ring[k][0],si=ring[k][1]; s32 q[3]; for (int j=0;j<3;j++) q[j]=p[j]+(ms((ms(w[j],co)+ms(x[j],si))>>12,R)>>12); vset(v+i*n+k,q[0],q[1],q[2]); int y=24+((((ms(co,lw)+ms(si,lx))>>12)*36)>>8); lum[i&1][k]=cut(y>>2,0,15); }
		if (i) for (int k=0;k<n;k++) { int e=(k+1)%n,A=(i-1)*n+k,B=(i-1)*n+e,C=i*n+k,D=i*n+e; face3_(f+nf*2,A,B,C,ramp[lum[~i&1][k]],ramp[lum[~i&1][e]],ramp[lum[i&1][k]]); nf++; face3_(f+nf*2,C,B,D,ramp[lum[i&1][k]],ramp[lum[~i&1][e]],ramp[lum[i&1][e]]); nf++; } }
	world_job(v,(rings+1)*n,f,nf,0,pipe_near); }

/* ---- FLIGHT: the land. Squares get larger with the distance, 5 by 4 steps of the Dreamcast version near the eye, 20 by 16 far away ---- */
static V3 lp[3][50][15] __attribute__((aligned(4))); static u8 ll[3][50][16]; static u16 landc[16][32]; static u32 boxc[16][4];
static void speakers_in(void);
static void land_in(void) { for (int l=0;l<3;l++) for (int j=0;j<(l?26:50);j++) { int r=(j<<(l+2))-20; s32 q[3][3]; for (int k=0;k<3;k++) { int w=r+k*4-4; q[k][0]=icos(w*3329>>8); q[k][1]=icos(w*5427>>8); q[k][2]=isin(w*5427>>8); } for (int i=0;i<15;i++) { int x=(i-7)*(5<<l); s32 p[3][3]; for (int k=0;k<3;k++) { int y=x+k*5-5; p[k][0]=ms(isin((y*14995>>10)+163),3328)>>12; p[k][1]=ms(isin(y*35021>>10),1536)>>12; p[k][2]=ms(icos(y*35021>>10),1536)>>12; }
		#define H_(a,b) ((ms(p[a][0],q[b][0])+ms(p[a][1],q[b][1])+ms(p[a][2],q[b][2]))>>16)
		V3* v=&lp[l][j][i]; v->x=x*80; v->y=-H_(1,1); v->z=r*80; ll[l][j][i]=cut(19+((ms(H_(0,1)-H_(2,1),28)+ms(H_(1,2)-H_(1,0),35))>>10),0,31); } }
	sun(FLIGHT_L); for (int f=0;f<16;f++) { for (int i=0;i<32;i++) landc[f][i]=cry(LEATHER(blend(halfc(litc(0xFFFFFF,i*2)),0x4D6C6F,f))); static const u8 e[4]={43,9,38,49}; for (int k=0;k<4;k++) boxc[f][k]=k?blend(litc(0x3C2C3C,e[k]),0x5870C8,f):f<6?blend(halfc(litc(0xFFFFFF,e[0])),0x4D6C6F,f):blend(litc(0x3C2C3C,e[0]),0x5870C8,f); }
	speakers_in(); }

static void land(void) { static const s16 from[4]={6,28,70,154}; int z0=cz/80; for (int l=0;l<3;l++) { int k=l+2,r=(z0+from[l]+20)>>k,e=((z0+from[l+1]+20)>>k)+1; if (e>(l?25:49)) e=l?25:49; if (r<0) r=0; for (;r<e;r++) { const V3* v=lp[l][r]; const u16 *cn=landc[cut((s32)(v[0].z-cz-3200)*16/10400,0,15)],*cf=landc[cut((s32)(v[15].z-cz-3200)*16/10400,0,15)]; const u8 *lb=ll[l][r],*la=ll[l][r+1];
		s32 t[3]; seen_(0,v[0].y,v[0].z,t); if (t[2]<-700) continue; u32* f=alloc_(28*2*2); if (!f) return; u32* o=f; for (int i=0;i<14;i++,o+=4) { if (l) { quad_(o,15+i,16+i,i,i+1,cf[(la[i]+lb[i+1])>>1]); } else { face3_(o,15+i,16+i,i,cf[la[i]],cf[la[i+1]],cn[lb[i]]); face3_(o+2,i,16+i,i+1,cn[lb[i]],cf[la[i+1]],cn[lb[i+1]]); } } world_job(v,30,f,28,0,-10-l*6); } } }
/* the loudspeakers: boxes that breathe. There is one box with its two cones (size 1024), and a matrix for each place gives it its size, turn, slant and height */
static V3 spk[22] __attribute__((aligned(4))); static u32 spkf[16][40];
static void speakers_in(void) { static const signed char R[6][2]={{64,0},{32,55},{-32,55},{-64,0},{-32,-55},{32,-55}};
	for (int e=0;e<8;e++) { spk[e].x=e&1?1024:-1024; spk[e].z=e&4?1024:-1024; spk[e].y=e&2?0:-1024; }
	for (int q=0;q<2;q++) { int at=q?18:45,rad=q?22:38; V3* v=spk+8+q*7; v->x=0; v->y=-16*at; v->z=-1072; for (int e=0;e<6;e++) { v[1+e].x=ms(R[e][0],rad)>>2; v[1+e].y=-16*at+(ms(R[e][1],rad*6/10)>>6)*8; v[1+e].z=-1072; } }
	for (int fg=0;fg<16;fg++) { const u32* c=boxc[fg]; u32* f=spkf[fg]; u32 front=fg<6?tex(c[0],120,112,130):c[0]; quad_(f,0,1,2,3,cry(front)); quad_(f+4,4,0,6,2,cry(c[1])); quad_(f+8,1,5,3,7,cry(c[2])); quad_(f+12,4,5,0,1,cry(c[3]));
		u16 mid=cry(tex(c[0],70,60,80)),rim=cry(tex(c[0],190,180,200)); for (int q=0;q<2;q++) { int nv=8+q*7; for (int e=0;e<6;e++) face3_(f+16+(q*6+e)*2,nv,nv+1+e,nv+1+(e+1)%6,mid,rim,rim); } } }
static void boxes_out(void) { int base=(cz+1360)/480; for (int k=base;k<base+SPEAKER_ROWS&&k<23;k++) { const s16* b=boxes+k*13*8; for (int i=0;i<13;i++,b+=8) { s32 d=b[1]-cz,z=d-1360,x=b[0]; if (x<480&&x>-480&&z<1760) continue; if (d<200||ms(cut(ab(x-cx),0,30000),185)>ms(d+b[3],160)+ms(b[3],200)) continue;
	int S=b[3],w=isin((s16)(now*2621>>8)+b[4]),h=ms(S,b[6]+(ms(w,205)>>12))>>12,bow=z<1120&&x<1120&&x>-1120?dv(ms(1120-z,43),100):0; s16 sn=isin(b[5]),cs=icos(b[5]); int fg=d<3850?0:dv(ms(d-3200,16),10400); if (fg>15) fg=15;
	/* the box's own matrix, columns: across, up, deep */ s16 ax=ms(cs,S)>>11,az=ms(-sn,S)>>11,bx=dv(ms(sn,S),3200),bz=dv(ms(cs,S),3200),sk=ms(b[7],S)>>11,hh=h<<2;
	int cones=fg<9?d<2300?2:1:0; u32* q=thing_own(x,b[2]+bow,b[1],spk,8+cones*7,spkf[fg],8+cones*6,0); if (!q) return; q[0]=ax; q[1]=0; q[2]=bx; q[3]=-sk; q[4]=hh; q[5]=0; q[6]=az; q[7]=0; q[8]=bz; } } }

/* ---- RACE: the road of tongue, nine points across, rows that stand still in the world, further apart far away ---- */
static s32 bendx(s32 z); static s32 bendy(s32 z); static u16 roadc[16][2]; static u32 jawc[16][8];
static void road(void) { static const s16 ux[9]={-600,-400,-200,-100,0,100,200,400,600},uy[9]={-25,-65,-88,-94,-36,-94,-88,-65,-25}; s32 tr_=now*22*80/60; int r=(tr_-V80(8.2f))/112,was=0,first=1; static int dep[2]; V3* prev=0; int j=0;
	for (;;) { s32 z=ms(r,112)-tr_; if (z>V80(126)) break; s32 x=bendx(z),y=bendy(z); s32 a=isin(ms(r,538)),b=isin(ms(r,1137)); V3* v=alloc_(36); if (!v) return; for (int i=0;i<9;i++) { v[9+i].x=x+ux[i]; v[9+i].y=-y+uy[i]-((i&1?a:b)>>10); v[9+i].z=z; } if (prev) memcpy(v,prev+9,9*sizeof(V3)); dep[j]=z-cz<3200?0:cut(dv(ms(z-cz-3200,16),8800),0,15);
		if (!first) { u32* f=alloc_(8*4); if (!f) return; const u16 *ca=roadc[dep[j]],*cb=roadc[dep[j^1]]; u32 *o=f; for (int i=0;i<8;i++,o+=4) { int L_=i==4,R_=i==3; face3_(o,9+i,10+i,i,ca[L_],ca[R_],cb[L_]); face3_(o+2,i,10+i,i+1,cb[L_],ca[R_],cb[R_]); } world_job(v,18,f,16,0,-14); }
		prev=v; first=0; was=r; (void)was; j^=1; int st=1; if (z>-V80(1)&&!(r&1)) st=2; if (z>V80(22)&&!(r&3)) st=4; r+=st; } }
static void tooth_in(void);
static void teeth_in(void) { sun(RACE_L); for (int f=0;f<16;f++) { roadc[f][0]=cry(LEATHER(blend(halfc(litc(0xFFFFFF,54)),0x545F6F,f))); roadc[f][1]=cry(LEATHER(blend(halfc(litc(0xFFFFFF,30)),0x545F6F,f))); static const u8 e[8]={47,37,54,41,44,30,34,18}; for (int k=0;k<8;k++) jawc[f][k]=blend(litc(k<4?0xBEDFEA:0x4A30A6,e[k]),0x6050C8,f); } tooth_in(); }
static V3 toothv[3][2][12] __attribute__((aligned(4))); static u32 toothf[16][2][20];
static void tooth_in(void) { for (int n=0;n<3;n++) for (int e=0;e<2;e++) { int hh=104+n*14,g=e?1:-1; V3* v=toothv[n][e];
		for (int p=0;p<8;p++) { int up=p&2?-hh:hh; v[p].x=(p&1?-g*60:g*60)-g*up/8; v[p].y=-56-up; v[p].z=p&4?68:-68; }
		for (int p=0;p<4;p++) { v[8+p].x=-g*(p&2?100:76); v[8+p].z=(p&1?1:-1)*(p&2?112:62); v[8+p].y=p&2?8:-84; } }
	for (int fg=0;fg<16;fg++) for (int e=0;e<2;e++) { const u32* c=jawc[fg]; u32* f=toothf[fg][e]; /* front, inner side, top; then the gum */
		if (e) quad_(f,3,2,1,0,cry(c[3])); else quad_(f,2,3,0,1,cry(c[3])); if (e) quad_(f+4,7,3,5,1,cry(c[1])); else quad_(f+4,3,7,1,5,cry(c[0])); quad_(f+8,6,7,2,3,cry(c[2])); u32 k2=c[e?5:4],k3=c[e?7:6]; face_(f+12,8,9,10,k2,k2,k3); face_(f+16,10,9,11,k3,k2,k3); } }
static void jaws(void) { s32 tr_=now*22*80/60; int f0=tr_/200; s32 z=-V80(12)-(tr_-ms(f0,200)); for (int i=0;i<TEETH;i++,z+=200) { if (z-cz<200) continue; int k=i+f0; s32 x0=bendx(z),y0=-bendy(z); int fg=z-cz<3200?0:cut(dv(ms(z-cz-3200,16),8800),0,15); int hn=(k*7)%3; for (int e=0;e<2;e++) { int g=e?1:-1; s32 x=x0+g*688; if (ms(cut(ab(x-cx),0,30000),192)>ms(z-cz,160)+60000) continue; int jt=(dice[(k&63)+64*(e+1)]-128)>>4;
		if (ab(x-cx)>z-cz+500) continue; /* every tooth a little out of line */ u32* q=thing_own(x,y0,z,toothv[hn][e],12,toothf[fg][e],10,HOW_BOTH); if (!q) return; q[0]=4096; q[1]=0; q[2]=0; q[3]=0; q[4]=4096; q[5]=0; q[6]=ms(jt,-g*68); q[7]=0; q[8]=4096; } } }

/* ---- CROWD: the room ---- */
static V3 wallp[6][6],topp[4][18],sidep[2][18]; static u32 wallc[6][6],topc[4][17],sidec[2][17],red[16]; static u16 redc[16]; static u32 wallf[5*5*4],topf[3*16*4],sidef[1*16*4];
#define W_(f) ((int)((f)*160))
static u32 warm(int l) { l=cut(l,0,4096); return (4+(l*124>>12))|(u32)(2+(l*105>>12))<<8|(u32)(4+(l*80>>12))<<16; }
/* w by h points with a color each, rows of the same length in memory. how 1: one color a square. Faces whose colors never change are made once */
static void mesh_faces(u32* o,const u32* c,int w,int h,int cw,int how,u32 (*t)(u32)) { for (int j=1;j<h;j++) { const u32 *cc=c+j*cw,*cb=cc-cw; for (int i=0;i+1<w;i++,o+=4) { if (how==1) quad_(o,i,i+1,w+i,w+i+1,cry(t(blend(cb[i],cc[i+1],8)))); else { u32 A=t(cb[i]),B=t(cb[i+1]),C=t(cc[i]),D=t(cc[i+1]); face_(o,i,i+1,w+i,A,B,C); face_(o+2,w+i,i+1,w+i+1,C,B,D); } } } }
static void mesh_out(const V3* v,const u32* f,int w,int h,int bias) { for (int j=1;j<h;j++) world_job(v+(j-1)*w,w*2,f+(j-1)*(w-1)*4,(w-1)*2,HOW_BOTH,bias); }
static u32 t_brick(u32 c) { return BRICK(c); }
static u32 t_board(u32 c) { return BOARDS(c); }
static u32 t_cloth(u32 c) { return LEATHER(c); }
static void room_in(void) { sun(CROWD_L); for (int j=0;j<6;j++) for (int i=0;i<6;i++) { int x=i*4-10,y=j*3-6; wallp[j][i].x=x*160; wallp[j][i].y=-(y+5)*160; wallp[j][i].z=W_(12); int d=4096-(x*x+y*y)*31; wallc[j][i]=warm(d<205?205:d); }
	for (int i=0;i<17;i++) { for (int j=0;j<4;j++) { topp[j][i].x=(icos(i*64)*(j*336))>>12; topp[j][i].y=-W_(.45f); topp[j][i].z=W_(8)+((isin(i*64)*(j*336))>>12); topc[j][i]=warm(4096-j*819); } for (int j=0;j<2;j++) { sidep[j][i].x=(icos(i*64)*1024)>>12; sidep[j][i].y=-W_(.45f)+j*W_(1.1f); sidep[j][i].z=W_(8)+((isin(i*64)*1024)>>12); sidec[j][i]=warm(1311-j*410); } }
	static const u8 a[3]={31,0,10},b[3]={242,41,76}; for (int i=0;i<16;i++) { u32 c=0; for (int k=0;k<3;k++) c|=(u32)((a[k]+(b[k]-a[k])*i/15)*(k?17:29)>>5)<<(k*8); red[i]=c; redc[i]=cry(t_cloth(c)); }
	mesh_faces(wallf,&wallc[0][0],6,6,6,0,t_brick); mesh_faces(topf,&topc[0][0],17,4,17,1,t_board); mesh_faces(sidef,&sidec[0][0],17,2,17,1,t_board); }
static void room(void) { mesh_out(&wallp[0][0],wallf,6,6,-60); mesh_out(&topp[0][0],topf,17,4,-40); mesh_out(&sidep[0][0],sidef,17,2,-20);
	/* the curtains swing: corners and colors new every time */
	for (int g=-1;g<2;g+=2) { V3* v=alloc_(3*23*2); if (!v) return; u16 cc[3][23]; for (int j=0;j<3;j++) { int p=j*256+(now*524>>8); V3* q=&v[j*23]; int x=W_(8.2f),z=W_(10.3f),y=-W_(13)+j*W_(7); for (int i=0;i<23;i++,q++,p+=301,x+=62,z-=15) { s32 w=isin(p); q->x=g<0?-x:x; q->y=y; q->z=z+(ms(w,88)>>12); int l=1434+(ms(icos(p),1147)>>12)+j*600; cc[j][i]=redc[cut(l>>8,0,15)]; } }
		for (int j=0;j<2;j++) { u32* f=alloc_(22*4); if (!f) return; u32* o=f; for (int i=0;i<22;i++,o+=4) { face3_(o,i,i+1,23+i,cc[j][i],cc[j][i+1],cc[j+1][i]); face3_(o+2,23+i,i+1,23+i+1,cc[j+1][i],cc[j][i+1],cc[j+1][i+1]); } world_job(v+j*23,46,f,44,HOW_BOTH,-10); } } }
/* the back of a cat's head: 12 corners */
static const V3 back[12] __attribute__((aligned(4)))={{0,-18,-138,0},{-168,20,0,0},{168,20,0,0},{-110,112,0,0},{110,112,0,0},{-108,-104,0,0},{0,-144,-20,0},{108,-104,0,0},{-140,-212,10,0},{140,-212,10,0},{-46,-134,0,0},{46,-134,0,0}};
static u32 backf[7][18]; static u32 lookf[8];
/* the same for cats far off (a few points of the picture): two four-corner pieces and the ears */
static const V3 backfar[10] __attribute__((aligned(4)))={{-108,-104,0,0},{108,-104,0,0},{-168,20,0,0},{168,20,0,0},{-110,112,0,0},{110,112,0,0},{-140,-212,10,0},{-46,-134,0,0},{140,-212,10,0},{46,-134,0,0}};
static u32 backfarf[7][12];
static void backs(void) { static const u8 L[6]={44,38,17,13,54,46}; static const u8 g[7][4]={{5,6,1,0},{6,7,0,2},{1,0,3,4},{0,2,4,4},{8,10,5,5},{9,7,11,11}};
	for (int fur=0;fur<7;fur++) { u32* f=backf[fur]; int n=0; static const u8 order[6]={5,4,3,2,1,0}; for (int o=0;o<6;o++) { int k=order[o]; const u8* q=g[k]; u16 c=cry(litc(FURC[fur],L[k])); if (k<3) { quad_(f+n*2,q[0],q[1],q[2],q[3],c); n+=2; } else { flat_(f+n*2,q[0],q[1],q[2],c); n++; } } f=backfarf[fur]; quad_(f,2,3,4,5,cry(litc(FURC[fur],L[2]))); quad_(f+4,0,1,2,3,cry(litc(FURC[fur],L[0]))); flat_(f+8,6,7,0,cry(litc(FURC[fur],L[4]))); flat_(f+10,8,1,9,cry(litc(FURC[fur],L[5]))); } }
/* the eyes that open near the end: pieces that look straight at the eye, so their matrix undoes the camera's turn (the graphics processor turns every thing by it) */
static V3 eyev[2][16+6]; static u32 eyef[2][8*2+2*2];
static void eyes_shape(int h) { V3* v=eyev[ab_]; u32* f=eyef[ab_]; u16 white=cry(0xD8F0E8),dot=cry(0x081008); int y0=-18; for (int s=-26;s<27;s+=52,v+=8) { vset(v,s-22,y0,-60); vset(v+1,s,y0-h-2,-60); vset(v+2,s,y0+h+2,-60); vset(v+3,s+22,y0,-60); vset(v+4,s-7,y0,-72); vset(v+5,s,y0-h,-72); vset(v+6,s,y0+h,-72); vset(v+7,s+7,y0,-72); }
	for (int e=0;e<4;e++) quad_(f+e*4,e*4,e*4+1,e*4+2,e*4+3,e&1?dot:white);
	/* far away: one triangle an eye, the dot would not be a point */ for (int e=0;e<2;e++,v+=3) { int s=e?26:-26; vset(v,s-22,y0,-60); vset(v+1,s,y0-h-4,-60); vset(v+2,s+22,y0,-60); flat_(f+16+e*2,0+e*3,1+e*3,2+e*3,white); } }
static void seats_out(void) { shared_(2048); int laugh=(now>192&&now<234)||now>552,eyes=now>474?cut((now-474)*273,0,4096):0; int h=ms(W_(.075f),eyes)>>12; static struct { s16 x,y,z; } seen[260]; int ns=0; for (int i=0;i<(int)(sizeof seats/8);i++) { const s16* q=seats+i*4; int r=q[3]>>8,n=q[3]>>3&31; if (r>=CAT_ROWS) break; s32 d=q[2]-cz; if (ms(cut(ab(q[0]-cx),0,30000),225)>ms(d,160)+W_(1.7f)*225l) continue; s32 y=q[1]-(gs[n]>>17); if (laugh) y-=ms(ab(isin((now*9612>>8)+n*133)),26)>>12;
		if (d<1600) thing_at(q[0],y,q[2],back,12,backf[q[3]&7],9); else thing_at(q[0],y,q[2],backfar,10,backfarf[q[3]&7],6); if (eyes&&ns<260) { seen[ns].x=q[0]; seen[ns].y=y; seen[ns].z=q[2]; ns++; } }
	if (ns) { eyes_shape(h); u32* r=rec_(10); if (!r) return; *r++=HEAD_(5,0,0); for (int i=0;i<3;i++) for (int j=0;j<3;j++) *r++=cam.m[j*3+i];
		for (int i=0;i<ns;i++) if (seen[i].z-cz<1100) thing_at(seen[i].x,seen[i].y,seen[i].z,eyev[ab_],16,eyef[ab_],8); else thing_at(seen[i].x,seen[i].y,seen[i].z,eyev[ab_]+16,6,eyef[ab_]+16,2); } }
/* ---- BATTLE: the stage ---- */
static V3 deckp[5][12],frontp[2][12],ampp[28][6]; static u32 deckc[5][11],frontc[2][11]; static u32 deckf[9][4*10*4],frontf[10*4]; static s8 ampside[28];
static void candles(void) { for (int i=0;i<7;i++) for (int k=0;k<3;k++) { int h=56+((k*5+i)&3)*16; s32 x=ms(i-3,640)+k*56-72,z=W_(3.2f)+(k&1)*32; s32 a[3]={x+22,-h,z},b[3]={x+22,0,z}; line2(a,b,22,22,cry(0xC0DCE8),cry(0x7088A0),0,0); card(x+22,-h-34,z,30,48,(now>>3)+k+i&1?16:20,0x808080,(i+k)&1,100); } }
static void pit(void) { shared_(3137); for (int r=0;r<PIT_ROWS;r++) for (int i=-10;i<=10;i++) { int k=(i+10)*13+r*29,n=k%24; s32 x=(i*2+(r&1))*136+((gs[n]>>8)*48>>12),z=-32-r*248,j=ab(isin((now*8738>>8)+n*113)),y=-240+((j*(88*(128+dice[(r&15)*64+((i+20)&63)])/256))>>12)-r*19; if (z-cz<480||ms(cut(ab(x-cx),0,30000),208)>ms(z-cz,160)+40000) continue; thing_at(x,-y,z,back,12,backf[k%5?0:(1+k%6)%7],9); } }
#define AMPS 28
static V3 av[2][AMPS][20] __attribute__((aligned(4))); static u32 af[AMPS][40]; static u8 ann[AMPS];
static void amps_in(void) { static const signed char R[6][2]={{64,0},{32,55},{-32,55},{-64,0},{-32,-55},{32,-55}}; for (int n=0;n<AMPS;n++) { int g=ampside[n]; V3* v=av[0][n]; u32* f=af[n]; memcpy(v,ampp[n],6*sizeof(V3)); int nf=2,nv=6; quad_(f,0,1,2,3,cry(0x3A3040)); if (g) { quad_(f+4,g>0?0:1,4,g>0?2:3,5,cry(g>0?0x20141E:0x302030)); nf=4; }
		s32 mx=(v[0].x+v[3].x)>>1,my=(v[0].y+v[3].y)>>1,mz=(v[0].z+v[3].z)>>1; s32 hx=(v[1].x-v[0].x)>>1,hz=(v[1].z-v[0].z)>>1;
		for (int q=0;q<2;q++) { int rad=q?28:46; s32 py=my+(q?-W_(.85f):W_(.55f)); vset(v+nv,mx,py,mz-10); for (int e=0;e<6;e++) vset(v+nv+1+e,mx+(ms(hx,ms(R[e][0],rad)>>6)>>6),py+(ms(W_(1.1f),ms(R[e][1],rad)>>6)>>6),mz-8+(ms(hz,ms(R[e][0],rad)>>6)>>6)); for (int e=0;e<6;e++,nf++) face_(f+nf*2,nv,nv+1+e,nv+1+(e+1)%6,0x241C28,0x685870,0x685870); nv+=7; }
		ann[n]=nf; memcpy(av[1][n],v,sizeof av[0][0]); } }
static V3 trv[12*14*4] __attribute__((aligned(4))); static u32 trf[1][12*14*4];
static void bar_(V3* v,u32* f,int o,const s32* a,const s32* b,int r,u16 col) { s32 dx=b[0]-a[0],dy=b[1]-a[1]; int l=root(dx*dx+dy*dy); if (!l) l=1; int nx=-dy*r/l,ny=dx*r/l; vset(v,a[0]+nx,a[1]+ny,a[2]); vset(v+1,b[0]+nx,b[1]+ny,b[2]); vset(v+2,a[0]-nx,a[1]-ny,a[2]); vset(v+3,b[0]-nx,b[1]-ny,b[2]); quad_(f,o,o+1,o+2,o+3,col); }
/* twelve pieces, two beams and a zigzag each (pane() draws the same for the finish line). A job holds 120 corners at most: four pieces make 56 bars, so two bars a job less */
static void truss_in(void) { int q=0; for (int e=0;e<2;e++) { u16 col=cry(tex(e?0x181418:0x605860,170,166,180)); for (int i=0;i<6;i++) { s32 x0=i*W_(5.36f)-W_(16.1f),w=W_(5.36f),top=-W_(13.85f),h=W_(1.5f),z=W_(7)+e*W_(1.4f); s32 a[3],b[3];
		#define P_(o,fu,v) o[0]=x0+w*(fu)/12; o[1]=top+h*(v)/6; o[2]=z;
		for (int k=0;k<14;k++,q++) { int u0,u1,v0,v1; if (k<2) { u0=0; u1=12; v0=v1=k?6:0; } else { u0=k-2; u1=k-1; v0=(k&1)?6:0; v1=(k&1)?0:6; } P_(a,u0,v0) P_(b,u1,v1) bar_(trv+q*4,trf[0]+q*4,(q%18)*4,a,b,k<2?8:6,col); }
		#undef P_
	} } }
static void truss(void) { for (int q=0;q<12*14;q+=18) { int n=12*14-q; if (n>18) n=18; world_job(trv+q*4,n*4,trf[0]+q*4,n*2,HOW_BOTH,0); } }
static void stage_in(void) { sun(BATTLE_L); for (int j=0;j<5;j++) for (int i=0;i<11;i++) { int x=i*3-15; deckp[j][i].x=x*160; deckp[j][i].y=0; deckp[j][i].z=W_(2.6f)+j*W_(3.25f); int l=50-x*x*22/100; deckc[j][i]=halfc(litc(0xFFFFFF,l)); if (j<2) { frontp[j][i].x=x*160; frontp[j][i].y=j*W_(2.2f); frontp[j][i].z=W_(2.6f); frontc[j][i]=halfc(litc(0xFFFFFF,22-j*8)); } }
	int n=0; for (int e=0;e<2;e++) for (int i=0;i<4;i++) for (int j=0;j<3;j++,n++) { int g=e?1:-1; s32 x=g*(W_(10.4f)+j*W_(2.7f)),z=W_(9.8f)-j*W_(1.1f),y=-i*W_(3.3f); int a=g*51; s32 c=icos(a),s=isin(a); for (int k=0;k<6;k++) { s32 u=(k&1?1:-1)*W_(1.6f),w=k<4?-W_(1.02f):W_(1.02f); if (k>3) u=-g*W_(1.6f); V3* v=&ampp[n][k]; v->x=x+((ms(c,u)+ms(s,w))>>12); v->z=z+((ms(-s,u)+ms(c,w))>>12); v->y=y-((k<4?k&2:k&1)?0:W_(3.2f)); } ampside[n]=g; }
	for (int i=0;i<4;i++,n++) { static const s16 bx[4]={-W_(8.25f),-W_(4.95f),W_(4.95f),W_(8.25f)}; for (int k=0;k<6;k++) { V3* v=&ampp[n][k]; v->x=bx[i]+(k&1?W_(1.7f):-W_(1.7f)); v->z=W_(13.4f); v->y=k&2?0:-W_(3.4f); } ampside[n]=0; } amps_in(); truss_in(); for (int b=0;b<9;b++) { u32 w[5][11]; for (int k=0;k<55;k++) { u32 c=(&deckc[0][0])[k]; if (k&1) c+=(u32)b*0x10101; (&w[0][0])[k]=c; } mesh_faces(deckf[b],&w[0][0],11,5,11,1,t_board); } mesh_faces(frontf,&frontc[0][0],11,2,11,1,t_board); sun((Sun){{41,20,46},{204,128,107},{0,0,0}}); backs(); }
static void stage(void) { shade4(0,0,0,320,130,0x0A0406,0x260C22); fill(0x0C0A14); mesh_out(&deckp[0][0],deckf[cut(shake>>9,0,8)],11,5,-60); mesh_out(&frontp[0][0],frontf,11,2,-30);
	s32 at[3]; seen_(0,0,0,at); for (int n=0;n<AMPS;n++) { s32 o[3]; seen_(ampp[n][0].x,ampp[n][0].y,ampp[n][0].z,o); if (o[2]<200||ab(o[0])>o[2]+700) continue; int in=(ms(shake,n/3&1?7:4)>>12)+1; V3* v=av[ab_][n]; s16 mz=((v[0].z+v[3].z)>>1)-8-in*2; v[6].z=v[13].z=mz; mesh_job(v,20,af[n],ann[n],cam.m,at,HOW_BOTH,0,0); }
	/* the frame above */ truss();
	for (int e=0;e<4;e++) { s32 x=(e&2?W_(15.6f):-W_(15.6f))+(e&1)*W_(.9f); s32 a[3]={x,-W_(13.8f),W_(7)},b[3]={x,0,W_(7)}; line(a,b,W_(.08f),0x9C949C); } }
/* ---- the inside of the mouth ---- */
static void bowl(void) { static V3 v[7][13],t[3][9]; static u32 c[7][13],k[3][9]; static u32 cf[6*12*4],kf[2*8*4]; if (!c[0][0]) { for (int j=0;j<7;j++) for (int i=0;i<13;i++) { int a=(i-6)*62+256,b=(j-3)*70; s32 r=W_(10)+(i*7+j*5)%4*12; v[j][i].x=((icos(a)*icos(b)>>12)*r)>>12; v[j][i].y=-((isin(b)*r)>>12); v[j][i].z=(((isin(a)*icos(b)>>12)*r)>>12)-160; c[j][i]=halfc(litc(0xFFFFFF,28+j*2-ab(i-6)*3/2)); } for (int j=0;j<3;j++) for (int i=0;i<9;i++) { int a=i*64; t[j][i].x=-(icos(a)*W_(5.6f))>>12; t[j][i].y=W_(7.6f)-((isin(a)*W_(3.5f))>>12); t[j][i].z=-W_(3)+j*W_(5); k[j][i]=litc(0x7864A8,16+((isin(a)*20)>>12)); } mesh_faces(cf,&c[0][0],13,7,13,0,t_cloth); mesh_faces(kf,&k[0][0],9,3,9,0,t_cloth); }
	mesh_out(&v[0][0],cf,13,7,-60); mesh_out(&t[0][0],kf,9,3,-20); }
