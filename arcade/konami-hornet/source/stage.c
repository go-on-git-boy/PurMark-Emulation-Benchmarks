/* stage.c : Konami Hornet: PowerPC 403GA at 32 MHz, signal processor ADSP-21062 at 36 MHz, 3dfx Voodoo, own work. With HOST the same file is the maker on a PC */
#include "g.h"
#include "keys.h"
#ifdef HOST
#include "host.h"
#else
typedef volatile u8 vu8; typedef volatile u16 vu16; typedef volatile u32 vu32;
#define R8(a) (*(vu8*)(a))
#define R32(a) (*(vu32*)(a))
#define SHARED 0x78000000u
#define LINK R32(0x780C0000u)
enum { TRICK=0x2400000,FOGMODE=TRICK+0x42,ALPHAMODE,FBZMODE,NOP=TRICK+0x48,FILL,FOGCOLOR=TRICK+0x4B,ZACOLOR,COLOR1=TRICK+0x52,COLORPATH=TRICK+0x41,FOGTABLE=TRICK+0x58,TEXMODE=TRICK+0xC0,TLOD,TDETAIL,TEXBASE,SOLID=TRICK+0x2C,KEPT=0x28100 };
/* ---- time: the processor counts its own steps */
static inline u32 count(void) { u32 v; __asm__ volatile("mfspr %0,989":"=r"(v)); return v; }
u32 stage_time(void) { static u32 last,us,rest; u32 c=count(),d; d=c-last+rest; last=c; us+=d>>5; rest=d&31; return us; } void stage_idle(void) { } const char* stage_name(void) { return "HORNET"; }
/* ---- the list for the signal processor: written into one half of the memory between the two while it reads the other */
static u32 *p,*end; static u32 bank,serial; u32 lost,mostwords; static int solid; static int tex=-1,state;
static inline void open_list(void) { p=(u32*)SHARED; end=p+16384-64; solid=-1; tex=-1; }
/* order 1: numbers for places of the drawing chip or of what the signal processor keeps */
static u32* sets; static inline void begin(void) { p[0]=1; sets=p+1; p+=2; } static inline void set(u32 a,u32 v) { p[0]=a; p[1]=v; p+=2; } static inline void done(void) { *sets=(p-sets-1)>>1; }
#define ONE 0x3F800000u
static inline void solid_is(int a) { static const u32 T[3]={0x437F0000u,0x43300000u,0x43100000u}; if (a!=solid) { solid=a; begin(); set(SOLID,T[a]); done(); } }
void stage_state(int id,int how) { u32 z=1|8|1<<8|1<<9|1<<14,hole=id==4,glass=id==7||id==9||(id==8&&!(how&NOFOG)),glow=id==8&&(how&NOFOG); if (id==tex&&how==state) return; if (p>end) return; tex=id; state=how; if (!(how&NODEPTH)) { z|=16|3<<5; if (!glass&&!glow) z|=1<<10; } solid=0;
	begin(); set(NOP,0); set(FBZMODE,z); set(FOGMODE,how&NOFOG?0:1); set(ALPHAMODE,hole?1|4<<1|0x7Fu<<24|4<<16:glass?16|1<<8|5<<12|4<<16:glow?16|1<<8|4<<12|4<<16:0); set(COLORPATH,1|1<<2|1<<10|1<<13|1<<19|1<<22|1<<26|1<<27); set(TEXMODE,1|2|4|(id==4||id==7||id==8||id==9?12u:10u)<<8|1<<12|1<<18|1<<21|1<<27); set(TEXBASE,id*(176128u/8)); set(SOLID,0x437F0000u); set(KEPT+11,how&BOTHSIDES?ONE|1u<<31:0); done(); }
static inline u32 turned(u32 c) { return (c&255)<<16|(c&0xFF00)|(c>>16&255); }
void stage_clear(u32 c) { begin(); set(NOP,0); set(FBZMODE,1|1<<8|1<<9|1<<10|1<<14); set(COLOR1,turned(c)); set(ZACOLOR,0xFFFF); set(FILL,0); done(); tex=-1; }
void stage_fog(u32 c,int from,int to) { static u32 T[32]; static int a=-1,b=-1; int i; if (a!=from||b!=to) { u32 f[65]; a=from; b=to; for (i=0;i<65;++i) { s32 w=(64<<(3+(i>>2)>19?19:3+(i>>2)))/(8-(i&3))-(from<<8),d=(to-from)<<8; f[i]=w<0?0:w>=d?255:(u32)w*255/(u32)d; } for (i=0;i<32;++i) { u32 x=(f[i*2+1]-f[i*2])*4,y=(f[i*2+2]-f[i*2+1])*4; if (x>252) x=252; if (y>252) y=252; T[i]=x|f[i*2]<<8|y<<16|f[i*2+1]<<24; } }
	begin(); set(NOP,0); for (i=0;i<32;++i) set(FOGTABLE+i,T[i]); set(FOGCOLOR,turned(c)); done(); }
