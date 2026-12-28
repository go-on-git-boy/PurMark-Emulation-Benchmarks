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
static void look(s32 x,s32 y,s32 z,int yaw,int pitch,int roll) { M t; turn(&t,-pitch,yaw,roll); for (int i=0;i<3;i++) for (int j=0;j<3;j++) cam.m[i*3+j]=t.m[j*3+i]; cx=x; cy=y; cz=z; last_m=&cam; }
/* a place in the world as the eye sees it */
static void seen_(s32 x,s32 y,s32 z,s32* o) { const s16* p=cam.m; x-=cx; y-=cy; z-=cz; x=cut(x,-32000,32000); y=cut(y,-32000,32000); z=cut(z,-32000,32000); o[0]=(ms(p[0],x)+ms(p[1],y)+ms(p[2],z))>>12; o[1]=(ms(p[3],x)+ms(p[4],y)+ms(p[5],z))>>12; o[2]=(ms(p[6],x)+ms(p[7],y)+ms(p[8],z))>>12; }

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
static void mesh_job(const V3* v,int nv,const u32* f,int nf,const s16* m,const s32* t,u32 how,int bias,u16 color) { if (jp+24>=jtop||!nf) { if (nf) overflow++; return; } u32* j=jp; *j++=1; *j++=nv; *j++=nf; *j++=(u32)v; *j++=(u32)f; for (int i=0;i<9;i++) *j++=m[i]; *j++=t[0]; *j++=t[1]; *j++=t[2]; *j++=(u32)zm<<13; *j++=how; *j++=bias; *j++=color; jp=j; njob++; ntri+=nf; }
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
/* ---- loose pieces in the eye's own space: they are gathered and go out together ---- */
#define DN 120
static V3 dv_[DN]; static u32 df_[DN*2]; static int dnv,dnf; static u32 dhow; static int dbias;
/* gathered in one place, then as much of the list's memory is taken as is needed */
static void dyn_flush(void) { if (dnf) { u32* v=alloc_(dnv*2); u32* f=alloc_(dnf*2); if (v&&f) { const u32* a=(const u32*)dv_; u32* d=v; for (int i=dnv;i;i--) { *d++=*a++; *d++=*a++; } a=df_; d=f; for (int i=dnf;i;i--) { *d++=*a++; *d++=*a++; } mesh_job((V3*)v,dnv,f,dnf,ONE,ZERO,dhow,dbias,0); } } dnf=dnv=0; }
static V3* dyn(int nv,int nf,u32 how,int bias,u32** f) { if (dnv&&(how!=dhow||bias!=dbias||dnv+nv>DN||dnf+nf>DN)) dyn_flush(); dhow=how; dbias=bias; V3* v=dv_+dnv; *f=df_+dnf*2; dnf+=nf; dnv+=nv; return v; }
static inline void vset(V3* v,s32 x,s32 y,s32 z) { v->x=cut(x,-32000,32000); v->y=cut(y,-32000,32000); v->z=cut(z,-32000,32000); }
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
	s32 p[4][3]={{a[0]+(ms(nx,ra)>>8),a[1]+(ms(ny,ra)>>8),a[2]},{b[0]+(ms(nx,rb)>>8),b[1]+(ms(ny,rb)>>8),b[2]},{a[0]-(ms(nx,ra)>>8),a[1]-(ms(ny,ra)>>8),a[2]},{b[0]-(ms(nx,rb)>>8),b[1]-(ms(ny,rb)>>8),b[2]}}; if (c0==c1) vquad((const s32(*)[3])p,c0,how|HOW_BOTH,bias); else { u32 c[4]={c0,c1,c0,c1}; vshade((const s32(*)[3])p,c,how|HOW_BOTH,bias); } }
