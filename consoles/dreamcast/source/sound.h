/* the music: "RIFFAGE", guitar and drums by go-on-git-boy. The sound processor unpacks it by itself: its program (sound7.c) and the packed track go to the sound memory */
#include "sound7.h"
extern const u32 track[],track_end[];
#define BOX7 ((vu32*)0xA0807F00)
static void sound7(void) { R(0xA0702800)=0xF; R(0xA0702C00)|=1; vu32* o=(vu32*)0xA0800000; for (int i=0;i<0x10000/4;i++) o[i]=i<sizeof prog7/4?prog7[i]:0; o=(vu32*)0xA0810000; for (const u32* p=track;p<track_end;) *o++=*p++;
	for (int c=0;c<2;c++) { vu32* v=(vu32*)(0xA0700000+(8+c)*0x80); u32 at=0x8000+c*0x4000; v[0]=0x8000; v[1]=at; v[2]=0; v[3]=8192; v[4]=0x1f; v[5]=0x1f; v[6]=(u32)(-1&15)<<11|462; v[9]=0xF00|(c?0x0F:0x1F); v[10]=0x24; } for (int c=0;c<2;c++) *(vu32*)(0xA0700000+(8+c)*0x80)=(c?0xC000:0x4000)|(1<<9); R(0xA0702C00)&=~1u; }
static void play(float second) { BOX7[1]=(u32)(int)(second*250)*128; BOX7[3]=((u32)track_end-(u32)track)&~127u; BOX7[0]=BOX7[0]+1; }
