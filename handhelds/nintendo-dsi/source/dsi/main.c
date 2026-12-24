/* main.c : "DSi Benchmark" for the Nintendo DSi: brings the scenes of ../common to the two screens. Upper screen: 3D, drawn by the console's
   own 3D unit, as in the DS game. Lower screen: the same scene seen from the other side as a second 3D picture, drawn by the processor alone (that is what its
   double speed is used for), and on it a turning map with up to 128 turning marks. */
#include "regs.h"
#define HOT __attribute__((section(".itcm"),noinline))
void halt(void); void dcflush(void); volatile u32 vbl;
void* memset(void* d,int c,u32 n) { u8* p=d; while (n&&((u32)p&3)) { *p++=(u8)c; n--; } u32 w=(u32)(c&255)*0x1010101u; u32* q=(u32*)p; for (;n>=4;n-=4) *q++=w; p=(u8*)q; while (n--) *p++=(u8)c; return d; }
void* memcpy(void* d,const void* s,u32 n) { u8* p=d; const u8* q=s; while (n--) *p++=*q++; return d; }
static u32 strlen(const char* s) { u32 n=0; while (s[n]) n++; return n; }
static void dmaCopy(const void* s,void* d,u32 n) { dcflush(); DMA_SRC(3)=(u32)s; DMA_DEST(3)=(u32)d; DMA_CR(3)=0x84000000u|(n/4); while (DMA_CR(3)&DMA_BUSY); }
static void dmaquick(const void* s,void* d,u32 n) { DMA_SRC(3)=(u32)s; DMA_DEST(3)=(u32)d; DMA_CR(3)=0x84000000u|(n/4); while (DMA_CR(3)&DMA_BUSY); }
static int secondrun(void); static void nextpicture(void) { u32 v=vbl; while (vbl==v) if (!secondrun()) halt(); }
#ifndef HEAVY
#define HEAVY 1
#endif
#define N_SHIP 40
#define N_CAR 28
#define N_MAN 30
#define N_BALL 44
#define N_SPARK 200
#define N_FIRE 10
#define N_BEAM 5
static int back; /* 1 while the view from the other side is made: it sees less far */
#define FAR0 (back?BFAR0:32*ONE)
#define FAR1 (back?BFAR1:30*ONE)
#define FAR2 (20*ONE)
#define ROUGH (6*ONE)
#ifndef BFAR0
#define BFAR0 (24*ONE)
#define BFAR1 (24*ONE)
#define BTREES 1000
#endif
#define HOUSESTEP 2
#define TREES (back?BTREES:2000)
#define TREEMAX 2000
#define BALLN 5
#define VERSION "VERSION 1"
#include "../common/sim.h"
#define r_mesh d_mesh
#define r_chunk d_chunk
#define r_road d_road
#define r_quad d_quad
#define r_view d_view
#include "../common/draw.h"
#undef r_mesh
#undef r_chunk
#undef r_road
#undef r_quad
#undef r_view
/* the view from the other side: 128 by 96 points, shown twice as large */
#define W 128
#define H 96
#define FOCAL 67
#define MAXPOLY 3000
#define RGB16(r,g,b) ((u16)((b)>>3<<11|(g)>>3<<6|(r)>>3<<1)) /* one bit higher than the screen wants it, see backshow */
#define r_mesh b_mesh
#define r_chunk b_chunk
#define r_road b_road
#define r_quad b_quad
#define r_view b_view
#define pal b_pal
#define put b_put
#define sky b_sky
#define picture b_picture
#include "../common/soft.h"
#undef r_mesh
#undef r_chunk
#undef r_road
#undef r_quad
#undef r_view
#undef pal
#undef put
#undef sky
#undef picture
#include "../common/music.h"
#include "../common/font.h"
#ifdef __DSI__
#define NAME "DSI BENCHMARK"
#else
#define NAME "DS BENCHMARK"
#endif
#ifndef FOGO
#define FOGO 118
#define FOGS 8u
#endif
#ifndef EXPECT
#define EXPECT 0x26E2B4B3
#endif
#define FULL "ABOUT 35, 29, 20, 20 A SECOND"
#ifndef PART
#define PART -1
#endif

/* ---- pictures in the texture memory, all with 256 colours of their own but glow and fire ---- */
static u32 texfmt[T_COUNT+1], texpal[T_COUNT+1]; static u32 vtop, ptop; static u8 heat[256]; static u32 firevram; static int texside[T_COUNT+1];
#define SKY T_COUNT
static u16 c15(u32 c) { return (u16)((c&255)>>3|((c>>8&255)>>3)<<5|((c>>16&255)>>3)<<10); }
static u16 pic15[128*128]; static u8 pic8[128*128]; static u16 pal[256];
static u32 lg(int n) { u32 r=0; while (n>8) { n>>=1; r++; } return r; }
static void picture(int t,int w,int h) { int n=0; static const u16 mask[6]={0x7fff,0x7bde,0x739c,0x6318,0x4210,0x0000}; for (int i=0;i<w*h;i++) { int x=i%w,y=i/w; u32 c=t==SKY?skycolour(x*4096/w,y*4096/h):texel(t,x*4096/w,y*4096/h); pic15[i]=c15(c)|((c>>24)>127?0:0x8000); }
	for (int k=0;k<6;k++) { n=1; pal[0]=0; int i; for (i=0;i<w*h;i++) { if (pic15[i]&0x8000) { pic8[i]=0; continue; } u16 c=pic15[i]&mask[k]; int j=1; if (i&&!(pic15[i-1]&0x8000)&&pal[pic8[i-1]]==c) j=pic8[i-1]; else while (j<n&&pal[j]!=c) j++; if (j==n) { if (n==256) break; pal[n++]=c; } pic8[i]=(u8)j; } if (i==w*h) break; }
	dmaCopy(pic8,(u8*)VRAM_A+vtop,(u32)(w*h)); dmaCopy(pal,(u8*)VRAM_E+ptop,512); texfmt[t]=vtop>>3|lg(w)<<20|lg(h)<<23|4u<<26|3u<<16|(t==T_LEAF||t==T_FIRE?1u<<29:0); texpal[t]=ptop>>4; texside[t]=w; vtop+=(u32)(w*h); ptop+=512; }