static void line(const s32* a,const s32* b,int thick,u32 c) { s32 p[3],q[3]; seen_(a[0],a[1],a[2],p); seen_(b[0],b[1],b[2],q); vline(p,q,thick,thick,c,c,0,0); }
static void wire(const s32* a,const s32* b,u32 c) { line(a,b,1,c); }
static void ribbon(const s32* a,const s32* b,int thick,u32 c,int half_) { (void)half_; line(a,b,thick,c); }
static void curve(const s32* a,const s32* b,const s32* c,u32 k) { s32 p[3],q[3]; for (int i=0;i<=4;i++) { int t=i<<10,u=4096-t; int A_=ms(u,u)>>12,B_=ms(u,t)>>11,C_=ms(t,t)>>12; for (int j=0;j<3;j++) q[j]=(ms(a[j],A_)+ms(b[j],B_)+ms(c[j],C_))>>12; if (i) line(p,q,1,k); memcpy(p,q,sizeof p); } }
/* a ray of light: every fourth line of it, so that what is behind shows through */
static void ray(const s32* a,const s32* b,int ra,int rb,u32 c0,u32 c1) { s32 p[3],q[3]; seen_(a[0],a[1],a[2],p); seen_(b[0],b[1],b[2],q); c0=rgb((c0&255)*3,(c0>>8&255)*3,(c0>>16&255)*3); c1=rgb((c1&255)*3,(c1>>8&255)*3,(c1>>16&255)*3); vline(p,q,ra,rb,c0,c1,HOW_QUARTER,0); }
static void dark_disc(s32 x,s32 y,s32 z,int w) { s32 c[3]; seen_(x,-y,z,c); disc(c,w,(w>>2)+2,0,0,HOW_HALF,40); }
static void shadow_on(s32 x,s32 y,s32 z,int w,int h) { s32 c[3]; seen_(x,y,z,c); c[2]+=30; disc(c,w,h,0x100408,0x100408,HOW_HALF,0); }
/* see-through things: every second or fourth line of a soft round */
static void card(s32 x,s32 y,s32 z,int w,int h,int cell,u32 c,int flip_,int near_) { (void)flip_; s32 p[3]; seen_(x,y,z,p);
	if (cell==16||cell==20) { if (p[2]<250) return; s32 q[4][3]={{p[0],p[1]-h,p[2]},{p[0]-w,p[1]+(h>>2),p[2]},{p[0]+w,p[1]+(h>>2),p[2]},{p[0],p[1]+h,p[2]}}; /* from the red tip to the yellow foot */ static const u32 k[4]={0x1840D8,0x1888FF,0x1888FF,0x80F0FF}; (void)c; vshade((const s32(*)[3])q,k,HOW_BOTH,near_); return; }
	disc(p,w,h,rgb((c&255)*5,(c>>8&255)*5,(c>>16&255)*5),rgb((c&255)*3,(c>>8&255)*3,(c>>16&255)*3),HOW_QUARTER,near_); }
