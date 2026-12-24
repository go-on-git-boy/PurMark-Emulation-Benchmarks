/* stage.c : Namco Super System 22: 68EC020 at 24.6 MHz, the 3D and sprite chips, own work. With HOST the same file writes down on a PC which models and tints the game is going to need */
#include "g.h"
#include "keys.h"
#ifdef HOST
#include "font.h"
static int tex,state,first=1; void stage_state(int id,int how) { tex=id; state=how; } void stage_order(int f) { first=f; } void stage_clear(u32 c) { } void stage_fog(u32 c,int from,int to) { }
static s32 clip(s32 v,s32 a,s32 b) { return v<a?a:v>b?b:v; }
static s32 whole(float v) { return (s32)(v+(v<0?-.5f:.5f)); }
#include "host.h"
#else
typedef volatile u8 vu8; typedef volatile u16 vu16; typedef volatile u32 vu32;
#define R8(a) (*(vu8*)(a))
#define R16(a) (*(vu16*)(a))
#define R32(a) (*(vu32*)(a))
#define DATA 0x80000u
#define T8(a) (*(const u8*)(DATA+(a)))
#define T16(a) (*(const u16*)(DATA+(a)))
#define T32(a) (*(const u32*)(DATA+(a)))
#define RAM3D(w) (*(vu32*)(0xC00000u+(w)*4))
static int tex,state; static u32 background,fogc; static s32 fogfrom=1<<30,fogk;
void stage_state(int id,int how) { tex=id; state=how; } void stage_order(int f) { } void stage_clear(u32 c) { background=c; } const char* stage_name(void) { return "S22"; } void stage_idle(void) { } void stage_finish(void) { }
const void* stage_table(int n) { static const u32 at[4]={AT_SINE,AT_SINE12,AT_HEIGHTS,AT_ROAD}; return (const void*)(DATA+at[n]); }
/* ---- time: the interrupt counts the pictures of the screen, 59.9 a second; the signal processor counts between them */
#define PICTURE 16693u
#define COUNTER 0x7FFD /* where in the 3D memory it counts */
#define GO 0x7FFE /* here it is told to hand the list over */
#define ORDERS 0x7FF0
#define SECOND 0x4000 /* the list is written here, then the 3D chip itself copies it to its place */
#define PLACE 0x304
static volatile u32 beats,lastcount,perbeat=1; static u32 shown; static volatile int waiting; static int base,nsprites,lastbase,lastn; static u32 ground,mist;
extern "C" void beat(void) { u32 c; R8(0x700004)=0; c=RAM3D(COUNTER)&0xFFFF; perbeat=(c-lastcount)&0xFFFF; lastcount=c; ++beats; if (waiting) { waiting=0; RAM3D(GO)=1; R32(0x980000)=(lastn?0x60000u:0x70000u)|lastbase; R16(0x980004)=lastbase+lastn-1; R8(0x824008)=ground; R8(0x824009)=ground>>8; R8(0x82400A)=ground>>16; R8(0x824005)=mist; R8(0x824006)=mist>>8; R8(0x824007)=mist>>16; } }
u32 stage_time(void) { u32 b,c,p; do { b=beats; c=((RAM3D(COUNTER)&0xFFFF)-lastcount)&0xFFFF; p=perbeat; } while (b!=beats); c=c*PICTURE/(p?p:1); return b*PICTURE+(c<PICTURE?c:PICTURE-1); }
/* ---- the list of orders for the 3D chip: lots of numbers, each with its length and the place of the next */
static vu32 *p,*pend; static u32 place; static vu32* lastlink; u32 lost,mostwords; static const s32* eye; static s32 E16[9]; static u32 bright; static int plain;
static inline void close(int len) { *p++=0xFFFF; place+=len+4; lastlink=p; *p++=place; }
/* the view: light, focus, borders and how the eye is turned */
static void view(u32 l) { int k; if (p+30>pend) { ++lost; return; } bright=l; *p++=1; *p++=0x15; *p++=0; *p++=plain?l<<16:(l*37>>6)<<16|(l*54>>6); /* the models' places are halved, so the light from the side counts double */ *p++=14745; *p++=25559; *p++=(u32)-14090&0xFFFF; *p++=0; *p++=0x2E<<16|FOCUS; { static const s16 B[4]={-24966,-24966,-18725,-18725}; for (k=0;k<4;++k) *p++=0x1F<<16|(u16)B[k]; } *p++=0; for (k=0;k<9;++k) *p++=E16[k]; close(0x15); }
void stage_eye(const float* m) { int k; eye=&m->v; for (k=0;k<9;++k) E16[k]=eye[k]>65532?32767:eye[k]>>1; } void stage_light(int pl) { plain=pl; view(64); }
static void open_list(void) { p=&RAM3D(SECOND); pend=&RAM3D(ORDERS-40); place=PLACE; lastlink=0; base^=0x400; nsprites=0; bright=0; }
/* the number of the model, then how it is turned and where it is, seen from the eye but not turned with it */
static inline void model(u32 n,const float* m) { const s32* r=&m->v; vu32* q=p; if (p+17>pend) { ++lost; return; } q[0]=n; q[1]=0xD; q[2]=0; q[3]=r[0]>>2; q[4]=r[3]>>2; q[5]=r[6]>>2; q[6]=r[1]>>2; q[7]=r[4]>>2; q[8]=r[7]>>2; q[9]=r[2]>>2; q[10]=r[5]>>2; q[11]=r[8]>>2; q[12]=(r[9]-eye[9])>>6; q[13]=(r[10]-eye[10])>>6; q[14]=(r[11]-eye[11])>>6; p=q+15; close(0xD); }
void stage_mesh(int id,const float* m,u32 c,int b) { int L,h=tint(c,&L); L=(L*b>>6)&~3; if (L!=(int)bright) view(L); model(T16(AT_MODEL(id,h)),m); }
void stage_put(int id,const float* m,int s) { u32 n=T16(AT_LAND(id+s)); if (n) { if (bright!=64) view(64); model(n,m); } }
/* ---- sprites: how near they are puts them between the polygons */
static u32 colour(u32 c) { static u32 had[32]; static u8 no[32]; u32 h; int i,n; c=(c&0xFFFFFF)|(u32)tex<<24; h=(c^c>>9^c>>18^c>>25)&31; if (had[h]==c) return no[h]; n=T16(AT_COLOURS); for (i=0;i<n;++i) if (T32(AT_COLOURS+4+i*8)==c) break; had[h]=c; no[h]=i<n?T16(AT_COLOURS+8+i*8):0; return no[h]; }
static inline void sprite(int x,int y,int w,int h,u32 how,u32 tile,u32 alpha,u32 z,u32 col) { vu32* q; if (nsprites>=0x3F0) { ++lost; return; } q=(vu32*)(0x984000+(base+nsprites)*16); q[0]=(u32)(x+1000)<<16|(u32)(y+1000); q[1]=(u32)w<<16|(u32)h; q[2]=0xFF0000|how; q[3]=tile<<16|(255-alpha)<<8; q=(vu32*)(0x9A0000+(base+nsprites)*8); q[0]=z; q[1]=col<<16; ++nsprites; }
void stage_area(int x,int y,int w,int h,u32 c) { sprite(x,y,w,h,0x11,0,c>>24,64+(0x3F0-nsprites),colour(c)|0x80); }
void stage_letter(int n,int x,int y,int k,u32 c) { sprite(x,y,16*k,32*k,0x11,n,255,64+(0x3F0-nsprites),colour(c)|0x80); }
void stage_card(float X,float Y,float Z,float W,float H,int mirrored,u32 c) { s32 z=Z.v,k,w,h,x,y,m; u32 how,tile=tex==4?TILE_TREE:TILE_SMOKE,al=c>>24,cz=0; if (z<0x8000) return; k=div_(FOCUS<<16,z); w=mul_(W.v,k)>>15; if (w<2) w=2; x=320+(mul_(X.v,k)>>16); if (x-w>720||x+w<-80) return; h=mul_(H.v,k)>>15; if (h<2) h=2; y=240-(mul_(Y.v,k)>>16); if (y-h>500||y+h<-20||w>1200||h>900) return;
	if (w<=36) { m=1; tile+=20; } else if (w<=80) { m=2; tile+=16; } else m=4; w=(w+m-1)/m; h=(h+m-1)/m; how=m<<4|m; if (mirrored) how|=0x80; if (!(state&NOFOG)&&z>fogfrom) { cz=mul_(z-fogfrom,fogk)>>16; if (cz>253) cz=253; } sprite(x-w*m/2,y-h*m/2,w,h,how,tile,al,1<<21|(u32)z>>6,colour(c)<<0|(cz?0:0x80)); if (cz) *(vu32*)(0x9A0004+(base+nsprites-1)*8)|=cz; }
