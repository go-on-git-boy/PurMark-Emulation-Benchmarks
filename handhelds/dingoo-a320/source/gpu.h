/* gpu.h : draws the list of surfaces into the picture, all in software: flat and soft-shaded triangles and four-corners, textured ones with 16 or 256 colours, four ways of seeing through, lines and boxes.
   The list has the form the scenes were written for (the PlayStation's commands), the picture is 320 by 240 in 16 bits (565). Whole numbers only. */
#define WIDE_ 320
#define HIGH_ 240
static u16 frame_[WIDE_*HIGH_] __attribute__((aligned(32)));
static u16 vram[512*1024]; /* the store of pictures and colour lists, as the loader fills it */
static void load(int x,int y,int w,int h,const void* p) { const u16* q=p; for (int j=0;j<h;j++) for (int i=0;i<w;i++) vram[(y+j)*1024+x+i]=*q++; }
#define SEEN 0x20000u  /* a point that isn't there */
#define THROUGH 0x10000u /* a point that may be seen through */
static inline u32 to565(u32 r,u32 g,u32 b) { return r<<11|g<<5|b; } /* 5, 6, 5 bits */

/* ---- pages of texture, unpacked to one byte a point the first time they are used ---- */
#define NPAGE 12
static u8 pages[NPAGE][256*256]; static int page_key[NPAGE],npage;
static const u8* page(u32 tp) { int key=(tp&0x1F)|(tp>>7&3)<<5; for (int i=0;i<npage;i++) if (page_key[i]==key) return pages[i]; if (npage>=NPAGE) npage=0; u8* o=pages[npage]; page_key[npage++]=key; const u16* v=vram+((tp>>4&1)*256)*1024+(tp&15)*64; int eight=(tp>>7&3)==1;
	for (int y=0;y<256;y++) for (int x=0;x<256;x++) o[y*256+x]=eight?v[y*1024+(x>>1)]>>(x&1)*8&255:v[y*1024+(x>>2)]>>(x&3)*4&15; return pages[npage-1]; }
static const u8* film_page; /* the picture of the film that is shown now: 160 by 112 of 256 colours, rows 256 apart */

/* ---- colour lists: as they are, and in every light that is asked for ---- */
typedef struct { u32 key; int has,holes; u32 c[256]; } Raw; static Raw raws[32];
static const Raw* raw(u32 clut,int n) { u32 key=clut+1; Raw* r=&raws[(clut^clut>>6)&31]; if (r->key==key) return r; r->key=key; r->has=0; r->holes=0; const u16* p=vram+(clut>>6)*1024+(clut&63)*16; for (int i=0;i<n;i++) { u32 c=p[i],v=SEEN; if (!c) r->holes=1; else { u32 g=c>>5&31; v=to565(c&31,g<<1|g>>4,c>>10&31); if (c&0x8000) { v|=THROUGH; r->has=1; } } r->c[i]=v; } return r; }
#define NLIT 4096
static struct { u32 key; u32 c[16]; } lits[NLIT];
/* light: 5 bits each of red, green, blue; 16 leaves a colour as it is */
static const u32* lit(u32 clut,u32 q) { u32 key=(clut<<15|q)+1; u32 h=(q^q>>5^clut*97^q>>9)&(NLIT-1); if (lits[h].key==key) return lits[h].c; lits[h].key=key; const Raw* s=raw(clut,16); u32 mr=q>>10,mg=q>>5&31,mb=q&31;
	for (int i=0;i<16;i++) { u32 c=s->c[i]; if (c&SEEN) { lits[h].c[i]=c; continue; } u32 r=(c>>11&31)*mr>>4,g=(c>>5&63)*mg>>4,b=(c&31)*mb>>4; if (r>31) r=31; if (g>63) g=63; if (b>31) b=31; lits[h].c[i]=to565(r,g,b)|(c&THROUGH); } return lits[h].c; }
#define LIGHT(r,g,b) ((u32)((r)>>3)<<10|(u32)((g)>>3)<<5|(u32)((b)>>3))
#define NEUTRAL (16<<10|16<<5|16)