static void cloud(s32 x,s32 y,s32 z,int w,int h,u32 c) { card(x,y,z,w,h,11,c,0,0); }
static void flame(s32 x,s32 z,int w,int h,int f,u32 c) { card(x,-h/2,z,w,h/2,f&2?16:20,c,f&1,0); }
/* glows and sparks. size: half of it, in the world. c as on the PlayStation, where 0x808080 is white */
static void sprite(s32 x,s32 y,s32 z,int size,int cell,u32 c,int abr) { (void)cell; (void)abr; s32 p[3]; seen_(x,y,z,p); if (p[2]<250) return; int r=c&255,g=c>>8&255,b=c>>16&255;
	if (size>=V80(2)) { disc(p,size*3/4,size*3/4,rgb(r*2,g*2,b*2),rgb(r,g,b),HOW_QUARTER,-60); return; } int s=size>>1; if (s<thin(p[2])) s=thin(p[2]); u32 k=rgb(r*2,g*2,b*2); if (size>=V80(.5f)) { disc(p,size/2,size/2,k,rgb(r,g,b),0,0); return; } diamond(p,s,s,k,0,0); }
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
	static const signed char LOOK[16]={0,3,7,11,14,16,16,15,12,8,3,-3,-9,-12,-9,-4}; int f=(now>>2)&15,lid=f==14?29:f==15?32:64; int lx=LOOK[f];
	#define PT_(p,u,v) for (int i_=0;i_<3;i_++) p[i_]=o[i_]+((ms(ex[i_],u)+ms(ey[i_],v))>>6);
	{ s32 p[4][3]; PT_(p[0],-64,-64) PT_(p[1],64,-64) PT_(p[2],-64,64) PT_(p[3],64,64) u32 k[4]={0x6E62C8,0x6E62C8,0x9080F4,0x9080F4}; vshade((const s32(*)[3])p,k,HOW_BOTH,0); if (frame) { PT_(p[0],-68,-68) PT_(p[1],68,-68) PT_(p[2],-68,68) PT_(p[3],68,68) for (int i=0;i<4;i++) p[i][2]+=w>>3; vquad((const s32(*)[3])p,0x18081A,HOW_BOTH,0); } }
	{ static const signed char E[8][2]={{-60,0},{-36,-30},{0,-40},{36,-30},{60,0},{36,30},{0,40},{-36,30}}; s32 p[9][3]; u32* fc; V3* v=dyn(9,8,HOW_BOTH,8,&fc); if (!v) return; int n=dnv-9; PT_(p[0],0,0) vset(v,p[0][0],p[0][1],p[0][2]); for (int i=0;i<8;i++) { PT_(p[1+i],E[i][0],E[i][1]*lid>>6) vset(v+1+i,p[1+i][0],p[1+i][1],p[1+i][2]); } for (int i=0;i<8;i++) face_(fc+i*2,n,n+1+i,n+1+((i+1)&7),0xB8D4F0,0x8894D0,0x8894D0); }
	static const signed char R[8][2]={{64,0},{45,45},{0,64},{-45,45},{-64,0},{-45,-45},{0,-64},{45,-45}};
	for (int q=0;q<3;q++) { int rr=q==0?27:q==1?14:4,ou=q==2?lx+9:lx,ov=q==2?-10:-4; u32* fc; V3* v=dyn(9,8,HOW_BOTH,16+q*8,&fc); if (!v) return; int n=dnv-9; s32 p[3]; int hh=ov*lid>>6; PT_(p,ou,hh) vset(v,p[0],p[1],p[2]); for (int i=0;i<8;i++) { int vv=ov+(R[i][1]*rr>>6); PT_(p,ou+(R[i][0]*rr>>6),vv*lid>>6) vset(v+1+i,p[0],p[1],p[2]); } u32 col=q==0?0x709E4F:q==1?0x080406:0xFFFFFF,edge=q==0?0x2C3C1C:col; for (int i=0;i<8;i++) face_(fc+i*2,n,n+1+i,n+1+((i+1)&7),col,edge,edge); }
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
static V3 lp[3][50][15] __attribute__((aligned(4))); static u8 ll[3][50][16]; static u32 landc[16][32],boxc[16][4];
static void speakers_in(void);
static void land_in(void) { for (int l=0;l<3;l++) for (int j=0;j<(l?26:50);j++) { int r=(j<<(l+2))-20; s32 q[3][3]; for (int k=0;k<3;k++) { int w=r+k*4-4; q[k][0]=icos(w*3329>>8); q[k][1]=icos(w*5427>>8); q[k][2]=isin(w*5427>>8); } for (int i=0;i<15;i++) { int x=(i-7)*(5<<l); s32 p[3][3]; for (int k=0;k<3;k++) { int y=x+k*5-5; p[k][0]=ms(isin((y*14995>>10)+163),3328)>>12; p[k][1]=ms(isin(y*35021>>10),1536)>>12; p[k][2]=ms(icos(y*35021>>10),1536)>>12; }
		#define H_(a,b) ((ms(p[a][0],q[b][0])+ms(p[a][1],q[b][1])+ms(p[a][2],q[b][2]))>>16)
		V3* v=&lp[l][j][i]; v->x=x*80; v->y=-H_(1,1); v->z=r*80; ll[l][j][i]=cut(19+((ms(H_(0,1)-H_(2,1),28)+ms(H_(1,2)-H_(1,0),35))>>10),0,31); } }
	sun(FLIGHT_L); for (int f=0;f<16;f++) { for (int i=0;i<32;i++) landc[f][i]=LEATHER(blend(halfc(litc(0xFFFFFF,i*2)),0x4D6C6F,f)); static const u8 e[4]={43,9,38,49}; for (int k=0;k<4;k++) boxc[f][k]=k?blend(litc(0x3C2C3C,e[k]),0x5870C8,f):f<6?blend(halfc(litc(0xFFFFFF,e[0])),0x4D6C6F,f):blend(litc(0x3C2C3C,e[0]),0x5870C8,f); }
	speakers_in(); }

