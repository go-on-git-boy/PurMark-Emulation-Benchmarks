/* fast.c : the sound, the turned land and the maze. Runs from the fast memory inside the processor */
#include "game.h"
extern const u8 ripple[];
volatile u32 tick; Voice voice[12]; OVB3 u8 walltex[16384],flattex[2048],mazemap[256]; OVB3 u16 far_[240]; OVB3 static u16 tall[240]; OVB3 static u8 slice[240],which[240]; /* which column of which wall */
const s8* waves; const u16 *wave_from,*tune_,*bass_,*high_; const u32 *inverse_,*texstep_; const s16 *ray_,*fine_; u8 song,noise_;
/* ---- sound: 224 numbers a picture in version 1 (13379 Hz, 8 voices), 448 since version 2 (26758 Hz, 12 voices) */
static EW s8 out[2][448]; static s16 sum[448]; static u8 side; static u16 beat; static s8 last_noise;
static IW void note(int v,int w,u32 step,s32 vol,s32 fade) { Voice* p=&voice[v]; p->p=waves+wave_from[w]; p->pos=0; p->step=lev?step>>1:step; p->loop=w<4?31:~0u; p->end=w<4?~0u:(u32)(wave_from[w+1]-wave_from[w])<<10; p->vol=vol<<8; p->fade=fade; }
IW void play(void) { int n=lev?448:224,nv=lev?12:8; R16(0xC6)=0; R32(0xBC)=(u32)out[side]; R32(0xC4)=0xB6400000; side^=1;
	if (song) { int b=beat&7,s=beat>>3&31; if (!b) { u32 t=tune_[s]; note(0,0,t,60,250); note(1,1,t+(t>>7),26,246); if (lev) { note(8,2,t*2,16,248); note(9,3,t+(t>>8),24,252); } if (!(s&1)) note(2,2,t*2,22,250); if (!(s&3)) { note(3,3,bass_[s>>2]*2,90,254); note(4,4,1024,110,256); if (lev) note(10,0,bass_[s>>2]*4,22,254); } if ((s&3)==2) note(5,5,1024,70,256); if (s&1) note(6,6,1024,34,256); } if (b==4&&lev) note(11,6,1400,20,256); ++beat; }
	if (noise_) { note(7,5,300+noise_*120,80,256); noise_=0; }
	for (int i=0;i<n;++i) sum[i]=0;
	for (int k=0;k<nv;++k) { Voice* v=&voice[k]; if (!v->vol) continue; const s8* p=v->p; u32 pos=v->pos,st=v->step,m=v->loop; s32 g=v->vol>>8; int c=n; if (v->end!=~0u) { while (c&&pos+st*c>=v->end) c-=8; if (c<=0) { v->vol=0; continue; } }
		s16* o=sum; for (int i=c>>3;i;--i) {
#define ONE *o+++=p[pos>>10&m]*g; pos+=st;
			ONE ONE ONE ONE ONE ONE ONE ONE }
#undef ONE
		v->pos=pos; v->vol=v->vol*v->fade>>8; if (v->vol<256) v->vol=0; }
	s8* d=out[side]; for (int i=0;i<n;++i) { s32 a=sum[i]>>8; if (a>127) a=127; if (a<-128) a=-128; d[i]=a; } }
IW void sound_mode(int on) { R16(0x208)=0; song=on; beat=0; for (int k=0;k<12;++k) voice[k].vol=0; for (int i=0;i<224;++i) ((u32*)out)[i]=0; side=0; R16(0x102)=0; R16(0x100)=65536-(lev?627:1254); R16(0x102)=0x80; R16(0x208)=1; }

/* ---- the land under the ships, and since version 2 the clouds above: a new matrix for every line. Sines 1.14, places 8 bits behind the point */
IW void ground(Line* l,s32 px,s32 pz,s32 c,s32 s,s32 high) { Line* m=l+63; l+=64; for (int i=0;i<96;++i,++l) { s32 k=high*(s32)(inverse_[(i+3)*8])>>15; /* size of a point, 8 bits behind the point */
		s32 a=c*k>>14,b=s*k>>14; l->pa=a; l->pc=b; l->pb=l->pd=0; s32 x=px-120*a+110*b,y=pz-120*b-110*a; l->x=x; l->y=y;
		if (lev) { if (i<64) { m->qa=a; m->qc=b; m->qb=m->qd=0; m->u=x+(px>>1); m->v=y+(pz>>1); --m; } } } }

/* the fourth wall moves since version 3: three waves added for each of its 64 by 64 points in every step */
IW void plasma(u32 t) { u8* o=walltex+3*4096; const u8* w=ripple; for (u32 x=0;x<64;++x) { u32 a=64+(w[x*2+t*3&63]>>1)*2; const u8 *p=w+(x+t*2&63),*q=w+(x*3-t*3&63); for (int i=16;i;--i) {
#define ONE *o++=a+(*p+++*q>>1); q+=2;
	ONE ONE ONE ONE
#undef ONE
	} } }