static void pictures(void) { VRAM_CR(0)=0x80; VRAM_CR(4)=0x80; picture(T_GRASS,128,128); picture(T_ROAD,128,128); picture(T_HOUSE,128,128); picture(T_LEAF,64,64); picture(T_METAL,64,64); picture(T_CLOTH,32,32); picture(T_BALL,64,64); picture(T_WATER,64,64); picture(SKY,128,64);
	for (int i=0;i<64*64;i++) { u32 c=texel(T_GLOW,(i&63)*64+32,(i>>6)*64+32); pic8[i]=(u8)((c>>24)>>3<<3); } dmaCopy(pic8,(u8*)VRAM_A+vtop,4096); for (int i=0;i<8;i++) pal[i]=0x7fff; dmaCopy(pal,(u8*)VRAM_E+ptop,16); texfmt[T_GLOW]=vtop>>3|3u<<20|3u<<23|6u<<26; texpal[T_GLOW]=ptop>>4; texside[T_GLOW]=64; vtop+=4096; ptop+=16;
	for (int i=0;i<256;i++) { u32 a=(flame(i)>>24)>>5; heat[i]=(u8)(a<<5|i>>3); } for (int i=0;i<32;i++) pal[i]=c15(flame(i*8+4)); dmaCopy(pal,(u8*)VRAM_E+ptop,64); texfmt[T_FIRE]=vtop>>3|3u<<20|3u<<23|1u<<26; texpal[T_FIRE]=ptop>>4; texside[T_FIRE]=64; firevram=vtop; vtop+=4096; VRAM_CR(0)=0x83; VRAM_CR(4)=0x83; }
static u32 firenew[1024]; HOT static void fireready(void) { const u8* s=fire; for (int i=0;i<1024;i++,s+=4) firenew[i]=heat[s[0]]|(u32)heat[s[1]]<<8|(u32)heat[s[2]]<<16|(u32)heat[s[3]]<<24; dcflush(); }

/* ---- lists for the 3D unit ---- */
#define LISTS 100000
static u32 lists[LISTS] ALIGN(32); static u32 lp; static u32 mlist[M_COUNT], clist[64][2], rlist[ROADS];
static u32 cb[4]; static int cn; static u32 args[16]; static int an;
static void flush(void) { if (!cn) return; lists[lp++]=cb[0]|cb[1]<<8|cb[2]<<16|cb[3]<<24; for (int i=0;i<an;i++) lists[lp++]=args[i]; cn=an=0; cb[0]=cb[1]=cb[2]=cb[3]=0; }
static void cmd(u32 c,int n,u32 a,u32 b) { cb[cn++]=c; if (n>0) args[an++]=a; if (n>1) args[an++]=b; if (cn==4) flush(); }
static void beginv(int k) { cmd(0x40,1,(u32)k,0); }
static void norm(int x,int y,int z) { cmd(0x21,1,(u32)((x*2)&1023)|(u32)((y*2)&1023)<<10|(u32)((z*2)&1023)<<20,0); } /* 127*2 of 512: half as long, so that larger models do not overflow; the light is counted twice */
static void tc(int u,int v) { cmd(0x22,1,((u32)u&0xffff)|(u32)v<<16,0); }
static void vt(int x,int y,int z) { cmd(0x23,2,((u32)x&0xffff)|(u32)y<<16,(u32)z&0xffff); }
static u32 start(void) { u32 r=lp++; return r; } static void stop(u32 r) { flush(); lists[r]=lp-r-1; }
static void meshlist(int k) { Mesh* m=&mesh[k]; int s=texside[m->tex]; mlist[k]=start(); const Vert* v=vert+m->first; int old=-1; for (int q=0;q<2;q++) { int n=q?m->tris*3:m->quads*4; if (!n) continue; beginv(q?0:1); for (int i=0;i<n;i++,v++) { int nn=(v->nx&255)|(v->ny&255)<<8|(v->nz&255)<<16; if (nn!=old) norm(v->nx,v->ny,v->nz); old=nn; tc(v->u*s*16/255,v->v*s*16/255); vt(v->x,v->y,v->z); } } stop(mlist[k]); }
/* land gets its light beforehand, as a colour at every corner */
static void corner(int cx,int cz,int i,int j) { int x=(cx*8+i)&63,z=(cz*8+j)&63; s32 h=hmap[z][x]; s32 dx=hmap[z][(x+63)&63]-hmap[z][(x+1)&63],dz=hmap[(z+63)&63][x]-hmap[(z+1)&63][x]; s32 l=19+dx/500+dz/700+(s32)(hash((u32)x,(u32)z)>>10); if (h<WATER) l=l*2/3; if (l<8) l=8; if (l>31) l=31; s32 g=h>6000?31:l; cmd(0x20,1,(u32)(l|(g>l?l:g)<<5|(l*7/8)<<10),0); tc(i*32*16,j*32*16); vt((i-4)*4096,h,(j-4)*4096); }
static void chunklist(int c,int far) { int cx=c&7,cz=c>>3,s=far?2:1; clist[c][far]=start(); for (int j=0;j<8;j+=s) { beginv(3); for (int i=0;i<=8;i+=s) { corner(cx,cz,i,j); corner(cx,cz,i,j+s); } } stop(clist[c][far]); }
static void roadlist(int i) { rlist[i]=start(); beginv(3); for (int k=0;k<=2;k++) { int s=k-1; for (int e=0;e<2;e++) { int q=(i+e)&(ROADS-1); s32 x=wrap(road[q].x-road[i].x)+fmul(fcos(road[q].a),s*ONE*9/5),z=wrap(road[q].z-road[i].z)-fmul(fsin(road[q].a),s*ONE*9/5); if (!e) cmd(0x20,1,0x6318+((i&1)?0x0c63:0),0); tc(k*64*16,((i&1)+e)*64*16-(e?0:0)); vt(x,road[q].y-road[i].y,z); } } stop(rlist[i]); }
static void models_ready(void) { for (int k=0;k<M_COUNT;k++) meshlist(k); for (int c=0;c<64;c++) { chunklist(c,0); chunklist(c,1); } for (int i=0;i<ROADS;i++) roadlist(i); dcflush(); }

