/* lists.h : the faces that are seen, sorted by depth, and the palettes they are drawn with. Part of 32x.h */
#ifndef MAXCEL
#define MAXCEL 450 /* more of them, past what the back picture has room for */
#endif
#define FBCEL ((Cel*)0x04011A00) /* behind the 224 lines of the picture that is being made */
#define NFBCEL ((0x20000-0x11A00)/32)
#define OTN 1024
#define YOFF 8 /* the scenes are staged for 240 lines, the 32X shows the middle 224 */
enum { M_HOLES, M_SOLID, M_FLAT, M_ADD, M_DARK, M_QUARTER };
static Cel celmem[MAXCEL]; static int spilled,cels_peak;
_Static_assert(sizeof(Cel)==32,"cel");
static Cel *heads[OTN],*tails[OTN],*cp,*cend,*bg_first,*bg_last,*fg_first,*fg_last,*list_first;
#define FLAT_FLAGS 0x3F660020u
#define TEX_FLAGS 0x3FE60000u
#define SOLID 0x20
#define OPAQUE 0x1F001F00u
#define ADD(m) ((u32)((((m)-1)<<10)|0x380)*0x10001u) /* m/8 of the face, added to what is there */
#define HALFMIX 0x1F811F81u
#define DARKER 0x8F008F00u
#define QUARTER_DARKER 0x87008700u
#define DIMMED 0x03000300u
/* a look: what a face is made of */
typedef struct { u32 shifts,flags; const void *src,*plut; u32 pixc,pre0,pre1; } Look;
#define PRE0(h) ((u32)((h)-1)<<6|5)
#define LINE_(w) ((w)<8?8:((w)+3)/4*4)
#define PRE1(w) ((u32)(LINE_(w)/4-2)<<16|0x1000|((w)-1))
#define LG(n) ((n)==1?0:(n)==2?1:(n)==4?2:(n)==8?3:(n)==16?4:(n)==32?5:(n)==64?6:7)
#define TEXLOOK(w,h,flags,src,plut,mix) {LG(w)|LG(h)<<8,flags,src,plut,mix,PRE0(h),PRE1(w)}
/* plain colors that are made while it runs */
#define NCOL 1400
static u32 colmem[NCOL]; static int ncol;
static inline u32 c15(u32 c) { u32 v=(c&0xF8)<<7|(c>>6&0x3E0)|(c>>19&31); return v?v:1; } /* c: 0xBBGGRR */
static inline const u32* color(u32 c) { u32* p=&colmem[ncol<NCOL-1?ncol++:ncol]; u32 v=c15(c); *p=v<<16|v; return p; }
static inline void rec(u32* r,u32 ix,const u32* c) { r[0]=ix; r[1]=0; r[2]=FLAT_FLAGS; r[3]=(u32)c; r[4]=(u32)c; r[5]=OPAQUE; r[6]=0x16; r[7]=0x1000; }
static inline void rec_look(u32* r,u32 ix,const Look* k) { r[0]=ix; r[1]=k->shifts; r[2]=k->flags; r[3]=(u32)k->src; r[4]=(u32)k->plut; r[5]=k->pixc; r[6]=k->pre0; r[7]=k->pre1; }
#define TWO 0x10000 /* seen from both sides */
#define IX(a,b,c,d) ((a)|(b)<<8|(c)<<16|(u32)(d)<<24)

/* ---- the scene's 256 colors ---- */
static const u8* map8; /* 15-bit color (red on top) to the nearest of them */
static u16 pal15[256]; /* and back */

/* a face's own palette in the scene's colors, made when first used. 0 is a hole. A palette of an added face keeps 16 full colors instead */
#define NSLOT 512
static struct { u32 key; } skey[NSLOT]; static union { u8 b[32]; u16 w[16]; } slot_[NSLOT] __attribute__((aligned(4))); static int nslot;
static void pals_clear(void) { for (int i=0;i<NSLOT;i++) skey[i].key=0; nslot=0; }
static const void* pal_for(const u16* p,int add) { u32 key=(u32)p|(u32)add<<28; u32 h=((u32)p>>5^(u32)p>>14^add*37)&(NSLOT-1); for (;;) { if (skey[h].key==key) return &slot_[h]; if (!skey[h].key) break; h=(h+1)&(NSLOT-1); }
	if (nslot>=NSLOT-64) return &slot_[h]; /* full: not expected */
	nslot++; skey[h].key=key;
	if (add&&add<9) for (int i=0;i<16;i++) { u32 c=p[i]; int r=(c>>10&31)*add>>3,g=(c>>5&31)*add>>3,b=(c&31)*add>>3; slot_[h].w[i]=c?r<<10|g<<5|b:0; }
	else for (int i=0;i<32;i++) { u32 c=p[i]; slot_[h].b[i]=c?map8[add==9?c>>2&0x1CE7:c&32767]:0; }
	return &slot_[h]; }
