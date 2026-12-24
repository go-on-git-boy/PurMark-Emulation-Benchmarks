/* hw.h : the console's own part: three pictures in memory, one call from the console's own start program for every picture, one when half of the sound is used up */
typedef signed int s32;
#define R32(a) (*(volatile u32*)(a))
#define COLOR(r,g,b) (u16)((r)<<11|(g)<<6|(b))
#define RATE 22076
#define PUT_SOUND(o,s) { u16 q=(u16)(s)^0x8000; o[0]=q; o[1]=q; o[2]=q; o[3]=q; o+=4; }
static u32 pic_[3][320*240/2]; static u8 back_=1; static u16 ring[4096] __attribute__((aligned(8192)));
#define FB_ ((u16*)pic_[back_])
static void flip_(void) { R32(0x08090020)=back_; if (++back_==3) back_=0; }
volatile u16 tick;
#include "fb.h"
static u8 half_;
static void on_picture(void) { R32(0x08010084)=1; tick+=2; }
static void on_sound(void) { sound_((s16*)ring+(half_?2048:0),512); half_^=1; }
void game(void);
void start(void) { u16 i; R32(0x0801002c)=0; R32(0x08010048)=0; R32(0x08010064)=0; R32(0x08010004)=0; R32(0x08010000)=0;
	for (i=0;i<4096;i++) ring[i]=0x8000;
	for (i=0;i<3;i++) R32(0x08070000+i*4)=(u32)pic_[i]; R32(0x08090020)=0; R32(0x08030000)=1; R32(0x0803000c)=0;
	R32(0xA00416C0)=(u32)on_picture; R32(0xA00416D4)=(u32)on_sound; R32(0x08010084)=3; R32(0x08010080)=1;
	R32(0x0821003c)=3; R32(0x08051080)=(u32)ring&0xFFFF; R32(0x08051084)=(u32)ring>>16; R32(0x08070054)=(u32)ring; R32(0x08051064)=1222; R32(0x08051474)=0; R32(0x08051088)=0xC007; R32(0x08051034)=0x1081;
	game(); }