/* ---- the ways of seeing through: half of both, added, taken away, a quarter added ---- */
static inline u32 add_(u32 a,u32 b) { u32 t=a+b,k=(a^b^t)&0x10820; return ((t-k)|(k-((k&0x10020)>>5)-((k&0x800)>>6)))&0xFFFF; }
static inline __attribute__((always_inline)) u32 mix_(u32 under,u32 over,const int how) { if (how==0) return (under&over)+(((under^over)&0xF7DE)>>1); if (how==1) return add_(under,over); if (how==2) return add_(under^0xFFFF,over)^0xFFFF; return add_(under,(over>>2)&0x39E7); }

/* ---- triangles ---- */
typedef struct { s32 x,y,r,g,b,u,v; } Vert;
typedef struct { s32 dx,dy; } Grad;
typedef struct { const u8* tex; const u32* pal; u32 clut; int how,holes; u32 colour; Grad r,g,b,u,v; Vert o; } Prim;
enum { FLAT,SHADED,TEX,TEXSHADED };
#define FOUR(B) { while (m>=4) { B B B B m-=4; } while (m) { B m--; } }
static inline void fill_(u16* o,int n,u32 c) { u32 w=c|c<<16; if ((u32)o&2) { *o++=c; n--; } while (n>=8) { u32* d=(u32*)o; d[0]=w; d[1]=w; d[2]=w; d[3]=w; o+=8; n-=8; } while (n-->0) *o++=c; }
#define SH (to565((u32)r>>15&31,(u32)g>>14&63,(u32)b>>15&31))
/* added light, two points at once; full is full (the lowest bit of green may be one less) */
static inline u32 add2_(u32 a,u32 b) { const u32 M=0x84108410u; u32 sum=(a&~M)+(b&~M),c=((a&b)|((a|b)&sum))&M; return (sum^((a^b)&M))|(c-(c>>4))|c; }
static inline void glow_(u16* o,int n,s32 r,s32 g,s32 b,s32 dr,s32 dg,s32 db) { if ((u32)o&2) { u32 c=SH; *o=add_(*o,c); o++; n--; } dr*=4; dg*=4; db*=4; for (;n>=4;n-=4,o+=4,r+=dr,g+=dg,b+=db) { u32 c=SH; if (c) { c|=c<<16; u32* d=(u32*)o; d[0]=add2_(d[0],c); d[1]=add2_(d[1],c); } } if (n>0) { u32 c=SH; do { *o=add_(*o,c); o++; } while (--n); } }
#define BY4(HOW) { for (;n>0;n-=4,r+=dr,g+=dg,b+=db) { u32 c=SH; if (!c&&HOW!=0) { o+=4; continue; } o[0]=mix_(o[0],c,HOW); if (n>1) o[1]=mix_(o[1],c,HOW); if (n>2) o[2]=mix_(o[2],c,HOW); if (n>3) o[3]=mix_(o[3],c,HOW); o+=4; } }
#define BY2(HOW) { for (;n>0;n-=2,r+=dr,g+=dg,b+=db) { u32 c=SH; if (!c&&HOW!=0) { o+=2; continue; } o[0]=mix_(o[0],c,HOW); if (n>1) o[1]=mix_(o[1],c,HOW); o+=2; } }
static inline __attribute__((always_inline)) void run_(const Prim* P,u16* o,int n,s32 r,s32 g,s32 b,s32 u,s32 v,s32 dr,s32 dg,s32 db,s32 du,s32 dv,const int kind,const int see) {
	if (kind==FLAT) { u32 c=P->colour; if (!see) { fill_(o,n,c); return; } switch (P->how) { case 0: do { *o=mix_(*o,c,0); o++; } while (--n); break; case 1: do { *o=mix_(*o,c,1); o++; } while (--n); break; case 2: do { *o=mix_(*o,c,2); o++; } while (--n); break; default: do { *o=mix_(*o,c,3); o++; } while (--n); } return; }
	if (kind==SHADED) { 
				/* the colour changes slowly: it is found once for 4 points, for 2 where it changes fast */
		if ((u32)(dr+(1<<13)|dg+(1<<13)|db+(1<<13))<(1u<<14)) { dr*=4; dg*=4; db*=4; if (!see) { for (;n>=4;n-=4,o+=4,r+=dr,g+=dg,b+=db) { u32 c=SH; o[0]=c; o[1]=c; o[2]=c; o[3]=c; } if (n) { u32 c=SH; do *o++=c; while (--n); } }
				else { if (P->how==1) glow_(o,n,r,g,b,dr/4,dg/4,db/4); else if (P->how==0) BY4(0) else if (P->how==2) BY4(2) else BY4(3) } return; }
		dr*=2; dg*=2; db*=2; if (!see) { for (;n>=2;n-=2,o+=2,r+=dr,g+=dg,b+=db) { u32 c=SH; o[0]=c; o[1]=c; } if (n) *o=SH; } else { if (P->how==1) BY2(1) else if (P->how==0) BY2(0) else if (P->how==2) BY2(2) else BY2(3) } return; }
	const u8* tex=P->tex;
	#define AT tex[((v>>4)&0xFF00)|((u>>12)&0xFF)]
	#define DRAW(HOW) FOUR({ u32 c=pal[AT]; if (!(c&SEEN)) { if (see&&(c&THROUGH)) *o=mix_(*o,c&0xFFFF,HOW); else *o=c; } o++; u+=du; v+=dv; })
	/* nothing to leave out and nothing to see through: the short way */
	#define SOLID_ FOUR({ *o++=pal[AT]; u+=du; v+=dv; })
	if (kind==TEX) { const u32* pal=P->pal; int m=n; if (!see&&!P->holes) SOLID_ else if (!see) DRAW(0) else if (P->how==0) DRAW(0) else if (P->how==1) DRAW(1) else if (P->how==2) DRAW(2) else DRAW(3) return; }
	while (n>0) { int m=n>32?32:n; s32 h=m>>1; u32 cr=(r+dr*h)>>15,cg=(g+dg*h)>>15,cb=(b+db*h)>>15; const u32* pal=lit(P->clut,(cr&31)<<10|(cg&31)<<5|(cb&31)); n-=m; r+=dr*m; g+=dg*m; b+=db*m;
		if (!see&&!P->holes) SOLID_ else if (!see) DRAW(0) else if (P->how==0) DRAW(0) else if (P->how==1) DRAW(1) else if (P->how==2) DRAW(2) else DRAW(3) } }
