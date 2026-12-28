/* draw.h : the list is drawn into the 32X's frame, a byte a point. Each processor draws the lines from lo to hi: one the top of the picture, one the bottom, and the border between them follows who was done first.
   The frame does not take a 0 byte, so color 0 is never used */
#define LINE0 ((u8*)0x24000200)
static u8 darker8[256],quarter8[256];
/* what is there plus c, every one of the three colors held at its end */
static inline u32 plus15(u32 a,u32 b) { u32 s=(a&0x7BDE)+(b&0x7BDE); u32 k=s&0x8420; return (s|(k-(k>>5)))&0x7FFF; }
typedef struct { s32 y0,y1,x,dx,u,du,v,dv; } Edge;
#ifndef SMALL
#define SMALL 6
#endif
#define HW_DIV(q,n,d) do { *(volatile s32*)0xFFFFFF00=(d); *(volatile s32*)0xFFFFFF04=(n); q=*(volatile s32*)0xFFFFFF14; } while (0)
void span_solid(u8* to,int n,const u8* tex,u32 u,u32 v,u32 du,u32 dv,u32 mask,const u8* pal); void span_holes(u8* to,int n,const u8* tex,u32 u,u32 v,u32 du,u32 dv,u32 mask,const u8* pal);
static void __attribute__((optimize("O3"))) draw_cel(const Cel* c,int lo,int hi,const u16* over) {
	int x0=c->x[0],x1=c->x[1],x2=c->x[2],x3=c->x[3],y0=c->y[0],y1=c->y[1],y2=c->y[2],y3=c->y[3];
	int top=y0,bot=y0; if (y1<top) top=y1; if (y1>bot) bot=y1; if (y2<top) top=y2; if (y2>bot) bot=y2; if (y3<top) top=y3; if (y3>bot) bot=y3;
	int ya=(top+7)>>4,yb=(bot+7)>>4; if (ya<lo) ya=lo; if (yb>hi) yb=hi; if (ya>=yb) return;
	int mode=c->mode; u32 fc=c->w;
	/* a face only a few points across shows no picture: it gets the color of its middle */
	if (mode==M_SOLID) { int lo_=x0,hi_=x0; if (x1<lo_) lo_=x1; if (x1>hi_) hi_=x1; if (x2<lo_) lo_=x2; if (x2>hi_) hi_=x2; if (x3<lo_) lo_=x3; if (x3>hi_) hi_=x3; if (hi_-lo_<=SMALL*16&&bot-top<=SMALL*16) { int s=c->w<8?8:(c->w+3)&~3; fc=((const u8*)c->pal)[c->src[(c->h>>1)*s+(c->w>>1)]]; mode=M_FLAT; } }
	const int tex=mode!=M_FLAT;
	s32 uw=tex?((s32)c->w<<16)-1:0,vh=tex?((s32)c->h<<16)-1:0;
	const s32 X[5]={x0,x1,x2,x3,x0},Y[5]={y0,y1,y2,y3,y0},U[5]={0,uw,uw,0,0},V[5]={0,0,vh,vh,0};
	Edge e[4]; int ne=0;
	for (int i=0;i<4;i++) { int a=i,b=i+1; if (Y[a]>Y[b]) { a=i+1; b=i; } int l0=(Y[a]+7)>>4,l1=(Y[b]+7)>>4; if (l0<ya) l0=ya; if (l0>=l1||l0>=yb) continue;
		s32 dy=Y[b]-Y[a],q; HW_DIV(q,1<<22,dy); /* 4194304 / height in 16ths */
		Edge* g=&e[ne++]; s32 off=(l0<<4)+8-Y[a]; if (off<0) off=0; if (off>dy) off=dy; g->y0=l0; g->y1=l1;
		/* x in 16.16 of a point; u and v in 16.16 of the picture; all per line */
		s32 sx=(s32)(((s64)(X[b]-X[a])*q)>>10); g->x=(X[a]<<12)+(s32)((s64)sx*off); g->dx=sx<<4;
		if (tex) { s32 su=(s32)(((s64)(U[b]-U[a])*q)>>22),sv=(s32)(((s64)(V[b]-V[a])*q)>>22); /* per 16th */ g->u=U[a]+su*off; g->v=V[a]+sv*off; g->du=su<<4; g->dv=sv<<4; }
		else g->u=g->v=g->du=g->dv=0; }
	const u8* src=c->src; const u8* pb=c->pal; const u16* pw=c->pal; const int stride=c->w<8?8:(c->w+3)&~3; const u32 col=fc*0x0101;
	int lgs=-1; if (!(stride&(stride-1))) for (lgs=0;(1<<lgs)<stride;lgs++);
	for (int y=ya;y<yb;y++) {
		s32 xl=0x7FFFFFFF,xr=-0x7FFFFFFF,ul=0,ur=0,vl=0,vr=0;
		for (int i=0;i<ne;i++) { Edge* g=&e[i]; if (y<g->y0||y>=g->y1) continue; s32 x=g->x; if (x<xl) { xl=x; ul=g->u; vl=g->v; } if (x>xr) { xr=x; ur=g->u; vr=g->v; } g->x=x+g->dx; g->u+=g->du; g->v+=g->dv; }
		int a=(xl+0x7FFF)>>16,b=(xr+0x7FFF)>>16; if (a<0) a=0; if (b>320) b=320; int n=b-a; if (n<=0) continue;
		u8* p=LINE0+y*320+a;
		if (mode==M_FLAT) { if ((u32)p&1) { *p++=col; n--; } u16* w=(u16*)p; for (int k=n>>1;k;k--) *w++=col; if (n&1) *(u8*)w=col; continue; }
		s32 du=0,dv=0,u=ul,v=vl; int len=(xr-xl)>>16;
		if (len>0) { u32 r=over[len>1020?1020:len<2?1:len]; du=(s32)(((s64)(ur-ul)*r)>>16); dv=(s32)(((s64)(vr-vl)*r)>>16);
			s32 skip=(a<<16)+0x8000-xl; u+=(s32)(((s64)du*skip)>>16); v+=(s32)(((s64)dv*skip)>>16); }
		/* the ends stay inside the picture */
		{ s32 ue=u+du*(n-1),ve=v+dv*(n-1); if (u<0) u=0; if (u>uw) u=uw; if (v<0) v=0; if (v>vh) v=vh; if (ue<0||ue>uw) { ue=ue<0?0:uw; du=n>1?(s32)(((s64)(ue-u)*over[n-1>1020?1020:n-1<2?1:n-1])>>16):0; if (n==2) du=ue-u; } if (ve<0||ve>vh) { ve=ve<0?0:vh; dv=n>1?(s32)(((s64)(ve-v)*over[n-1>1020?1020:n-1<2?1:n-1])>>16):0; if (n==2) dv=ve-v; } }
#define TEXEL src[(v>>16)*stride+(u>>16)]
#define STEP_ u+=du; v+=dv;
		switch (mode) {
		case M_SOLID: if (lgs>=0) span_solid(p,n,src,u,(u32)v<<lgs,du,(u32)dv<<lgs,0xFFFF&~(stride-1),pb); else for (;n;n--,p++) { *p=pb[TEXEL]; STEP_ } break;
		case M_HOLES: if (lgs>=0) span_holes(p,n,src,u,(u32)v<<lgs,du,(u32)dv<<lgs,0xFFFF&~(stride-1),pb); else for (;n;n--,p++) { u32 q=pb[TEXEL]; if (q) *p=q; STEP_ } break;
		case M_ADD: /* every other point gets twice as much: a little light added to 256 colors would round away */
			{ int odd=((u32)p^y)&1; if (odd) { p++; u+=du; v+=dv; n--; } du<<=1; dv<<=1; for (;n>0;n-=2,p+=2) { u32 q=pw[TEXEL]; if (q) *p=map8[plus15(pal15[*p],plus15(q,q))]; STEP_ } } break;
		case M_DARK: for (;n;n--,p++) { if (TEXEL) *p=darker8[*p]; STEP_ } break;
		default: for (;n;n--,p++) { if (TEXEL) *p=quarter8[*p]; STEP_ } break; } } }
static void draw_list(const Cel* c,int lo,int hi,const u16* over) { for (;c;c=c->next) draw_cel(c,lo,hi,over); }
