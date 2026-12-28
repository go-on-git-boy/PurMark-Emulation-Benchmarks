/* neocd_dust.h : sparks, drops and dust: each pushes all others away. Places are 1/65536. Whole numbers only: make_neocd.py runs the same code on the computer to know the check number.
   Needs u8 s16 u16 u32 s32 */
#define MANY 96
#define MUL(a,b) mul_(a,b)
#ifdef __m68k__
static inline s32 mul_(s16 a,s16 b) { s32 r=a; __asm__("muls.w %1,%0":"+d"(r):"dm"(b):"cc"); return r; }
#else
static inline s32 mul_(s16 a,s16 b) { return (s32)a*b; }
#endif
typedef struct { s32 x,y,z,vx,vy,vz; s16 life; } Bit; static Bit bits[MANY]; static u8 alive[MANY]; static u16 nalive,turn_,step,part;
static u32 rs,check; static u16 rnd(void) { rs=rs*69069U+1; return rs>>16; }
static inline void mix(u16 v) { check=(check<<5|check>>27)^v; }
static const s16 FALL[4]={131,-393,-131,-459}; static const u8 PUSHERS[4]={1,1,2,1}; static u16 pushes[1024]; static s16 at_[MANY][3];
static inline u16 divide(u32 a,u16 b) {
#ifdef __m68k__
	__asm__("divu.w %1,%0":"+d"(a):"dm"(b):"cc"); return a;
#else
	return a/b;
#endif
}
static void pushes_fill(void) { u16 i; for (i=0;i<1024;i++) pushes[i]=divide(503316U+5*i+64,10*i+128); }
static void push(u16 pushers) { u16 n=nalive; if (!n||!pushers) return;
	for (u16 a=0;a<n;++a) { Bit* p=bits+alive[a]; at_[a][0]=p->x>>11; at_[a][1]=p->y>>11; at_[a][2]=p->z>>11; }
	/* only so many get pushed in each step, in turn, by that much more */
	u16 times=pushers==1?n:(n+pushers-1)>>1; for (u16 m=0;m<pushers;++m) { if (turn_>=n) turn_=0; u16 a=turn_++; Bit* p=bits+alive[a]; s16 x=at_[a][0],y=at_[a][1],z=at_[a][2]; s32 vx=0,vy=0,vz=0; const s16* q=at_[0]; for (u16 b=n;b;--b,q+=3) { s16 dx=q[0]-x; if ((u16)(dx+181)>362) continue; /* too far to push: no need to multiply */ s16 dy=q[1]-y; if ((u16)(dy+181)>362) continue; s16 dz=q[2]-z; if ((u16)(dz+181)>362) continue; u32 d=(u32)(MUL(dx,dx)+MUL(dy,dy)+MUL(dz,dz))>>5; if (d>1023) continue; s16 k=pushes[d]>>1; vx+=MUL(dx,k); vy+=MUL(dy,k); vz+=MUL(dz,k); } p->vx-=MUL(vx>>8,times); p->vy-=MUL(vy>>8,times); p->vz-=MUL(vz>>8,times); } }
static void dust(u16 part) {
	u16 most=part==3?72:96,every=part==3?1:part==1?2:4; if (every==1||!(step&(every-1))) for (u16 i=0;i<most;++i) if (bits[i].life<=0) { Bit* p=bits+i; s32 a=(s32)rnd()-32768,b=(s32)rnd()-32768; u16 c=rnd(); p->life=118; p->vx=a>>3; p->vz=b>>3; p->vy=0; if (part==0) { p->x=MUL(a>>1,60)+(3L<<16); p->y=(3L<<16)+MUL(c>>1,20); p->z=MUL(b>>1,60)+(6L<<16); p->vy=3277; } else if (part==1) { p->x=(rnd()&1?3L<<16:-(3L<<16))+a; p->y=104858; p->z=-(2L<<16)+MUL(rnd()>>1,80); p->vy=5243+(c>>3); p->vz=-6554; } else if (part==2) { p->x=MUL(a>>1,28); p->y=MUL(c>>1,18)+(3L<<16); p->z=(b<<3)+(4L<<16); } else { p->x=MUL((s16)(rnd()&3)*2-3,13107)*16+a; p->y=32768; p->z=12L<<16; p->vy=11141+(c>>3); } break; }
	nalive=0; for (u16 i=0;i<most;++i) { Bit* p=bits+i; if (p->life<=0) continue; p->x+=p->vx; p->y+=p->vy; p->z+=p->vz; p->vy+=FALL[part]; if (p->y<6554) { p->y=6554; p->vy=-(p->vy>>1)-(p->vy>>3); } if (--p->life>0) alive[nalive++]=i; } }
static void dust_start(u16 p) { u16 i; part=p; rs=0x2463535U+p*77; step=0; nalive=0; turn_=0; for (i=0;i<MANY;i++) { bits[i].life=0; bits[i].x=bits[i].y=bits[i].z=bits[i].vx=bits[i].vy=bits[i].vz=0; } }
/* one step of the game, and what of it goes into the check number */
static void dust_step(u16 p) { dust(p); push(p||(step&1)?PUSHERS[p]:0); mix(nalive); for (u16 k=0;k<nalive;k+=3) { Bit* b=bits+alive[k]; s32 h=b->y; __asm__("":"+r"(h)); /* or the compiler reads a word at an odd address, which a 68000 can't */ mix(b->x); mix(h>>8); mix(b->z); } }
