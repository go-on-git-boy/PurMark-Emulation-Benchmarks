/* surface.h : how the surfaces look: orders for the graphics chip that never change. A picture is in the chip's small memory (4096 bytes) only while it is used, so every change of the surface loads it anew */
typedef struct { u32 a,b; } Gfx; typedef struct { s16 x,y,z,f,s,t; u8 c[4]; } Vtx; typedef struct { u8 kind; const Gfx* d; } Group; typedef struct { const Group* g; int n; float scale,reach,at[3]; } Part;
#define ALIGN16 __attribute__((aligned(16)))
#include "data.h"
#define SYNC_ {0xE7000000u,0}
#define ENDS {0xDF000000u,0}
#define COMB(a0,b0,c0,d0,Aa0,Ab0,Ac0,Ad0,a1,b1,c1,d1,Aa1,Ab1,Ac1,Ad1) {0xFC000000u|((a0)&15)<<20|((c0)&31)<<15|((Aa0)&7)<<12|((Ac0)&7)<<9|((a1)&15)<<5|((c1)&31),((b0)&15u)<<28|((d0)&7)<<15|((Ab0)&7)<<12|((Ad0)&7)<<9|((b1)&15)<<24|((Aa1)&7)<<21|((Ac1)&7)<<18|((d1)&7)<<6|((Ab1)&7)<<3|((Ad1)&7)}
enum { CMB=0,T0=1,T1=2,PRIM=3,SHD=4,ENVC=5,ONE=6,ENVA=12,ZERO=31 };
static const Gfx looks[][1]={
	{COMB(T0,ZERO,SHD,ZERO,7,7,7,T0,ZERO,ZERO,ZERO,CMB,7,7,7,CMB)},            /* L_PICTURE: picture times light */
	{COMB(T0,T1,ENVA,T1,7,7,7,ONE,CMB,ZERO,SHD,ZERO,7,7,7,ONE)},                /* L_LIVE: the picture laid over itself, times light */
	{COMB(PRIM,ENVC,T0,ENVC,7,7,7,ONE,CMB,ZERO,SHD,ZERO,7,7,7,ONE)},            /* L_RANGE: between two colours, times light */
	{COMB(ZERO,ZERO,ZERO,SHD,7,7,7,SHD,ZERO,ZERO,ZERO,CMB,7,7,7,CMB)},          /* L_PLAIN: only light */
	{COMB(ZERO,ZERO,ZERO,SHD,T0,7,SHD,7,ZERO,ZERO,ZERO,CMB,7,7,7,CMB)},         /* L_SHAPE: the picture says how much, the light says which colour */
	{COMB(T0,ZERO,SHD,ZERO,7,7,7,SHD,ZERO,ZERO,ZERO,CMB,7,7,7,CMB)},            /* L_FIRE */
	{COMB(T0,ZERO,SHD,ZERO,T0,7,SHD,7,ZERO,ZERO,ZERO,CMB,7,7,7,CMB)},           /* L_GHOST: a picture that can fade away */
	{COMB(ZERO,ZERO,ZERO,PRIM,T0,7,PRIM,7,ZERO,ZERO,ZERO,CMB,7,7,7,CMB)} };     /* L_LETTER */