static void land(void) { static const s16 from[4]={6,28,70,154}; int z0=cz/80; for (int l=0;l<3;l++) { int k=l+2,r=(z0+from[l]+20)>>k,e=((z0+from[l+1]+20)>>k)+1; if (e>(l?25:49)) e=l?25:49; if (r<0) r=0; for (;r<e;r++) { const V3* v=lp[l][r]; const u32 *cn=landc[cut((s32)(v[0].z-cz-3200)*16/10400,0,15)],*cf=landc[cut((s32)(v[15].z-cz-3200)*16/10400,0,15)]; const u8 *lb=ll[l][r],*la=ll[l][r+1];
		s32 t[3]; seen_(0,v[0].y,v[0].z,t); if (t[2]<-700) continue; u32* f=alloc_(28*2*2); if (!f) return; u32* o=f; for (int i=0;i<14;i++,o+=4) { if (l) { u32 c=cf[(la[i]+lb[i+1])>>1]; quad_(o,15+i,16+i,i,i+1,cry(c)); } else { face_(o,15+i,16+i,i,cf[la[i]],cf[la[i+1]],cn[lb[i]]); face_(o+2,i,16+i,i+1,cn[lb[i]],cf[la[i+1]],cn[lb[i+1]]); } } world_job(v,30,f,28,0,-10-l*6); } } }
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
	s16 m[9]; const s16* c=cam.m; for (int r=0;r<9;r+=3) { m[r]=(ms(c[r],ax)-ms(c[r+1],sk)+ms(c[r+2],az))>>12; m[r+1]=ms(c[r+1],hh)>>12; m[r+2]=(ms(c[r],bx)+ms(c[r+2],bz))>>12; }
	s32 o[3]; seen_(x,b[2]+bow,b[1],o); int cones=fg<9?d<2300?2:1:0; mesh_job(spk,8+cones*7,spkf[fg],8+cones*6,m,o,0,0,0); } } }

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
		s32 t[3]; seen_(x,y0,z,t); if (t[2]<300||ab(t[0])>t[2]+200) continue; /* every tooth a little out of line */ s16 sh=ms(jt,-g*68); s16 m[9]; memcpy(m,cam.m,18); for (int r=0;r<9;r+=3) m[r]+=ms(cam.m[r+2],sh)>>12; mesh_job(toothv[hn][e],12,toothf[fg][e],10,m,t,HOW_BOTH,0,0); } } }

