/* game.h : what the parts of the game share */
typedef unsigned char u8; typedef signed char s8; typedef unsigned short u16; typedef short s16; typedef unsigned long u32; typedef long s32;
#define VDP (*(volatile u16*)0xC00004)
#define VDPL (*(volatile u32*)0xC00004)
#define DATA (*(volatile u16*)0xC00000)
extern volatile u16 tick; extern const u16* volatile hint_from; extern volatile u16 hint_on;
void call_land(const void* code,const u8* tex,u8* to,const s16* tab); void columns(int n,const u16* tall,const u8* const* from,u8* to,const void* code); void wipe_buf(void* p,int blocks_of_32);
extern const u32 land_code1[96],land_code2[96],wall_code1[],wall_code2[]; extern const u8 land1[],land2[],walls1[],walls2[],speech[],speech_end[];