/* ---- drawing ---- */
static int blur; static u32 lasttex=~0u;
#define IO32(a) (*(vu32*)(0x04000000+(a)))
static void settex(int t) { if (texfmt[t]==lasttex) return; lasttex=texfmt[t]; GFX_TEX_FORMAT=texfmt[t]; GFX_PAL_FORMAT=texpal[t]; }
HOT static void list(u32 l) { const u32* p=&lists[l]; int n=(int)*p++; while (DMA_CR(0)&DMA_BUSY); DMA_SRC(0)=(u32)p; DMA_DEST(0)=0x04000400; DMA_CR(0)=DMA_FIFO|(u32)n; while (DMA_CR(0)&DMA_BUSY); }
#define PF(alpha,id,cull,extra) ((u32)(alpha)<<16|(u32)(id)<<24|(cull)|(extra))
#define FOG (1u<<15)
HOT static void loadview(void) { const s32* m=view.m; for (int i=0;i<12;i++) MATRIX_LOAD4x3=m[i]; }
static void r_view(const Mat* v) { (void)v; MATRIX_CONTROL=2; loadview(); }
static void base(u32 poly) { GFX_POLY_FORMAT=poly; }
static u32 dimcol(u32 c,int n) { u32 r=(c&255)*(u32)n>>11,g=(c>>8&255)*(u32)n>>11,b=(c>>16&255)*(u32)n>>11; return r|g<<5|b<<10; }
HOT static void r_mesh(int k,const Mat* a,u32 colour) { const Mesh* m=&mesh[k]; settex(m->tex); base(PF(31,1,m->cut?POLY_CULL_NONE:POLY_CULL_BACK,FOG|1)); GFX_DIFFUSE_AMBIENT=dimcol(colour,250)|dimcol(colour,140)<<16; const s32* p=a->m; s32 big=iabs(p[3])+iabs(p[4])+iabs(p[5]);
	MATRIX_CONTROL=2; MATRIX_PUSH=0; if (big>7600) { for (int i=0;i<9;i++) MATRIX_MULT3x3=p[i]>>(big>12000?2:1); MATRIX_CONTROL=1; loadview(); } for (int i=0;i<12;i++) MATRIX_MULT4x3=p[i]; list(mlist[k]); MATRIX_CONTROL=2; MATRIX_POP=1; }