/* ---- CROWD: the room ---- */
static V3 wallp[6][6],topp[4][18],sidep[2][18],curt[3][24]; static u32 wallc[6][6],topc[4][17],sidec[2][17],red[16];
#define W_(f) ((int)((f)*160))
static u32 warm(int l) { l=cut(l,0,4096); return (4+(l*124>>12))|(u32)(2+(l*105>>12))<<8|(u32)(4+(l*80>>12))<<16; }
/* w by h points with a color each, rows of the same length in memory. how 1: one color a square */
static void mesh(const V3* v,const u32* c,int w,int h,int cw,int how,int bias,u32 (*t)(u32)) { for (int j=1;j<h;j++) { u32* f=alloc_((w-1)*4); if (!f) return; const u32 *cc=c+j*cw,*cb=cc-cw; u32* o=f; for (int i=0;i+1<w;i++,o+=4) { if (how==1) quad_(o,i,i+1,w+i,w+i+1,cry(t(blend(cb[i],cc[i+1],8)))); else { u32 A=t(cb[i]),B=t(cb[i+1]),C=t(cc[i]),D=t(cc[i+1]); face_(o,i,i+1,w+i,A,B,C); face_(o+2,w+i,i+1,w+i+1,C,B,D); } } world_job(v+(j-1)*w,w*2,f,(w-1)*2,HOW_BOTH,bias); } }
static u32 t_brick(u32 c) { return BRICK(c); }
static u32 t_board(u32 c) { return BOARDS(c); }
static u32 t_cloth(u32 c) { return LEATHER(c); }
static void room_in(void) { sun(CROWD_L); for (int j=0;j<6;j++) for (int i=0;i<6;i++) { int x=i*4-10,y=j*3-6; wallp[j][i].x=x*160; wallp[j][i].y=-(y+5)*160; wallp[j][i].z=W_(12); int d=4096-(x*x+y*y)*31; wallc[j][i]=warm(d<205?205:d); }
	for (int i=0;i<17;i++) { for (int j=0;j<4;j++) { topp[j][i].x=(icos(i*64)*(j*336))>>12; topp[j][i].y=-W_(.45f); topp[j][i].z=W_(8)+((isin(i*64)*(j*336))>>12); topc[j][i]=warm(4096-j*819); } for (int j=0;j<2;j++) { sidep[j][i].x=(icos(i*64)*1024)>>12; sidep[j][i].y=-W_(.45f)+j*W_(1.1f); sidep[j][i].z=W_(8)+((isin(i*64)*1024)>>12); sidec[j][i]=warm(1311-j*410); } }
	static const u8 a[3]={31,0,10},b[3]={242,41,76}; for (int i=0;i<16;i++) { u32 c=0; for (int k=0;k<3;k++) c|=(u32)((a[k]+(b[k]-a[k])*i/15)*(k?17:29)>>5)<<(k*8); red[i]=c; } }
static void room(void) { mesh(&wallp[0][0],&wallc[0][0],6,6,6,0,-60,t_brick); mesh(&topp[0][0],&topc[0][0],17,4,17,1,-40,t_board); mesh(&sidep[0][0],&sidec[0][0],17,2,17,1,-20,t_board);
	static u32 cc[3][23]; for (int g=-1;g<2;g+=2) { V3* v=alloc_(3*23*2); if (!v) return; for (int j=0;j<3;j++) for (int i=0;i<23;i++) { int p=i*301+(now*524>>8)+j*256; s32 w=isin(p); V3* q=&v[j*23+i]; q->x=g*(W_(8.2f)+i*62); q->y=-W_(13)+j*W_(7); q->z=W_(10.3f)+(ms(w,88)>>12)-i*15; int l=1434+(ms(icos(p),1147)>>12)+j*600; cc[j][i]=red[cut(l>>8,0,15)]; } mesh(v,&cc[0][0],23,3,23,0,-10,t_cloth); } }