static inline __attribute__((always_inline)) void span(const Prim* P,u16* o,int n,int x,int y,const int kind,const int see) {
	s32 ex=x-P->o.x,ey=y-P->o.y,r=0,g=0,b=0,u=0,v=0;
	if (kind==SHADED||kind==TEXSHADED) { r=(P->o.r<<12)+P->r.dx*ex+P->r.dy*ey; g=(P->o.g<<12)+P->g.dx*ex+P->g.dy*ey; b=(P->o.b<<12)+P->b.dx*ex+P->b.dy*ey; }
	if (kind==TEX||kind==TEXSHADED) { u=(P->o.u<<12)+P->u.dx*ex+P->u.dy*ey+(1<<10); v=(P->o.v<<12)+P->v.dx*ex+P->v.dy*ey+(1<<10); }
	run_(P,o,n,r,g,b,u,v,P->r.dx,P->g.dx,P->b.dx,P->u.dx,P->v.dx,kind,see); }
#define TRI(NAME,KIND,SEE) static void NAME(const Prim* P,const Vert* a,const Vert* b,const Vert* c) { \
	int y=a->y,end=c->y; s32 lx=a->x<<16,ld=((c->x-a->x)<<16)/(c->y-a->y); if (y<0) { lx-=ld*y; y=0; } if (end>HIGH_) end=HIGH_; \
	for (int half=0;half<2;half++) { const Vert *p=half?b:a,*q=half?c:b; int e=q->y<end?q->y:end; if (q->y==p->y||y>=e) continue; s32 sd=((q->x-p->x)<<16)/(q->y-p->y),sx=(p->x<<16)+sd*(y-p->y); \
		for (;y<e;y++,lx+=ld,sx+=sd) { int x0=(lx+0xFFFF)>>16,x1=(sx+0xFFFF)>>16; if (x0>x1) { int t=x0; x0=x1; x1=t; } if (x0<0) x0=0; if (x1>WIDE_) x1=WIDE_; if (x0<x1) span(P,frame_+y*WIDE_+x0,x1-x0,x0,y,KIND,SEE); } } }