enum { L_PICTURE,L_LIVE,L_RANGE,L_PLAIN,L_SHAPE,L_FIRE,L_GHOST,L_LETTER };
#define PALETTE(p) {0xFD100000u,(u32)(p)},{0xE8000000u,0},{0xF5000100u,0x07000000u},{0xE6000000u,0},{0xF0000000u,0x07000000u|15u<<14},SYNC_
#define LOADT(p,all,line) {0xFD100000u,(u32)(p)},{0xF5100000u,0x07000000u},{0xE6000000u,0},{0xF3000000u,0x07000000u|((all)/2-1)<<12|(2048/((line)/8))},SYNC_
enum { CI4=2<<2,I4_=4<<2,I8_=4<<2|1,RGBA=2 };
#define TILE(n,kind,line,w,h,lw,lh,clamp) {0xF5000000u|(kind)<<19|((line)/8)<<9,(n)<<24|((clamp)?2u<<18|2u<<8:0)|(lh)<<14|(lw)<<4},{0xF2000000u,(n)<<24|((w)-1)<<14|((h)-1)<<2}
/* the same with twice (15) or four times (14) as many points along t */
#define CLOSER(k,n,kind,line,w,h,lw,lh) {0xF5000000u|(kind)<<19|((line)/8)<<9,(n)<<24|(lh)<<14|(k)<<10|(lw)<<4},{0xF2000000u,(n)<<24|((w)-1)<<14|((h)-1)<<2}
#define T_CI(n) static const Gfx t_##n[] ALIGN16={SYNC_,PALETTE(pl_##n),LOADT(tx_##n,2048,32),TILE(0,CI4,32,64,64,6,6,1),ENDS};
T_CI(fur0) T_CI(fur1) T_CI(fur2) T_CI(fur3) T_CI(fur4) T_CI(fur5) T_CI(fur6) T_CI(iris0) T_CI(iris1) T_CI(iris2) T_CI(iris3) T_CI(grid) T_CI(amp) T_CI(lid)
static const Gfx t_white[] ALIGN16={SYNC_,PALETTE(pl_white),LOADT(tx_white,512,16),TILE(0,CI4,16,32,32,5,5,1),ENDS};
static const Gfx t_wound[] ALIGN16={SYNC_,PALETTE(pl_wound),LOADT(tx_wound,1024,32),TILE(0,CI4,32,64,32,6,5,1),ENDS};
static const Gfx t_cells[] ALIGN16={SYNC_,LOADT(tx_cells,4096,128),TILE(0,RGBA,128,64,32,6,5,1),ENDS};
static const Gfx t_car[] ALIGN16={SYNC_,LOADT(tx_car,4096,128),TILE(0,RGBA,128,64,32,6,5,1),ENDS};
static const Gfx t_tongue[] ALIGN16={SYNC_,{0xFA000000u,LIGHT_tongue},{0xFB000000u,DARK_tongue},LOADT(tx_tongue,4096,64),TILE(0,I4_,64,128,64,7,6,0),ENDS};
static const Gfx t_floor[] ALIGN16={SYNC_,{0xFA000000u,LIGHT_floor},{0xFB000000u,DARK_floor},LOADT(tx_floor,4096,64),TILE(0,I4_,64,128,64,7,6,0),ENDS};
static const Gfx t_leather[] ALIGN16={SYNC_,{0xFB000000u,128},LOADT(tx_leather,4096,32),CLOSER(15,0,I4_,32,64,128,6,7),CLOSER(15,1,I4_,32,64,128,6,7),ENDS};
static const Gfx t_wall[] ALIGN16={SYNC_,{0xFB000000u,128},PALETTE(pl_wall),LOADT(tx_wall,2048,32),TILE(0,CI4,32,64,64,6,6,0),TILE(1,CI4,32,64,64,6,6,0),ENDS};
static const Gfx t_sky[] ALIGN16={SYNC_,{0xFB000000u,128},LOADT(tx_sky,4096,64),TILE(0,I8_,64,64,64,6,6,0),TILE(1,I8_,64,64,64,6,6,0),ENDS};
static const Gfx t_glow[] ALIGN16={SYNC_,LOADT(tx_glow,2048,32),TILE(0,I4_,32,64,64,6,6,1),ENDS};
static const Gfx t_smoke[] ALIGN16={SYNC_,LOADT(tx_smoke,2048,32),TILE(0,I4_,32,64,64,6,6,0),ENDS};
static const Gfx t_drool[] ALIGN16={SYNC_,LOADT(tx_smoke,2048,32),CLOSER(14,0,I4_,32,64,64,6,6),ENDS};
static const Gfx t_little[] ALIGN16={SYNC_,PALETTE(pl_little),LOADT(tx_little,512,16),TILE(0,CI4,16,32,32,5,5,1),ENDS};
static u8 tx_fire[1024] ALIGN16; static u16 pl_fire[16] ALIGN16; static const Gfx t_fire[] ALIGN16={SYNC_,PALETTE(pl_fire),LOADT(tx_fire,1024,16),TILE(0,CI4,16,32,64,5,6,1),ENDS};
static const Gfx t_font[] ALIGN16={SYNC_,LOADT(tx_font,3840,64),TILE(0,I4_,64,128,60,7,6,1),ENDS};
static const Gfx t_thin[] ALIGN16={SYNC_,LOADT(tx_thin,3840,64),TILE(0,I4_,64,128,60,7,6,1),ENDS};
static const Gfx t_none[]={ENDS};
enum { S_FUR,S_IRIS=8,S_GRID=12,S_WHITE,S_WOUND,S_CELLS,S_CAR,S_AMP,S_LID,S_TONGUE,S_FLOOR,S_LEATHER,S_WALL,S_SKY,S_GLOW,S_SMOKE,S_LITTLE,S_FIRE,S_FONT,S_THIN,S_NONE,S_LOGO,S_GHOST,S_DROOL };
static const struct { const Gfx* d; u8 look,pal; } surf[]={{t_fur0,L_PICTURE,1},{t_fur1,L_PICTURE,1},{t_fur2,L_PICTURE,1},{t_fur3,L_PICTURE,1},{t_fur4,L_PICTURE,1},{t_fur5,L_PICTURE,1},{t_fur6,L_PICTURE,1},{t_fur0,L_PICTURE,1},{t_iris0,L_PICTURE,1},{t_iris1,L_PICTURE,1},{t_iris2,L_PICTURE,1},{t_iris3,L_PICTURE,1},{t_grid,L_PICTURE,1},{t_white,L_PICTURE,1},{t_wound,L_PICTURE,1},{t_cells,L_PICTURE,0},{t_car,L_PICTURE,0},{t_amp,L_PICTURE,1},{t_lid,L_PICTURE,1},{t_tongue,L_RANGE,0},{t_floor,L_RANGE,0},{t_leather,L_LIVE,0},{t_wall,L_LIVE,1},{t_sky,L_LIVE,0},{t_glow,L_SHAPE,0},{t_smoke,L_SHAPE,0},{t_little,L_PICTURE,1},{t_fire,L_FIRE,1},{t_font,L_LETTER,0},{t_thin,L_LETTER,0},{t_none,L_PLAIN,0},{t_font,L_SHAPE,0},{t_little,L_GHOST,1},{t_drool,L_SHAPE,0}};