/* the back of a cat's head: 12 corners */
static const V3 back[12] __attribute__((aligned(4)))={{0,-18,-138,0},{-168,20,0,0},{168,20,0,0},{-110,112,0,0},{110,112,0,0},{-108,-104,0,0},{0,-144,-20,0},{108,-104,0,0},{-140,-212,10,0},{140,-212,10,0},{-46,-134,0,0},{46,-134,0,0}};
static u32 backf[7][18]; static u32 lookf[8];
static void backs(void) { static const u8 L[6]={44,38,17,13,54,46}; static const u8 g[7][4]={{5,6,1,0},{6,7,0,2},{1,0,3,4},{0,2,4,4},{8,10,5,5},{9,7,11,11}};
	for (int fur=0;fur<7;fur++) { u32* f=backf[fur]; int n=0; static const u8 order[6]={5,4,3,2,1,0}; for (int o=0;o<6;o++) { int k=order[o]; const u8* q=g[k]; u16 c=cry(litc(FURC[fur],L[k])); if (k<3) { quad_(f+n*2,q[0],q[1],q[2],q[3],c); n+=2; } else { flat_(f+n*2,q[0],q[1],q[2],c); n++; } } } }
static void heads_(int k,M* w) { for (int i=0;i<9;i++) w->m[i]=ms(cam.m[i],k)>>12; }
static int head_at(const M* w,s32 x,s32 y,s32 z,int fur,s32* o) { seen_(x,y,z,o); if (o[2]<250||ab(o[0])>(ms(o[2],zx)>>8)+200||ab(o[1])>(ms(o[2],zy)>>8)+240) return 0; mesh_job(back,12,backf[fur],9,w->m,o,HOW_BOTH,0,0); return 1; }
static void seats_out(void) { M w; heads_(2048,&w); u16 white=cry(0xD8F0E8),dot=cry(0x081008); int laugh=(now>192&&now<234)||now>552,eyes=now>474?cut((now-474)*273,0,4096):0; int h=ms(W_(.075f),eyes)>>12; for (int i=0;i<(int)(sizeof seats/8);i++) { const s16* q=seats+i*4; int r=q[3]>>8,n=q[3]>>3&31; if (r>=CAT_ROWS) break; s32 d=q[2]-cz; if (ms(cut(ab(q[0]-cx),0,30000),225)>ms(d,160)+W_(1.7f)*225l) continue; s32 y=q[1]-(gs[n]>>17); if (laugh) y-=ms(ab(isin((now*9612>>8)+n*133)),26)>>12; s32 o[3]; if (!head_at(&w,q[0],y,q[2],q[3]&7,o)) continue;
		if (eyes&&o[2]>=292) { /* both eyes of one cat in one piece, a white diamond and a dark one in each */ u32* f; V3* v=dyn(16,8,HOW_BOTH,0,&f); if (!v) return; int at=dnv-16; int y0=o[1]-18; for (int s=-26;s<27;s+=52,v+=8) { int x=o[0]+s,z=o[2]-60; v[0].x=x-22; v[0].y=y0; v[1].x=x; v[1].y=y0-h-2; v[2].x=x; v[2].y=y0+h+2; v[3].x=x+22; v[3].y=y0; v[0].z=v[1].z=v[2].z=v[3].z=z; z-=12; v[4].x=x-7; v[4].y=y0; v[5].x=x; v[5].y=y0-h; v[6].x=x; v[6].y=y0+h; v[7].x=x+7; v[7].y=y0; v[4].z=v[5].z=v[6].z=v[7].z=z; }
			for (int e=0;e<4;e++,at+=4,f+=4) quad_(f,at,at+1,at+2,at+3,e&1?dot:white); } } }