TRI(tri_flat,FLAT,0) TRI(tri_flat_s,FLAT,1) TRI(tri_shaded,SHADED,0) TRI(tri_shaded_s,SHADED,1) TRI(tri_tex,TEX,0) TRI(tri_tex_s,TEX,1) TRI(tri_both,TEXSHADED,0) TRI(tri_both_s,TEXSHADED,1)
static void (*const TRIS[8])(const Prim*,const Vert*,const Vert*,const Vert*)={tri_flat,tri_flat_s,tri_shaded,tri_shaded_s,tri_tex,tri_tex_s,tri_both,tri_both_s};
static void triangle(Prim* P,const Vert* a,const Vert* b,const Vert* c,int kind,int see) {
	const Vert* t; if (b->y<a->y) { t=a; a=b; b=t; } if (c->y<a->y) { t=a; a=c; c=t; } if (c->y<b->y) { t=b; b=c; c=t; }
	if (c->y<=0||a->y>=HIGH_||c->y==a->y||c->y-a->y>511) return;
	s32 lo=a->x<b->x?a->x:b->x,hi=a->x>b->x?a->x:b->x; if (c->x<lo) lo=c->x; if (c->x>hi) hi=c->x; if (hi<=0||lo>=WIDE_||hi-lo>1023) return;
	s32 x1=b->x-a->x,y1=b->y-a->y,x2=c->x-a->x,y2=c->y-a->y,A=x1*y2-x2*y1; if (!A) return;
	P->o=*a;
	#define GRAD_(f) { s32 f1=b->f-a->f,f2=c->f-a->f,nx=f1*y2-f2*y1,ny=f2*x1-f1*x2; P->f.dx=nx<(1<<18)&&nx>-(1<<18)?nx*4096/A:(nx/A)*4096+(nx%A)*64/A*64; P->f.dy=ny<(1<<18)&&ny>-(1<<18)?ny*4096/A:(ny/A)*4096+(ny%A)*64/A*64; }
	if (kind==SHADED||kind==TEXSHADED) { GRAD_(r) GRAD_(g) GRAD_(b) }
	if (kind==TEX||kind==TEXSHADED) { GRAD_(u) GRAD_(v) }
	TRIS[kind*2+see](P,a,b,c); }

/* an upright box of a picture (most things that always look at the eye): row by row, without the two triangles */
static inline __attribute__((always_inline)) void upright_(const Prim* P,const Vert* a,const Vert* d,const int see,const int how) { if (d->y<a->y) { const Vert* t=a; a=d; d=t; } s32 w=d->x-a->x,h=d->y-a->y; if (h<0||h>511||w>1023||w<-1023||!w||!h) return; s32 x0=a->x,x1=d->x; if (w<0) { x0=d->x; x1=a->x; } s32 du=((d->u-a->u)<<12)/w,dv=((d->v-a->v)<<12)/h,u0=(a->u<<12)+du*(x0-a->x)+(1<<10),v=(a->v<<12)+(1<<10),y=a->y,e=d->y; if (x0<0) { u0-=du*x0; x0=0; } if (x1>WIDE_) x1=WIDE_; if (y<0) { v-=dv*y; y=0; } if (e>HIGH_) e=HIGH_; if (x0>=x1) return;
	const u32* pal=P->pal; for (;y<e;y++,v+=dv) { const u8* row=P->tex+((v>>4)&0xFF00); u16* o=frame_+y*WIDE_+x0; s32 u=u0; int m=x1-x0; FOUR({ u32 c=pal[row[(u>>12)&0xFF]]; if (!(c&SEEN)) { if (see&&(c&THROUGH)) *o=mix_(*o,c&0xFFFF,how); else *o=c; } o++; u+=du; }) } }