static void moved(s32 x,s32 y,s32 z) { MATRIX_CONTROL=1; MATRIX_PUSH=0; MATRIX_TRANSLATE=x; MATRIX_TRANSLATE=y; MATRIX_TRANSLATE=z; }
static int wetn; static struct { s32 x,z; } wet[80];
HOT static void r_chunk(int cx,int cz,s32 x,s32 y,s32 z,s32 dist) { settex(T_GRASS); base(PF(31,0,POLY_CULL_BACK,FOG)); moved(x,y,z); list(clist[cz*8+cx][dist>(scene>1?14:15)*ONE]); MATRIX_POP=1; if (scene<2&&wetn<80) { int low=0; for (int j=0;j<=8;j+=2) for (int i=0;i<=8;i+=2) low|=hmap[(cz*8+j)&63][(cx*8+i)&63]<WATER; if (low) { wet[wetn].x=x; wet[wetn++].z=z; } } }
static void r_road(int i,s32 x,s32 y,s32 z) { settex(T_ROAD); base(PF(31,0,POLY_CULL_NONE,FOG)); moved(x,y,z); list(rlist[i]); MATRIX_POP=1; }
#define FARSCALE MATRIX_CONTROL=1; MATRIX_PUSH=0; for (int i_=0;i_<3;i_++) MATRIX_SCALE=16*ONE;
static u32 glowid;
HOT static void r_quad(int tex,const s32 p[4][3],u32 colour,int glow) { u32 al=colour>>27; if (!al) return; settex(tex); glowid++; base(PF(al,8+(glowid&31),POLY_CULL_NONE,glow?0:0)); GFX_COLOR=dimcol(colour,255); FARSCALE GFX_BEGIN=1; static const s16 uv[4][2]={{0,0},{1023,0},{1023,1023},{0,1023}}; for (int i=0;i<4;i++) { GFX_TEX_COORD=((u32)uv[i][0]&0xffff)|(u32)uv[i][1]<<16; GFX_VERTEX16=((u32)(p[i][0]>>4)&0xffff)|(u32)(p[i][1]>>4)<<16; GFX_VERTEX16=(u32)(p[i][2]>>4)&0xffff; } MATRIX_POP=1; }
/* water: one see-through sheet per chunk that has some */
static void water(void) { settex(T_WATER); base(PF(18,5,POLY_CULL_NONE,FOG)); GFX_COLOR=0x7fff; FARSCALE int t=(step*6)&1023; for (int i=0;i<wetn;i++) { GFX_BEGIN=1; for (int k=0;k<4;k++) { int a=k==1||k==2,b=k>1; GFX_TEX_COORD=((u32)(a*2047+t)&0xffff)|(u32)((b*2047+t)&0xffff)<<16; GFX_VERTEX16=((u32)((wet[i].x+(a?4:-4)*ONE)>>4)&0xffff)|(u32)((WATER-cam.y)>>4)<<16; GFX_VERTEX16=(u32)((wet[i].z+(b?4:-4)*ONE)>>4)&0xffff; } } MATRIX_POP=1; wetn=0; }
static void sky(void) { settex(SKY); base(PF(31,0,POLY_CULL_NONE,0)); GFX_COLOR=0x7fff; FARSCALE for (int i=0;i<16;i++) { s32 a=i*4096,x=45*fsin(a),z=45*fcos(a),x2=45*fsin(a+4096),z2=45*fcos(a+4096); if (!seen((x+x2)/2,10*ONE,(z+z2)/2,14*ONE,60*ONE)) continue; GFX_BEGIN=1; for (int k=0;k<4;k++) { int r=k==1||k==2,d=k>1; GFX_TEX_COORD=(u32)(((i&3)+r)*32*16)|(u32)(d?1000:16)<<16; GFX_VERTEX16=((u32)((r?x2:x)>>4)&0xffff)|(u32)(d?(-6*ONE)>>4:(24*ONE)>>4)<<16; GFX_VERTEX16=(u32)((r?z2:z)>>4)&0xffff; } } MATRIX_POP=1; }

/* the scenes call these; they go to the 3D unit or to the picture of the processor */
static void giveback(void); static u32 mine; /* the second view gives the processor back as soon as a new picture of the first begins */
#define YIELD do { if (back&&vbl!=mine) giveback(); } while (0)
static void d_view(const Mat* v) { if (back) b_view(v); else r_view(v); }
HOT static void d_mesh(int k,const Mat* a,u32 c) { YIELD; if (back) b_mesh(k,a,c); else r_mesh(k,a,c); }
static void d_chunk(int cx,int cz,s32 x,s32 y,s32 z,s32 d) { YIELD; if (back) b_chunk(cx,cz,x,y,z,d); else r_chunk(cx,cz,x,y,z,d); }
static void d_road(int i,s32 x,s32 y,s32 z) { YIELD; if (back) b_road(i,x,y,z); else r_road(i,x,y,z); }
static void d_quad(int t,const s32 p[4][3],u32 c,int g) { YIELD; if (back) b_quad(t,p,c,g); else r_quad(t,p,c,g); }
/* the view from the other side is made in all the time that is left over, and so fills the processor: its pictures per second tell how much that was */
static u16 backpic[W*H] ALIGN(32); static u32 backout[W*H/2] ALIGN(32); static volatile int backdone; static int views;
#define MX 206 /* the middle of the small map, and half its size */
#define MY 42
#define MW 42
#define MH 34
static void backready(void) { b_picture=backpic; ready(); }
static void backcorners(void) { s32 x=cam.x,y=cam.y,z=cam.z,yaw=cam.yaw,pitch=cam.pitch,roll=cam.roll; if (scene>1) { cam.x=64*ONE-x; cam.z=64*ONE-z; } else if (scene) { s32 X,Z; roadat(car[0].s+1300,&X,&Z); cam.x=X; cam.z=Z; cam.y=roadheight(car[0].s+1300)+ONE*2; } else { cam.x=x+19*fsin(yaw); cam.z=z+19*fcos(yaw); s32 g=height(cam.x,cam.z)+ONE*3; if (cam.y<g) cam.y=g; }
	cam.yaw=scene==1?angle(car[0].x-cam.x,car[0].z-cam.z)&65535:(yaw+32768)&65535; cam.pitch=scene==1?-1500:scene?pitch:-600; cam.roll=-roll; npoly=0; for (int i=0;i<OT;i++) ot[i]=-1; if (scene==3) newfire(); looking(); b_view(&view); b_sky(); scenery(); cam.x=x; cam.y=y; cam.z=z; cam.yaw=yaw; cam.pitch=pitch; cam.roll=roll; }
HOT static void backpoints(void) { for (int i=OT-1;i>=0;i--) for (int k=ot[i];k>=0;k=poly[k].next) { YIELD; paint(&poly[k]); } YIELD; const u32* p=(const u32*)backpic; for (int i=0;i<W*H/2;i++) backout[i]=(p[i]>>1&0x7fff7fff)|0x80008000u;
	u16* q=(u16*)backout; int x0=(MX-MW)/2-1,x1=(MX+MW)/2,y0=(MY-MH)/2-1,y1=(MY+MH)/2; for (int x=x0;x<=x1;x++) q[y0*W+x]=q[y1*W+x]=0xffff; for (int y=y0;y<=y1;y++) q[y*W+x0]=q[y*W+x1]=0xffff; dcflush(); backdone=1; }