/* ---- BATTLE: the stage ---- */
static V3 deckp[5][12],frontp[2][12],ampp[28][6]; static u32 deckc[5][11],deckw[5][11],frontc[2][11]; static s8 ampside[28];
static void candles(void) { for (int i=0;i<7;i++) for (int k=0;k<3;k++) { int h=56+((k*5+i)&3)*16; s32 x=ms(i-3,640)+k*56-72,z=W_(3.2f)+(k&1)*32; s32 a[3]={x+22,-h,z},b[3]={x+22,0,z}; s32 p[3],q[3]; seen_(a[0],a[1],a[2],p); seen_(b[0],b[1],b[2],q); if (p[2]<300||ab(p[0])>p[2]+100) continue; vline(p,q,22,22,0xC0DCE8,0x7088A0,0,0); card(x+22,-h-34,z,30,48,(now>>3)+k+i&1?16:20,0x808080,(i+k)&1,100); } }
static void pit(void) { M w; heads_(3137,&w); for (int r=0;r<PIT_ROWS;r++) for (int i=-10;i<=10;i++) { int k=(i+10)*13+r*29,n=k%24; s32 x=(i*2+(r&1))*136+((gs[n]>>8)*48>>12),z=-32-r*248,j=ab(isin((now*8738>>8)+n*113)),y=-240+((j*(88*(128+dice[(r&15)*64+((i+20)&63)])/256))>>12)-r*19; if (z-cz<480||ms(cut(ab(x-cx),0,30000),208)>ms(z-cz,160)+40000) continue; s32 o[3]; head_at(&w,x,-y,z,k%5?0:(1+k%6)%7,o); } }
#define AMPS 28
static V3 av[2][AMPS][20] __attribute__((aligned(4))); static u32 af[AMPS][40]; static u8 ann[AMPS];
static void amps_in(void) { static const signed char R[6][2]={{64,0},{32,55},{-32,55},{-64,0},{-32,-55},{32,-55}}; for (int n=0;n<AMPS;n++) { int g=ampside[n]; V3* v=av[0][n]; u32* f=af[n]; memcpy(v,ampp[n],6*sizeof(V3)); int nf=2,nv=6; quad_(f,0,1,2,3,cry(0x3A3040)); if (g) { quad_(f+4,g>0?0:1,4,g>0?2:3,5,cry(g>0?0x20141E:0x302030)); nf=4; }
		s32 mx=(v[0].x+v[3].x)>>1,my=(v[0].y+v[3].y)>>1,mz=(v[0].z+v[3].z)>>1; s32 hx=(v[1].x-v[0].x)>>1,hz=(v[1].z-v[0].z)>>1;
		for (int q=0;q<2;q++) { int rad=q?28:46; s32 py=my+(q?-W_(.85f):W_(.55f)); vset(v+nv,mx,py,mz-10); for (int e=0;e<6;e++) vset(v+nv+1+e,mx+(ms(hx,ms(R[e][0],rad)>>6)>>6),py+(ms(W_(1.1f),ms(R[e][1],rad)>>6)>>6),mz-8+(ms(hz,ms(R[e][0],rad)>>6)>>6)); for (int e=0;e<6;e++,nf++) face_(f+nf*2,nv,nv+1+e,nv+1+(e+1)%6,0x241C28,0x685870,0x685870); nv+=7; }
		ann[n]=nf; memcpy(av[1][n],v,sizeof av[0][0]); } }
static void stage_in(void) { sun(BATTLE_L); for (int j=0;j<5;j++) for (int i=0;i<11;i++) { int x=i*3-15; deckp[j][i].x=x*160; deckp[j][i].y=0; deckp[j][i].z=W_(2.6f)+j*W_(3.25f); int l=50-x*x*22/100; deckc[j][i]=halfc(litc(0xFFFFFF,l)); if (j<2) { frontp[j][i].x=x*160; frontp[j][i].y=j*W_(2.2f); frontp[j][i].z=W_(2.6f); frontc[j][i]=halfc(litc(0xFFFFFF,22-j*8)); } }
	int n=0; for (int e=0;e<2;e++) for (int i=0;i<4;i++) for (int j=0;j<3;j++,n++) { int g=e?1:-1; s32 x=g*(W_(10.4f)+j*W_(2.7f)),z=W_(9.8f)-j*W_(1.1f),y=-i*W_(3.3f); int a=g*51; s32 c=icos(a),s=isin(a); for (int k=0;k<6;k++) { s32 u=(k&1?1:-1)*W_(1.6f),w=k<4?-W_(1.02f):W_(1.02f); if (k>3) u=-g*W_(1.6f); V3* v=&ampp[n][k]; v->x=x+((ms(c,u)+ms(s,w))>>12); v->z=z+((ms(-s,u)+ms(c,w))>>12); v->y=y-((k<4?k&2:k&1)?0:W_(3.2f)); } ampside[n]=g; }
	for (int i=0;i<4;i++,n++) { static const s16 bx[4]={-W_(8.25f),-W_(4.95f),W_(4.95f),W_(8.25f)}; for (int k=0;k<6;k++) { V3* v=&ampp[n][k]; v->x=bx[i]+(k&1?W_(1.7f):-W_(1.7f)); v->z=W_(13.4f); v->y=k&2?0:-W_(3.4f); } ampside[n]=0; } amps_in(); sun((Sun){{41,20,46},{204,128,107},{0,0,0}}); backs(); }