static void upright(const Prim* P,const Vert* a,const Vert* d,int see) { if (!see) upright_(P,a,d,0,0); else if (P->how==1) upright_(P,a,d,1,1); else if (P->how==0) upright_(P,a,d,1,0); else if (P->how==2) upright_(P,a,d,1,2); else upright_(P,a,d,1,3); }

/* a four-corner in one go: the four edges note the left and the right end of every row, then each row is one run. Half as many runs as with two triangles */
typedef struct { s32 x,r,g,b,u,v; } End;
static End left[HIGH_],right_[HIGH_];
static inline __attribute__((always_inline)) void four_(const Prim* P,const Vert* v,const int kind,const int see) {
	const int shade=kind==SHADED||kind==TEXSHADED,skin=kind==TEX||kind==TEXSHADED; static const u8 ring[5]={0,1,3,2,0};
	int top=v[0].y,low=v[0].y; s32 lo=v[0].x,hi=v[0].x; for (int i=1;i<4;i++) { if (v[i].y<top) top=v[i].y; if (v[i].y>low) low=v[i].y; if (v[i].x<lo) lo=v[i].x; if (v[i].x>hi) hi=v[i].x; }
	if (hi<=0||lo>=WIDE_||low<=0||top>=HIGH_||hi-lo>1023||low-top>511) return; if (top<0) top=0; if (low>HIGH_) low=HIGH_;
	for (int y=top;y<low;y++) { left[y].x=0x7FFFFFFF; right_[y].x=-0x7FFFFFFF; }
	for (int i=0;i<4;i++) { const Vert *p=&v[ring[i]],*q=&v[ring[i+1]]; if (p->y>q->y) { const Vert* t=p; p=q; q=t; } int y=p->y,e=q->y; if (y==e||y>=HIGH_||e<=0) continue; s32 h=e-y;
		End c={p->x<<16,0,0,0,0,0},d={((q->x-p->x)<<16)/h,0,0,0,0,0};
		if (shade) { c.r=p->r<<12; c.g=p->g<<12; c.b=p->b<<12; d.r=((q->r-p->r)<<12)/h; d.g=((q->g-p->g)<<12)/h; d.b=((q->b-p->b)<<12)/h; }
		if (skin) { c.u=(p->u<<12)+(1<<10); c.v=(p->v<<12)+(1<<10); d.u=((q->u-p->u)<<12)/h; d.v=((q->v-p->v)<<12)/h; }
		if (y<0) { c.x-=d.x*y; if (shade) { c.r-=d.r*y; c.g-=d.g*y; c.b-=d.b*y; } if (skin) { c.u-=d.u*y; c.v-=d.v*y; } y=0; } if (e>HIGH_) e=HIGH_;
		for (;y<e;y++) { End* l=&left[y]; if (c.x<l->x) { l->x=c.x; if (shade) { l->r=c.r; l->g=c.g; l->b=c.b; } if (skin) { l->u=c.u; l->v=c.v; } } End* r=&right_[y]; if (c.x>r->x) { r->x=c.x; if (shade) { r->r=c.r; r->g=c.g; r->b=c.b; } if (skin) { r->u=c.u; r->v=c.v; } }
			c.x+=d.x; if (shade) { c.r+=d.r; c.g+=d.g; c.b+=d.b; } if (skin) { c.u+=d.u; c.v+=d.v; } } }
	for (int y=top;y<low;y++) { const End *l=&left[y],*r=&right_[y]; if (l->x>r->x) continue; int x0=(l->x+0xFFFF)>>16,x1=(r->x+0xFFFF)>>16; if (x0>=x1) continue; int w=x1-x0,skip=0; if (x0<0) { skip=-x0; x0=0; } if (x1>WIDE_) x1=WIDE_; if (x0>=x1) continue;
		s32 cr=0,cg=0,cb=0,u=0,vv=0,dr=0,dg=0,db=0,du=0,dv=0;
		if (shade) { dr=(r->r-l->r)/w; dg=(r->g-l->g)/w; db=(r->b-l->b)/w; cr=l->r+dr*skip; cg=l->g+dg*skip; cb=l->b+db*skip; }
		if (skin) { du=(r->u-l->u)/w; dv=(r->v-l->v)/w; u=l->u+du*skip; vv=l->v+dv*skip; }
		run_(P,frame_+y*WIDE_+x0,x1-x0,cr,cg,cb,u,vv,dr,dg,db,du,dv,kind,see); } }