/* ---- the maze: a ray for each column, 120 in version 1 (every point two wide), 240 since version 2 */
IW void maze_out(u16* page,s32 px,s32 pz,u32 yaw) { int n=lev?240:120,lowest=1000; s32 c=fine_[yaw+256],s=fine_[yaw];
	for (int x=0;x<n;++x) { s32 r=ray_[x],rx=c-(s*r>>12),ry=s+(c*r>>12); u32 ax=rx<0?-rx:rx,ay=ry<0?-ry:ry,dx=inverse_[ax>>3],dy=inverse_[ay>>3],fx=px&255,fy=pz&255; int sx=1,sy=16,cell=(pz>>8)<<4|px>>8,up; u32 tx,ty,d;
		if (rx<0) { sx=-1; tx=dx*fx>>8; } else tx=dx*(256-fx)>>8; if (ry<0) { sy=-16; ty=dy*fy>>8; } else ty=dy*(256-fy)>>8;
		do { if (tx<ty) { d=tx; tx+=dx; cell+=sx; up=0; } else { d=ty; ty+=dy; cell+=sy; up=1; } } while (!mazemap[cell]);
		if (d>16383) d=16383; s32 a=up?px+((s32)d*rx>>15):pz+((s32)d*ry>>15); u32 h=high_[d>>3]; tall[x]=h; if ((int)h<lowest) lowest=h; far_[x]=d; slice[x]=(a&255)>>(lev?2:3); /* the column */ slice[x]|=up<<7; far_[x]=d; which[x]=mazemap[cell]-1; }
	/* floor and ceiling, line after line, only as far as the walls leave them free */
	s32 r0=c-(s*ray_[0]>>12),r1=s+(c*ray_[0]>>12); OVB3 static u8 lo[81],hi[81]; for (int r=0;r<81;++r) lo[r]=120,hi[r]=0; for (int x=0;x<n;++x) { int r=tall[x]>>1,i=lev?x>>1:x; if (r>79) continue; if (i<lo[r]) lo[r]=i; if (i>=hi[r]) hi[r]=i+1; }
	int from=120,to=0; for (int r=lowest>>1;r<80;++r) { if (lo[r]<from) from=lo[r]; if (hi[r]>to) to=hi[r]; if (r<2||from>=to) continue; s32 d=15360/r; u32 u=((u32)px<<24)+((u32)(d*r0)<<10),v=((u32)pz<<24)+((u32)(d*r1)<<10); s32 du=(d*((-s*3745)>>8)),dv=(d*((c*3745)>>8)); u32 k1=(9+(r>46?0:r>28?1:r>16?2:3))*0x1010,k2=(13+(r>46?0:r>28?1:2))*0x1010; u16 *a=page+(80+r)*120+from,*b=page+(79-r)*120+from; u+=du*from; v+=dv*from; const u8* f=flattex;
		if (lev) { du>>=1; dv>>=1; for (int i=from;i<to;++i) { u32 t=u>>27|(v>>27)<<5,q; u+=du; v+=dv; q=u>>27|(v>>27)<<5; u+=du; v+=dv; *a++=(f[t]|f[q]<<8)+k1; *b++=(f[t+1024]|f[q+1024]<<8)+k2; } }
		else for (int i=from;i<to;++i) { u32 t=u>>27|(v>>27)<<5; u+=du; v+=dv; u32 e=f[t],g=f[t+1024]; *a++=(e|e<<8)+k1; *b++=(g|g<<8)+k2; } }
	const u8* w=which; for (int i=0;i<120;++i) { int x=lev?i*2:i; u32 h=tall[x],st=texstep_[h],f=0; int y=80-(h>>1),c0=h&~1; if (y<0) { f=-y*st; y=0; c0=160; } u16* d=page+y*120+i;
		if (lev) { const u8 *p=walltex+(w[x]*64+(slice[x]&63))*64,*q=walltex+(w[x+1]*64+(slice[x+1]&63))*64; u32 k=(slice[x]>>7)*64+((slice[x+1]>>7)*64<<8); for (c0>>=1;c0;--c0) { *d=(p[f>>26]|q[f>>26]<<8)+k; d+=120; f+=st; *d=(p[f>>26]|q[f>>26]<<8)+k; d+=120; f+=st; } }
		else { const u8* p=walltex+(w[x]*32+(slice[x]&31))*32; u32 k=(slice[x]>>7)*64; for (c0>>=1;c0;--c0) { u32 e=p[f>>27]+k; *d=e|e<<8; d+=120; f+=st; e=p[f>>27]+k; *d=e|e<<8; d+=120; f+=st; } } } }
