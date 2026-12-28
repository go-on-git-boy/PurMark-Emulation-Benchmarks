/* game.h : what the parts of the game share */
typedef unsigned char u8; typedef signed char s8; typedef unsigned short u16; typedef short s16; typedef unsigned long u32; typedef long s32;
#define VDP (*(volatile u16*)0xC00004)
#define VDPL (*(volatile u32*)0xC00004)
#define DATA (*(volatile u16*)0xC00000)
typedef struct { s16 y; u8 size,z; s32 what_x; } Pc; /* one of the console's own small pictures, up to 4 by 4 squares; what_x: its first square * 65536 + x */
#define PC(y,size,what,x) {y,size,0,((s32)(what)<<16)+(x)}
typedef struct { u16 n,squares; const u8* data; const Pc *p,*q; } Img; /* a thing made of them; q: mirrored */
extern volatile u16 tick; extern const u16* volatile hint_from; extern volatile u16 hint_on;
 void wipe_buf(void* p,int blocks_of_32);
void fill_(void* to,u32 v,int n); /* n longs, a multiple of 8 */
void lean_(void* to,s32 at,s32 step,int n); void road_loop(void); extern u16 hint_ram[16];
extern const u8 blob_[],sub_[],sub_end[],fart_[],fart_end[];