#define QUAD(NAME,KIND,SEE) static void NAME(const Prim* P,const Vert* v) { four_(P,v,KIND,SEE); }
QUAD(q_flat,FLAT,0) QUAD(q_flat_s,FLAT,1) QUAD(q_shaded,SHADED,0) QUAD(q_shaded_s,SHADED,1) QUAD(q_tex,TEX,0) QUAD(q_tex_s,TEX,1) QUAD(q_both,TEXSHADED,0) QUAD(q_both_s,TEXSHADED,1)
static void (*const QUADS[8])(const Prim*,const Vert*)={q_flat,q_flat_s,q_shaded,q_shaded_s,q_tex,q_tex_s,q_both,q_both_s};

/* ---- the commands ---- */
static u32 state; /* the last page and way of seeing through */
#define SX(w) ((s32)((u32)(w)<<21)>>21)
#define SY(w) ((s32)((u32)(w)<<5)>>21)
static void setcolour(Vert* v,u32 c) { v->r=c&255; v->g=c>>8&255; v->b=c>>16&255; }
static inline u32 rgb565(u32 c) { return to565((c&255)>>3,(c>>8&255)>>2,(c>>16&255)>>3); }
static void polygon(const u32* p) { u32 code=p[0]>>24; int shaded=code&0x10,quad=code&8,textured=code&4,see=code>>1&1,n=quad?4:3; Vert v[4]; Prim P; const u32* q=p+1; u32 clut=0,tp=0;
	for (int i=0;i<n;i++) { if (i==0||shaded) setcolour(&v[i],i?*q++:p[0]); else { v[i].r=v[0].r; v[i].g=v[0].g; v[i].b=v[0].b; } u32 xy=*q++; v[i].x=SX(xy); v[i].y=SY(xy); if (textured) { u32 t=*q++; v[i].u=t&255; v[i].v=t>>8&255; if (i==0) clut=t>>16; if (i==1) tp=t>>16; } }
	int kind=shaded?SHADED:FLAT;
	if (textured) { state=tp; P.clut=clut; P.holes=raw(clut,(tp&0x1FF)==0x1FF||(tp>>7&3)==1?256:16)->holes; if ((tp&0x1FF)==0x1FF) { P.tex=film_page; P.pal=raw(clut,256)->c; P.how=0; kind=TEX; } else { P.tex=page(tp); P.how=tp>>5&3;
				if (shaded) { u32 a=LIGHT(v[0].r,v[0].g,v[0].b); (void)a; int same=1; for (int i=1;i<n;i++) if ((u32)(v[i].r-v[0].r+10)>20u||(u32)(v[i].g-v[0].g+10)>20u||(u32)(v[i].b-v[0].b+10)>20u) same=0; if (same) { shaded=0; v[0].r=(v[0].r+v[1].r+v[2].r*2)>>2; v[0].g=(v[0].g+v[1].g+v[2].g*2)>>2; v[0].b=(v[0].b+v[1].b+v[2].b*2)>>2; } }
				if ((tp>>7&3)==1) { P.pal=raw(clut,256)->c; kind=TEX; } else if (shaded) kind=TEXSHADED; else { P.pal=code&1?raw(clut,16)->c:lit(clut,LIGHT(v[0].r,v[0].g,v[0].b)); kind=TEX; } }
		if (see&&kind==TEX&&!(raw(clut,(tp>>7&3)==1?256:16)->has)) see=0; }
	else { P.how=state>>5&3; if (!shaded) P.colour=rgb565(p[0]); }
	if (quad&&kind==TEX&&v[0].y==v[1].y&&v[2].y==v[3].y&&v[0].x==v[2].x&&v[1].x==v[3].x&&v[0].v==v[1].v&&v[2].v==v[3].v&&v[0].u==v[2].u&&v[1].u==v[3].u) { P.u.dx=0; upright(&P,&v[0],&v[3],see); return; }
	if (quad) QUADS[kind*2+see](&P,v); else triangle(&P,&v[0],&v[1],&v[2],kind,see); }