void stage_fog(u32 c,int from,int to) { static int a=-1,b=-1; int i; fogc=c; if (a==from&&b==to) return; a=from; b=to; fogfrom=from<<16; fogk=(255<<16)/(to-from); for (i=0;i<256;++i) R16(0x810200+i*2)=from*4+(to-from)*4*i/255; }
void stage_show(void) { u32 b; if (lastlink) *lastlink=place-2; else { view(64); *lastlink=place-2; } b=place-PLACE; if (b>mostwords) mostwords=b; while (beats-shown<2); RAM3D(ORDERS)=0xFFF7; RAM3D(ORDERS+1)=SECOND; RAM3D(ORDERS+2)=PLACE; RAM3D(ORDERS+3)=b; RAM3D(ORDERS+4)=0xFFFF; RAM3D(ORDERS+5)=ORDERS+4; ground=background; mist=fogc; lastbase=base; lastn=nsprites; b=beats; waiting=1; shown=b; while (waiting||(RAM3D(GO)&0xFFFF)); open_list(); }
/* ---- sound: 32 voices (C352), served by a small processor. It takes pairs of register and value from the memory both can see */
#define SH(a) R16(0xA04000u+(a))
static u32 sput; static void cw(int r,int v) { SH(0x100+sput)=r; SH(0x102+sput)=v; sput=(sput+4)&0xFFF; SH(0)=sput; }
static void voice(int v,int bank,int end,int freq,int left,int right,int loop) { int b=v*16; cw(b+6,0x2000); cw(0x404,1); cw(b,left<<8|right); cw(b+2,0); cw(b+4,freq); cw(b+8,bank); cw(b+10,0); cw(b+12,end); cw(b+14,0); cw(b+6,0x4000|8|(loop?2:0)); cw(0x404,1); }
void stage_play(void) { int i; for (i=0;i<4;++i) { voice(i*2,0,0xFFFF,11796,255,0,1); voice(i*2+1,1,0xFFFF,11796,0,255,1); } }
void stage_noise(int loud) { static int v; v=(v+1)%6; voice(8+v,2,11999,loud>150?16934:22738,v&1?loud:loud*4/5,v&1?loud*4/5:loud,0); }
void stage_quiet(void) { int i; for (i=0;i<8;++i) cw(i*16+6,0x2000); cw(0x404,1); }
/* ---- the start */
static void rest(int n) { while (n--) __asm__ volatile("nop"); }
extern "C" void board_main(void) { u32 i,k,t; R8(0x700014)=0; for (i=0;i<0x20000;i+=4) R32(0xC00000+i)=0; for (i=0;i<0x20000;i+=4) R32(0x980000+i)=0; for (i=0;i<0x20000;i+=4) R32(0x880000+i)=0; for (i=0;i<0x400;i+=4) R32(0x824000+i)=0; for (i=0;i<0x80;i+=4) R32(0x940000+i)=0; R32(0x940030)=0x7000000;
	for (i=0;i<3;++i) for (k=0;k<256;++k) R8(0x824100+i*256+k)=k; R8(0x824000)=R8(0x824001)=R8(0x824002)=255; R8(0x82400F)=0x7F; R8(0x82401F)=3; for (i=0;i<32768;++i) for (k=0;k<3;++k) R8(0x828000+k*0x8000+i)=T8(AT_PALETTES+i*3+k); for (i=0;i<8;++i) R16(0x810000+i*2)=i==4?0x4444:0;
	R32(0x980000)=0x70000; R32(0x980004)=1000-0x2D; R32(0x980008)=0; R32(0x98000C)=(1000-0x2A)<<16; R32(0x980200)=1000<<16|1639; R32(0x980204)=1000<<16|1479;
	R8(0x700016)=0; SH(0)=0; rest(1000); R8(0x700016)=1; rest(20000); sput=0; for (i=0;i<32;++i) for (k=0;k<16;k+=2) { cw(i*16+k,k==6?0x2000:0); if (!(sput&255)) rest(20000); } cw(0x400,0); cw(0x404,1);
	RAM3D(0x7FFF)=ORDERS; R8(0x70001C)=0; R8(0x70001C)=1; R8(0x700000)=5; __asm__ volatile("move.w #0x2000,%sr"); open_list(); t=beats; while (beats-t<8); { static Fx m[12]; m[0]=m[4]=m[8]=1; stage_eye(m); view(64); } game(); for (;;); }
#endif