#define backshow() do { if (backdone) { dmaquick(backout,(void*)0x06208000,sizeof backout); backdone=0; } } while (0)
/* two threads: each has its own stack and its own camera */
void change(u32** from,u32** to); static u32 *mainsp,*backsp; static int backon; typedef struct { __typeof__(cam) c; Mat v; s32 f[3],r[3],u[3]; } Eye; static Eye eyes[2];
static void eyeout(Eye* e) { e->c=cam; e->v=view; for (int i=0;i<3;i++) { e->f[i]=fwd[i]; e->r[i]=rgt[i]; e->u[i]=upp[i]; } } static void eyein(const Eye* e) { cam=e->c; view=e->v; for (int i=0;i<3;i++) { fwd[i]=e->f[i]; rgt[i]=e->r[i]; upp[i]=e->u[i]; } }
static void giveback(void) { eyeout(&eyes[1]); back=0; change(&backsp,&mainsp); /* here it goes on in a later picture */ eyein(&eyes[1]); }
static int secondrun(void) { if (!backon||backdone) return 0; mine=vbl; eyeout(&eyes[0]); back=1; change(&mainsp,&backsp); eyein(&eyes[0]); return 1; }
static void secondview(void) { for (;;) { backcorners(); backpoints(); views++; back=0; change(&backsp,&mainsp); } } /* the next one starts from the camera of that moment */
static void backstart(void) { u32* p=(u32*)0x0B002000; *--p=(u32)secondview; for (int i=0;i<8;i++) *--p=0; backsp=p; backdone=0; views=0; backon=1; }

/* ---- lower screen and letters ---- */
static u16* mapup; static u16* mapdn; 
static void put(int low,int x,int y,const char* s,int col) { u16* m=low?mapdn:mapup; for (;*s;s++,x++) if (x>=0&&x<32&&y>=0&&y<24) m[y*32+x]=(u16)((*s-32)|col<<12); }
static void big(int low,int x,int y,const char* s,int col) { u16* m=low?mapdn:mapup; for (;*s;s++,x+=2) for (int k=0;k<4;k++) m[(y+(k>>1))*32+x+(k&1)]=(u16)((64+(*s-32)*4+k)|col<<12); }
static void wipe(void) { for (int i=0;i<1024;i++) mapup[i]=mapdn[i]=0; }
static u32 tiles[320*8];
static void letters(void) { for (int c=0;c<64;c++) for (int y=0;y<8;y++) { int b=font[c][y+1]; u32 v=0; for (int x=0;x<8;x++) if (b>>x&1) v|=1u<<(x*4); tiles[c*8+y]=v; for (int q=0;q<4;q++) for (int half=0;half<1;half++) { int yy=(q>>1)*4+y/2; int bb=font[c][yy+1]; u32 w=0; for (int x=0;x<8;x++) if (bb>>((q&1)*4+x/2)&1) w|=1u<<(x*4); tiles[(64+c*4+q)*8+y]=w; } }
	static const u16 col[4]={0x7fff,0x1b7f,0x5294,0x43f0}; for (int i=0;i<4;i++) { BG_PALETTE[i*16+1]=col[i]; BG_PALETTE_SUB[i*16+1]=col[i]; } dcflush(); dmaCopy(tiles,(void*)0x06000000,sizeof tiles); dmaCopy(tiles,(void*)0x06200000,sizeof tiles); }
/* the map: 256 by 256 points for the 64 by 64 world */
static void worldmap(void) { u16* d=(u16*)0x06210000; for (int y=0;y<256;y++) for (int x=0;x<256;x+=2) { int v=0; for (int k=0;k<2;k++) { s32 X=(x+k)*1024,Z=y*1024,h=height(X,Z); s32 s=height(X-900,Z)-height(X+900,Z); int c=h<WATER?70+(h-WATER)/900:96+(h+4000)/700*8+(s>500?6:s>0?4:s>-500?2:0); if (c<64) c=64; if (c>240) c=240; v|=c<<(k*8); } d[y*128+x/2]=(u16)v; }
	for (int i=0;i<ROADS*8;i++) { s32 X,Z; roadat((u32)i*64,&X,&Z); int px=(X>>10)&255,pz=(Z>>10)&255; for (int k=0;k<4;k++) { int x=(px+(k&1))&255,y=(pz+(k>>1))&255; u16* q=&d[y*128+x/2]; *q=(u16)((x&1)?(*q&255)|250<<8:(*q&0xff00)|250); } }
	for (int i=64;i<256;i++) { int r,g,b; if (i<96) { r=4; g=10+(i-64)/4; b=18+(i-64)/4; } else { int h=(i-96)>>3,s=i&7; r=5+h+s/2; g=13+h/2+s; b=4+h/2+s/2; } if (r>31) r=31; if (g>31) g=31; if (b>31) b=31; BG_PALETTE_SUB[i]=(u16)(r|g<<5|b<<10); } BG_PALETTE_SUB[250]=0x5ef7; }