static inline int mode_of(u32 pixc,int solid,int* add) { *add=0; if (pixc==DIMMED) { *add=9; return M_HOLES; } if (pixc==OPAQUE||pixc==HALFMIX) return solid?M_SOLID:M_HOLES; if ((pixc&0x3FF)==0x380) { *add=((pixc>>10)&7)+1; return M_ADD; } if (pixc==DARKER) return M_DARK; if (pixc==QUARTER_DARKER) return M_QUARTER; *add=1; return M_ADD; }
/* what a face is made of, into its place in the list */
static inline void dress(Cel* c,u32 flags,const void* src,const void* plut,u32 pixc,u32 pre0,u32 pre1) {
	if (flags==FLAT_FLAGS) { u32 v=*(const u16*)plut; c->w=map8[v&32767]; c->mode=M_FLAT; return; }
	int add,m=mode_of(pixc,flags&SOLID,&add); c->mode=m; c->src=src; c->w=(pre1&0x7FF)+1; c->h=((pre0>>6)&0x3FF)+1; c->pal=m==M_DARK||m==M_QUARTER?(const void*)plut:pal_for(plut,add); }

static inline int space_for(int n) { if (cp+n<cend) return 1; if (spilled) return 0; spilled=1; cp=celmem; cend=celmem+MAXCEL; return cp+n<cend; }
static inline void emit_(const u32* f,int n,const Pt* v,int bias) { if (!space_for(n)) return; cp=quads(f,n,v,cp,bias); }
static Cel* cel_new(void) { if (!space_for(1)) return cp-1; Cel* c=cp; cp+=1; return c; }
static void bg_add(Cel* c) { if (bg_last) bg_last->next=c; else bg_first=c; bg_last=c; c->next=0; }
static void fg_add(Cel* c) { if (fg_last) fg_last->next=c; else fg_first=c; fg_last=c; c->next=0; }
static int half; /* this page is drawn with half as many lines, each shown twice */
static inline void box_(Cel* c,int x,int y,int w,int h) { y-=YOFF; c->x[0]=c->x[3]=x<<4; c->x[1]=c->x[2]=(x+w)<<4; c->y[0]=c->y[1]=(y<<4)>>half; c->y[2]=c->y[3]=((y+h)<<4)>>half; }
/* a picture straight on the screen: at x, y, so wide and so high */
static void rect(Cel* c,const Look* k,int x,int y,int w,int h,int tw,int th) { dress(c,k->flags,k->src,k->plut,k->pixc,k->pre0,k->pre1); c->w=tw; c->h=th; box_(c,x,y,w,h); }
static void flat_rect(Cel* c,int x,int y,int w,int h,u32 col) { c->mode=M_FLAT; c->w=map8[c15(col)]; box_(c,x,y,w,h); }
static void list_begin(void) { { int used=spilled?NFBCEL+(int)(cp-celmem):cp?(int)(cp-FBCEL):0; if (used>cels_peak) cels_peak=used; } spilled=0; cp=FBCEL; cend=cp+NFBCEL; ncol=0; bg_first=bg_last=fg_first=fg_last=0; for (int i=0;i<OTN;i++) heads[i]=0; eye(); }
static Cel* list_end(void) { Cel *first=bg_first,*last=bg_last; for (int z=OTN-1;z>=0;z--) if (heads[z]) { if (last) last->next=heads[z]; else first=heads[z]; last=tails[z]; }
	if (fg_first) { if (last) last->next=fg_first; else first=fg_first; last=fg_last; } if (!first) { Cel* c=cel_new(); flat_rect(c,0,0,320,240,0); first=last=c; } last->next=0; return first; }

