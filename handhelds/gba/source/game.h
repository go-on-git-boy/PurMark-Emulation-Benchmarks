/* game.h : what both parts of the program share */
typedef unsigned char u8; typedef signed char s8; typedef unsigned short u16; typedef short s16; typedef unsigned u32; typedef int s32;
#define R16(a) (*(volatile u16*)(0x04000000+(a)))
#define R32(a) (*(volatile u32*)(0x04000000+(a)))
#define VRAM 0x06000000
#define IW __attribute__((section(".iwram")))
#define OV0 __attribute__((section(".ov0.text"))) /* the fast memory is small: each scene brings its own program and data to the same place */
#define OV1 __attribute__((section(".ov1.text")))
#define OV2 __attribute__((section(".ov2.text")))
#define OVB0 __attribute__((section(".ovb0"),aligned(4)))
#define OVB1 __attribute__((section(".ovb1"),aligned(4)))
#define OVB2 __attribute__((section(".ovb2"),aligned(4)))
#define OVB3 __attribute__((section(".ovb3"),aligned(4)))
#define EW __attribute__((section(".ewram"),aligned(4)))
#ifndef HEAVY
#define HEAVY 1 /* 0: as heavy as version 1 was, only for comparing */
#endif
extern volatile u32 tick; enum { lev=HEAVY };
#define BY(a,b) (lev?(b):(a)) /* how much in version 1 and in version 2 */
/* fast.c: lies in the fast memory, as ARM code */
typedef struct { const s8* p; u32 pos,step,end; s32 vol,fade; u32 loop; } Voice; extern Voice voice[12];
typedef struct { s16 pa,pb,pc,pd; s32 x,y; s16 qa,qb,qc,qd; s32 u,v; } Line; /* two turned layers in one line of the picture */
void IW ground(Line* l,s32 px,s32 pz,s32 c,s32 s,s32 high); void IW maze_out(u16* page,s32 px,s32 pz,u32 yaw); extern u16 far_[240]; void IW plasma(u32 t);
extern u8 walltex[16384],flattex[2048]; extern u8 mazemap[256]; void IW sound_mode(int on);
extern const s8* waves; extern const u16 *wave_from,*tune_,*bass_,*high_; extern const u32 *inverse_,*texstep_; extern const s16 *ray_,*fine_; extern u8 song; extern u8 noise_;