static void marks(void) { u8* o=(u8*)SPRITE_GFX_SUB; static u8 t[2][128]; for (int k=0;k<2;k++) for (int y=0;y<16;y++) for (int x=0;x<16;x++) { int in=k?((x-8)*(x-8)+(y-8)*(y-8)<30):(iabs(x*2-15)<y&&y<14&&!(y>10&&iabs(x*2-15)<(y-10)*3)); int e=in?(y<7?2:1):0; int a=((y>>3)*2+(x>>3))*32+(y&7)*4+((x&7)>>1); t[k][a]|=(u8)(e<<((x&1)*4)); } dcflush(); dmaCopy(t,o,256); for (int i=0;i<8;i++) { u16 c=c15(tint[i]); SPRITE_PALETTE_SUB[i*16+1]=c; SPRITE_PALETTE_SUB[i*16+2]=(u16)(c|0x4210); } SPRITE_PALETTE_SUB[8*16+1]=SPRITE_PALETTE_SUB[8*16+2]=0x7fff; }
static u16 oam[512] ALIGN(32); static int on; static s32 mz; static s16 turn[4]; static s32 turnx,turny;
/* the way of looking is up on this map; to the right on the screen is (-cos, sin) of the world */
HOT static void mark(s32 x,s32 z,int kind,int pal_,int rot) { if (on>=128) return; s32 dx=wrap(x-cam.x),dz=wrap(z-cam.z),a=fsin(cam.yaw),b=fcos(cam.yaw); s32 px=fmul(dz,a)-fmul(dx,b),py=fmul(dx,a)+fmul(dz,b); px=MX+(s32)(((s64)px*mz)>>22); py=MY-(s32)(((s64)py*mz)>>22); if (px<MX-MW-8||px>MX+MW+8||py<MY-MH-8||py>MY+MH+8) return; u16* o=&oam[on*4]; o[0]=(u16)(((py-8)&255)|0x100); o[1]=(u16)(((px-8)&511)|(rot&31)<<9|1<<14); o[2]=(u16)(kind*4|pal_<<12); on++; }
HOT static void lower(void) { on=0; for (int i=0;i<128;i++) oam[i*4]=0x200; for (int i=0;i<32;i++) { s32 a=i*2048,z=230+fsin(step*300)/64; s32 s=fsin(a)*z>>12,c=fcos(a)*z>>12; oam[i*16+3]=(u16)c; oam[i*16+7]=(u16)s; oam[i*16+11]=(u16)-s; oam[i*16+15]=(u16)c; } mz=scene==0?ONE/2:scene==1?ONE*5/6:ONE*2;
	#define ROT(a) (((a)-cam.yaw+1024+65536*2)>>11)
	mark(cam.x,cam.z,0,8,0);
	if (scene==0) for (int i=0;i<N_SHIP;i++) mark(ship[i].x,ship[i].z,ship[i].kind==2,i&7,ROT(ship[i].a)); if (scene==1) for (int i=0;i<N_CAR;i++) mark(car[i].x,car[i].z,0,i&7,ROT(car[i].a)); if (scene==2) for (int i=0;i<N_MAN;i++) mark(man[i].x,man[i].z,0,man[i].team?0:7,ROT(man[i].a)); if (scene==3) { for (int i=0;i<N_BALL;i++) mark(ball[i].x,ball[i].z,1,i&7,0); for (int i=0;i<N_SPARK;i++) mark(spark[i].x,spark[i].z,1,1,step); }
	s32 a=fsin(cam.yaw),b=fcos(cam.yaw),z=ONE*ONE/mz; turn[0]=(s16)(-fmul(b,z)>>4); turn[1]=(s16)(-fmul(a,z)>>4); turn[2]=(s16)(fmul(a,z)>>4); turn[3]=(s16)(-fmul(b,z)>>4); turnx=(cam.x>>2)-MX*turn[0]-MY*turn[1]; turny=(cam.z>>2)-MX*turn[2]-MY*turn[3]; }

/* ---- sound: all through the console's own channels ---- */
static u16 freqs[16*12]; static u32 tonef(int t) { t+=69*16; int o=t/192,k=t%192; return ((u32)freqs[k]<<o)>>5; } /* 440 is tone 0: note 69; in 1/16 Hz */
static void s_play(int v,int w,int tone,int loud,int side) { Shared* q=SHARED; while (q->write-q->read>=64) nextpicture(); u32 n=q->write&63,f=tonef(tone); u32 rate=w<3?f*(LOOPLEN/16):(u32)((s64)16384*f/tonef(0)); q->ev[n].voice=(u32)v; q->ev[n].wave=(u32)w; q->ev[n].timer=16756991/rate; q->ev[n].loud=(u32)loud; q->ev[n].side=(u32)side; q->write=q->write+1; }
static void soundready(void) { waves(); u32 f=274710; for (int i=0;i<192;i++) { freqs[i]=(u16)(f>>6); f=(u32)(((s64)f*1077625+(1<<19))>>20); /* note 0 is 8.1758 Hz */ } Shared* q=SHARED; dcflush(); q->read=q->write=0; for (int i=0;i<W_COUNT;i++) { q->wave[i]=(u32)wave[i]; q->len[i]=(u32)wlen[i]; } q->awake=0x38; }