static void line(int x0,int y0,int x1,int y1,u32 c) { int dx=x1>x0?x1-x0:x0-x1,dy=y1>y0?y1-y0:y0-y1,sx=x1>x0?1:-1,sy=y1>y0?1:-1; if (dx>1023||dy>511) return; if ((x0<0&&x1<0)||(x0>=WIDE_&&x1>=WIDE_)||(y0<0&&y1<0)||(y0>=HIGH_&&y1>=HIGH_)) return; int e=dx-dy;
	for (;;) { if ((u32)x0<WIDE_&&(u32)y0<HIGH_) frame_[y0*WIDE_+x0]=c; if (x0==x1&&y0==y1) break; int f=e*2; if (f>-dy) { e-=dy; x0+=sx; } if (f<dx) { e+=dx; y0+=sy; } } }
static void box_(int x,int y,int w,int h,u32 c,int see,int how) { if (x<0) { w+=x; x=0; } if (y<0) { h+=y; y=0; } if (x+w>WIDE_) w=WIDE_-x; if (y+h>HIGH_) h=HIGH_-y; if (w<=0) return; for (;h-->0;y++) { u16* o=frame_+y*WIDE_+x; if (!see) { fill_(o,w,c); continue; } for (int n=w;n--;o++) *o=see?how==0?mix_(*o,c,0):how==1?mix_(*o,c,1):how==2?mix_(*o,c,2):mix_(*o,c,3):c; } }
static void command(const u32* p) { u32 code=p[0]>>24;
	if (code>=0x20&&code<0x40) polygon(p);
	else if ((code&0xE0)==0x40) line(SX(p[1]),SY(p[1]),SX(p[2]),SY(p[2]),rgb565(p[0]));
	else if ((code&0xE0)==0x60) { int textured=code&4,size=code>>3&3,see=code>>1&1; const u32* q=p+1; u32 xy=*q++,t=0; if (textured) t=*q++; int x=SX(xy),y=SY(xy),w=size==1?1:size==2?8:size==3?16:0,h=w; if (!size) { w=q[0]&0x3FF; h=q[0]>>16&0x1FF; }
		if (!textured) { box_(x,y,w,h,rgb565(p[0]),see,state>>5&3); return; } const u8* tex=page(state); const u32* pal=lit(t>>16,LIGHT(p[0]&255,p[0]>>8&255,p[0]>>16&255)); int how=state>>5&3;
		for (int j=0;j<h;j++) { if ((u32)(y+j)>=HIGH_) continue; const u8* s=tex+(((t>>8)+j)&255)*256; u16* o=frame_+(y+j)*WIDE_; for (int i=0;i<w;i++) { if ((u32)(x+i)>=WIDE_) continue; u32 c=pal[s[(t+i)&255]]; if (c&SEEN) continue; o[x+i]=see&&(c&THROUGH)?how==1?mix_(o[x+i],c&0xFFFF,1):mix_(o[x+i],c&0xFFFF,0):c; } } }
	else if (code==0x02) box_(p[1]&0xFFFF,p[1]>>16,p[2]&0xFFFF,p[2]>>16,rgb565(p[0]),0,0);
	else if (code==0xE1) state=p[0]&0x3FFF; }