/* ---- corners and faces ---- */
static void __attribute__((optimize("O3"))) xform(const s32* v,s32 n,const s32* t,Pt* out) { const s32* m=mi; const s32 near_=mnear;
	for (;n>0;n--,v+=3,out++) { s32 x=v[0]+t[0],y=v[1]+t[1],z=v[2]+t[2];
		s32 X=(s32)(((s64)m[0]*x+(s64)m[1]*y+(s64)m[2]*z)>>12),Y=(s32)(((s64)m[3]*x+(s64)m[4]*y+(s64)m[5]*z)>>12),Z=(s32)(((s64)m[6]*x+(s64)m[7]*y+(s64)m[8]*z)>>12); /* with 4 bits behind the point */
		int code=0; s32 sx=0,sy=0; if (Z<90*16) code=16; if (Z>=16) { s32 q=div32(near_<<16,Z); sx=(s32)(((s64)X*q)>>16); sy=(s32)(((s64)Y*q)>>16); }
		sx+=2560; sy+=1920; if (sx<0) code|=1; if (sx>5120) code|=2; if (sy<128) code|=4; if (sy>3712) code|=8;
		if (code&15) { sx=cut(sx,-0x3C00,0x5000); sy=cut(sy,-0x3C00,0x5000); }
		out->x=sx; out->y=sy; Z>>=4; out->z=Z>32000?32000:Z<-32000?-32000:Z; out->code=code; } }
/* a face: 4 corner numbers, log2 width and height of its picture, flags, picture, palette, mix, two words that say what the picture is */
static Cel* __attribute__((optimize("O3"))) quads(const u32* f,s32 n,const Pt* v,Cel* cel,s32 bias) {
	for (;n>0;n--,f+=8) { u32 ix=f[0]; const Pt *a=v+(ix&255),*b=v+(ix>>8&255),*c=v+(ix>>16&255),*d=v+(ix>>24);
		if (a->code&b->code&c->code&d->code&15) continue; if ((a->code|b->code|c->code|d->code)&16) continue;
		if (((c->x-a->x)>>1)*(d->y-b->y)-((c->y-a->y)>>1)*(d->x-b->x)>=0&&!(f[1]&TWO)) continue;
		s32 z=(bias+((a->z+b->z+c->z+d->z)>>5))>>1; if (z<0) z=0; if (z>=OTN) z=OTN-1;
		dress(cel,f[2],(const void*)f[3],(const void*)f[4],f[5],f[6],f[7]);
		cel->x[0]=a->x; cel->x[1]=b->x; cel->x[2]=c->x; cel->x[3]=d->x; { const int h=half; cel->y[0]=(a->y-YOFF*16)>>h; cel->y[1]=(b->y-YOFF*16)>>h; cel->y[2]=(c->y-YOFF*16)>>h; cel->y[3]=(d->y-YOFF*16)>>h; }
		cel->next=heads[z]; heads[z]=cel; if (!cel->next) tails[z]=cel; cel++; }
	return cel; }

/* ---- the palettes that tint a picture ---- */
#define NPAL 900
static u16 palmem[NPAL+1][16]; static int npal; static struct { u32 key; const u16* p; } palmap[512];
/* pal i = picture's color i in the light v (128 leaves it as it is) */
static const u16* tint_new(const u8 (*rgb)[3],u32 v) { u16* p=palmem[npal<NPAL-1?npal++:npal]; for (int i=0;i<16;i++) { int r=cut(rgb[i][0]*(v&255)>>7,0,255),g=cut(rgb[i][1]*(v>>8&255)>>7,0,255),b=cut(rgb[i][2]*(v>>16&255)>>7,0,255); u32 q=(r>>3)<<10|(g>>3)<<5|(b>>3); p[i]=q?q:1; } return p; }
/* a palette with holes: 0 stays a hole, i is i/15 of the color c (0xBBGGRR) */
static const u16* shades(u32 c) { c&=0xF0F0F0; u32 key=c|0x2000000; int h=(key^key>>9^key>>17)&511; for (int n=0;n<64&&palmap[h].key;n++,h=(h+1)&511) if (palmap[h].key==key) return palmap[h].p; if (palmap[h].key||npal>=NPAL-1) return palmem[NPAL-1]; u16* p=palmem[npal++]; c|=c>>4&0x0F0F0F; for (int i=0;i<16;i++) { int r=cut((c&255)*i/15,0,255),g=cut((c>>8&255)*i/15,0,255),b=cut((c>>16&255)*i/15,0,255); u32 q=(r>>3)<<10|(g>>3)<<5|(b>>3); p[i]=i?(q?q:1):0; } palmap[h].key=key; palmap[h].p=p; return p; }