/* ---- the run ---- */
static int drawn[4],lowest[4],second[4]; static u32 busy,most[4],polys[4];
static void hex(char* d,u32 v) { for (int i=0;i<8;i++) { int k=(int)(v>>(28-i*4))&15; d[i]=(char)(k<10?'0'+k:'A'+k-10); } d[8]=0; }
static void num(char* d,int v,int n) { d[n]=0; for (int i=n-1;i>=0;i--) { d[i]=(char)(v||i==n-1?'0'+v%10:' '); v/=10; } }
static const char* const names[4]={"FLIGHT","RACE","CROWD","BATTLE"};
static void upload(void) { dcflush(); backshow(); /* in the pause between two pictures */ if (scene==3) { VRAM_CR(0)=0x80; dmaquick(firenew,(u8*)VRAM_A+firevram,4096); VRAM_CR(0)=0x83; } dmaquick(oam,OAM_SUB,1024); REG_BG3PA_SUB=turn[0]; REG_BG3PB_SUB=turn[1]; REG_BG3PC_SUB=turn[2]; REG_BG3PD_SUB=turn[3]; REG_BG3X_SUB=turnx; REG_BG3Y_SUB=turny; }
static int half; static void backwin(int on_) { R16(0x4001000)=(u16)(on_?0x3D15:0x1915); }
static void setblur(int yes) { blur=yes; if (yes) { VRAM_CR(1)=0x80; VRAM_CR(3)=0x80; } else { REG_DISPCAPCNT=0; REG_DISPCNT=0x10308; } }
/* BATTLE: every picture is mixed with the one before by the console's picture catcher */
static void nextblur(void) { if (!blur) return; half^=1; u32 rd=half?1:3,wr=half?3:1; REG_DISPCNT=0x308|2u<<16|rd<<18; REG_DISPCAPCNT=(1u<<31)|(2u<<29)|(0u<<24)|(3u<<20)|(wr<<16)|(5u<<8)|11u; }
static void draw(void) { lasttex=~0u; looking(); MATRIX_CONTROL=2; r_view(&view); u32 l=0; static const s8 dirs[2][3]={{-60,-96,-40},{70,-30,90}}; for (int i=0;i<2;i++) GFX_LIGHT_VECTOR=l=(u32)i<<30|((u32)(dirs[i][0]*4)&1023)|((u32)(dirs[i][1]*4)&1023)<<10|((u32)(dirs[i][2]*4)&1023)<<20; (void)l; GFX_LIGHT_COLOR=0x7fff; GFX_LIGHT_COLOR=1u<<30|0x3def; GFX_SPECULAR_EMISSION=0; sky(); scenery(); if (scene<2) water(); if (scene<2) wetn=0; }
static void wait(u32 until) { while (vbl<until) nextpicture(); }
static void run(int sc) { u32 t0=vbl; begin(sc); wipe(); if (sc==3) { setblur(1); } char s[8]; big(1,1,21,names[sc],0); s[0]=(char)('1'+sc); memcpy(s+1," OF 4",6); put(1,25,22,s,1); BG_PALETTE_SUB[0]=0x0c42;
	fireready(); backstart(); while (!backdone) nextpicture(); nextpicture(); backshow(); backwin(1); while (vbl<t0+28) { nextpicture(); backshow(); } views=0; u32 t1=vbl,last=t1; int n=0,sec=0,low=99,secstart=0; int done=0;
	while (done<600) { R16(0x4000102)=0; R16(0x4000106)=0; R16(0x4000100)=0; R16(0x4000104)=0; R16(0x4000106)=0x84; R16(0x4000102)=0x80; u32 now=vbl; int k=(int)(now-last); last=now; if (k<1) k=1; if (k>4) k=4; while (k--&&done<600) { tick(); tune(done); done++; }
		draw(); lower(); if (sc==3) fireready(); GFX_FLUSH=2; /* deepest by distance */ u32 c=(u32)R16(0x4000100)|(u32)R16(0x4000104)<<16; if (c>most[sc]&&done>5) most[sc]=c;
#ifdef TIME
		{ char q[12]; static u32 ph[2]; if (done>5&&c>ph[n&1]) ph[n&1]=c; num(q,(int)(ph[0]/5607),4); put(1,0,0,q,1); num(q,done?views*600/done:0,4); put(1,6,0,q,1); num(q,(int)(c/5607),4); put(1,12,0,q,1); u32 p=GFX_POLYGON_RAM_USAGE; if (p>polys[sc]) polys[sc]=p; num(q,(int)p,5); put(1,17,0,q,0); num(q,(int)GFX_VERTEX_RAM_USAGE,5); put(1,23,0,q,0); }
#endif
		nextpicture(); upload(); nextblur(); n++; sec++; if (done-secstart>=60) { int f=sec*60/(done-secstart); if (f<low) low=f; sec=0; secstart=done; }
#if PART>=0
		if (done==600) { begin(sc); done=0; secstart=0; }
#endif
	}
	drawn[sc]=n*600/(int)(vbl-t1); lowest[sc]=low; if (drawn[sc]>600) drawn[sc]=600; if (sc==3) setblur(0); second[sc]=views*600/(int)(vbl-t1); backon=0; quiet(); wait(t1+602); }