static const s32 LIGHT[4]={(s32)(.45*65536),(s32)(.78*65536),(s32)(-.43*65536),(s32)(.42*65536)};
void stage_eye(const float* m) { int i; const s32* q=&m->v; *p++=4; for (i=0;i<12;++i) *p++=q[i]; for (i=0;i<4;++i) *p++=LIGHT[i]; }
void stage_light(int plain) { begin(); set(KEPT-8,plain?0:0x3EE66666); set(KEPT-7,plain?0:0x3F47AE14); set(KEPT-6,plain?0:0xBEDC28F6); set(KEPT-5,plain?ONE:0x3ED70A3D); done(); }
static inline void model(u32 at,const s32* m,s32 r,s32 g,s32 b) { u32* q=p; int i; if (q>end) { ++lost; return; } q[0]=2; q[1]=at; q+=2; for (i=0;i<12;++i) q[i]=m[i]; q[12]=r; q[13]=g; q[14]=b; p=q+15; }
static inline u32 ready(u32 e) { stage_state(e>>28,(e>>24&7)<<3); return e&0xFFFFFF; }
void stage_mesh(int id,const float* m,u32 c,int bright) { u32 at=ready(((const u32*)(DATA+AT_MODEL))[id]); solid_is(0); bright<<=12; model(at,&m->v,(c&255)*bright,(c>>8&255)*bright,(c>>16&255)*bright); }
void stage_put(int id,const float* m,int s) { u32 at=((const u32*)(DATA+AT_LAND))[id+s]; if (at) { at=ready(at); solid_is(0); model(at,&m->v,255<<16,255<<16,255<<16); } }
void stage_shadow(int id,float x,float y,float z) { s32 m[12]={0xE666,0,0,0,65536,0,0,0,0xE666,x.v,y.v,z.v}; u32 at=ready(((const u32*)(DATA+AT_LAND))[id]); solid_is(2); model(at,m,0,0,0); }
static inline void square(s32 x,s32 y,s32 z,s32 w,s32 h,s32 s0,s32 t0,s32 s1,s32 t1,u32 c) { u32* q=p; if (q>end) { ++lost; return; } q[0]=3; q[1]=x; q[2]=y; q[3]=z; q[4]=w; q[5]=h; q[6]=s0<<15; q[7]=t0<<15; q[8]=s1<<15; q[9]=t1<<15; q[10]=(c&255)<<16; q[11]=(c>>8&255)<<16; q[12]=(c>>16&255)<<16; q[13]=(c>>24)<<16; p=q+14; solid=-1; } /* the places in the picture count halves */
void stage_card(float x,float y,float z,float w,float h,int mirrored,u32 c) { s32 a=x.v<0?-x.v:x.v,b=y.v<0?-y.v:y.v; if (a-w.v>z.v||b-h.v>z.v) return; square(x.v,y.v,z.v,w.v,h.v,mirrored?511:1,1,mirrored?1:511,511,c); }
void stage_area(int x,int y,int w,int h,u32 c) { square((x*2+w-640)<<15,(480-y*2-h)<<15,FOCUS<<16,w<<15,h<<15,16,400,96,496,c); }
void stage_letter(int n,int x,int y,int k,u32 c) { int s=(n&15)*32,t=(n>>4)*64; square((x*2+16*k-640)<<15,(480-y*2-32*k)<<15,FOCUS<<16,k<<19,k<<20,s+1,t+1,s+31,t+63,c); }
/* it tells twice: 1 when the picture is drawn, 2 when it is on the screen */
void stage_finish(void) { while (!(LINK&3)); }
static void go(void) { bank^=1; serial=(serial+1)&255; LINK=1u<<28|1u<<29|1u<<22|bank<<24|serial; open_list(); while ((LINK&0xFFFC)!=serial<<2); }
void stage_show(void) { u32 n; *p++=6; n=p-(u32*)SHARED; if (n>mostwords) mostwords=n; if (serial) while ((LINK&3)!=2); go(); }
/* ---- sound: three numbers for the sound processor's program */
static void sound(int what,int loud) { static u8 n; R8(0x7D030001)=what; R8(0x7D030002)=loud; R8(0x7D030000)=++n; }
void stage_play(void) { sound(1,0); } void stage_quiet(void) { sound(2,0); } void stage_noise(int loud) { sound(3,loud); }
/* ---- the start */
extern "C" void board_main(void) { u32 i,t; const u32* d=(const u32*)(DATA+AT_DSP); R8(0x7D010007)=0; R8(0x7D010004)=0; for (i=0;i<0x100;i+=4) R32(0x74000000+i)=0; for (i=0;i<0x20000;i+=4) R32(0x74020000+i)=0; for (i=0;i<0x40000;i+=4) R32(0x74040000+i)=0;
	stage_time(); LINK=0; for (i=0;i<(DATASIZE-AT_DSP)/4;++i) R32(SHARED+i*4)=d[i]; t=stage_time(); while (stage_time()-t<1000); R8(0x7D010004)=0x80; bank=1; LINK=1u<<28|1u<<29|1u<<22|bank<<24; open_list(); for (i=0;i<TEXTURES;++i) { begin(); set(TEXMODE,(i==4||i==7||i==8||i==9?12u:10u)<<8); set(TLOD,32<<6); set(TEXBASE,i*(176128u/8)); done(); *p++=5; *p++=0x3600000+i*PICWORDS; }
	t=stage_time(); while (stage_time()-t<100000); game(); for (;;); }
#endif