static void stage(void) { shade4(0,0,0,320,130,0x0A0406,0x260C22); fill(0x0C0A14); for (int k=0;k<55;k++) { u32 c=(&deckc[0][0])[k]; if (k&1) c+=(u32)(shake>>9)*0x10101; (&deckw[0][0])[k]=c; } mesh(&deckp[0][0],&deckw[0][0],11,5,11,1,-60,t_board); mesh(&frontp[0][0],&frontc[0][0],11,2,11,1,-30,t_board);
	s32 at[3]; seen_(0,0,0,at); for (int n=0;n<AMPS;n++) { s32 o[3]; seen_(ampp[n][0].x,ampp[n][0].y,ampp[n][0].z,o); if (o[2]<200||ab(o[0])>o[2]+700) continue; int in=(ms(shake,n/3&1?7:4)>>12)+1; V3* v=av[ab_][n]; s16 mz=((v[0].z+v[3].z)>>1)-8-in*2; v[6].z=v[13].z=mz; mesh_job(v,20,af[n],ann[n],cam.m,at,HOW_BOTH,0,0); }
	/* the frame above */ for (int e=0;e<2;e++) for (int i=0;i<6;i++) { s32 c[4][3]; for (int k=0;k<4;k++) { c[k][0]=(i+(k&1))*W_(5.36f)-W_(16.1f); c[k][1]=k&2?-W_(12.35f):-W_(13.85f); c[k][2]=W_(7)+e*W_(1.4f); } pane(c,13,e?0x181418:0x605860); }
	for (int e=0;e<4;e++) { s32 x=(e&2?W_(15.6f):-W_(15.6f))+(e&1)*W_(.9f); s32 a[3]={x,-W_(13.8f),W_(7)},b[3]={x,0,W_(7)}; line(a,b,W_(.08f),0x9C949C); } }
/* ---- the inside of the mouth ---- */
static void bowl(void) { static V3 v[7][13],t[3][9]; static u32 c[7][13],k[3][9]; if (!c[0][0]) { for (int j=0;j<7;j++) for (int i=0;i<13;i++) { int a=(i-6)*62+256,b=(j-3)*70; s32 r=W_(10)+(i*7+j*5)%4*12; v[j][i].x=((icos(a)*icos(b)>>12)*r)>>12; v[j][i].y=-((isin(b)*r)>>12); v[j][i].z=(((isin(a)*icos(b)>>12)*r)>>12)-160; c[j][i]=halfc(litc(0xFFFFFF,28+j*2-ab(i-6)*3/2)); } for (int j=0;j<3;j++) for (int i=0;i<9;i++) { int a=i*64; t[j][i].x=-(icos(a)*W_(5.6f))>>12; t[j][i].y=W_(7.6f)-((isin(a)*W_(3.5f))>>12); t[j][i].z=-W_(3)+j*W_(5); k[j][i]=litc(0x7864A8,16+((isin(a)*20)>>12)); } }
	mesh(&v[0][0],&c[0][0],13,7,13,0,-60,t_cloth); mesh(&t[0][0],&k[0][0],9,3,9,0,-20,t_cloth); }