static void page(void) { MATRIX_CONTROL=2; GFX_FLUSH=2; for (int i=0;i<128;i++) oam[i*4]=0x200; dcflush(); nextpicture(); dmaquick(oam,OAM_SUB,1024); }
static void title(void) { REG_BG3PA_SUB=REG_BG3PD_SUB=256; REG_BG3PB_SUB=REG_BG3PC_SUB=0; REG_BG3X_SUB=REG_BG3Y_SUB=0; wipe(); big(0,(32-(int)strlen(NAME)*2)/2,4,NAME,0); put(0,11,8,VERSION,2); put(0,3,11,"FOUR SCENES, 46 SECONDS.",0); put(0,3,13,"IT PLAYS BY ITSELF AND",0); put(0,3,15,"ENDS ON THE RESULT PAGE.",0); put(0,3,18,"TIME IT WITH A WATCH FROM",1); put(0,3,20,"FLIGHT TO THE RESULT PAGE.",1); }
static void results(u32 ticks) { char q[16]; wipe(); backwin(0); big(0,(32-(int)strlen(NAME)*2)/2,1,NAME,0); put(0,11,4,VERSION,2); put(0,1,6,"SCENE    FPS  LOWEST  2ND VIEW",2); for (int i=0;i<4;i++) { put(0,1,8+i*2,names[i],0); num(q,drawn[i]/10,3); q[3]='.'; q[4]=(char)('0'+drawn[i]%10); q[5]=0; put(0,8,8+i*2,q,1); num(q,lowest[i],3); put(0,16,8+i*2,q,0); num(q,second[i]/10,3); q[3]='.'; q[4]=(char)('0'+second[i]%10); q[5]=0; put(0,24,8+i*2,q,1); }
	put(0,1,17,"FULL SPEED: 60.0, 2ND VIEW",2); put(0,1,19,FULL,2); put(0,1,22,"FINISHED. THIS PAGE STAYS.",2);
	put(1,2,3,"AT FULL SPEED THE RUN TAKES",0); num(q,(int)(ticks*100/5983),3); q[3]='.'; q[4]=(char)('0'+(ticks*1000/5983)%10); q[5]=0; put(1,2,5,q,1); put(1,8,5,"SECONDS FROM FLIGHT",0); put(1,2,7,"TO THIS PAGE. YOUR WATCH",0); put(1,2,9,"SHOWS MORE? THEN THE",0); put(1,2,11,"EMULATOR WAS SLOWER.",0);
	put(1,2,15,"SAME RUN CHECK",0); hex(q,check); put(1,18,15,q,1); if (EXPECT) { if (check==EXPECT) put(1,2,17,"AS IT SHOULD BE",3); else { put(1,2,17,"NOT RIGHT, IT SHOULD BE",1); hex(q,EXPECT); put(1,2,19,q,1); } }
#ifdef TIME
	for (int i=0;i<4;i++) { num(q,(int)(most[i]/5607),5); put(1,i*7,21,q,1); num(q,(int)polys[i],5); put(1,i*7,23,q,1); } num(q,(int)lp,6); put(1,24,1,q,1);
#endif
	for (int i=0;i<256*96;i++) ((u16*)0x06210000)[i+0]=0; }
int main(void) {
	R16(0x4004004)=0x87; for (volatile int i=0;i<64;i++); /* the processor at 134 MHz */

	REG_POWCNT=0x820F; REG_IF=~0u; REG_DISPSTAT=8; REG_IE=1; REG_IME=1; __asm__ volatile("mrs r0,cpsr\nbic r0,r0,#0x80\nmsr cpsr_c,r0":::"r0"); REG_BRIGHT=0; REG_BRIGHT_SUB=0; while (SHARED->awake!=0x37) nextpicture();
	for (int i=0;i<9;i++) VRAM_CR(i)=0; REG_DISPCNT=0x10308; REG_DISPCNT_SUB=0x11915; R16(0x4001040)=(MX-MW)<<8|(MX+MW); R16(0x4001044)=(MY-MH)<<8|(MY+MH); R16(0x4001048)=0x19; R16(0x400104A)=0x05; R16(0x400100C)=2<<8|1<<7|1<<2|2;  VRAM_CR(5)=0x81; VRAM_CR(2)=0x84; VRAM_CR(8)=0x82; mapup=(u16*)0x06003000; mapdn=(u16*)0x06203000; REG_BG1CNT=6<<8|0<<2; REG_BG0CNT_SUB=6<<8|0<<2; REG_BG3CNT_SUB=(u16)(1<<14|1<<7|4<<8|1<<13|1); REG_BG0CNT=2; for (int i=0;i<256*128;i++) ((u16*)0x06210000)[i]=0; SPRITE_PALETTE_SUB[0]=0;
	for (u32 a=0x4000010;a<0x4000058;a+=2) { R16(a)=0; if (a<0x4000040||a>0x400004A) R16(a+0x1000)=0; } R16(0x4001020)=R16(0x4001026)=128; /* scrolling, windows and mixing: an emulator may start with anything there */
	sines(); letters(); title(); BG_PALETTE_SUB[0]=0x0c42; BG_PALETTE_SUB[0]=0x0c42;
	GFX_CONTROL=1|1<<2|1<<3|1<<4|1<<7|(FOGS<<8); GFX_CLEAR_COLOR=0x3f1f0000u|0x0c42; GFX_CLEAR_DEPTH=0x7fff; GFX_VIEWPORT=0|0<<8|255<<16|191u<<24; GFX_FOG_COLOR=31u<<16|0x7734; GFX_FOG_OFFSET=FOGO; for (int i=0;i<32;i++) GFX_FOG_TABLE[i]=(u8)(i*3+(i>16?(i-16)*2:0)>127?127:i*3+(i>16?(i-16)*2:0)); GFX_ALPHA_TEST=1;
	MATRIX_CONTROL=0; { s32 n=ONE*2/5,f=60*ONE; s32 m[16]={F(1.05),0,0,0,0,F(1.4),0,0,0,0,-(s32)(((s64)(f+n)<<12)/(f-n)),-ONE,0,0,-(s32)((2*(((s64)f*n)>>12)<<12)/(f-n)),0}; for (int i=0;i<16;i++) MATRIX_LOAD4x4=m[i]; } MATRIX_CONTROL=2; MATRIX_IDENTITY=0; GFX_FLUSH=2;
	u32 t0=vbl; soundready(); world(); models(); forest(); pictures(); models_ready(); backready(); marks(); page(); wait(t0+240); worldmap(); GFX_CLEAR_COLOR=0x3f1f0000u|0x6a07;
#if PART>=0
	for (;;) run(PART);
#endif
	u32 t1=vbl; for (int i=0;i<4;i++) run(i); u32 t2=vbl; GFX_CLEAR_COLOR=0x3f1f0000u|0x0c42; page(); results(t2-t1); BG_PALETTE_SUB[0]=0x0c42; for (;;) nextpicture(); }
