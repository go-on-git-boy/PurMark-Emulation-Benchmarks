/* sound.h : the music comes packed from the cartridge while it plays, 720 bytes for every picture of the television, left and right. The sound chip's program unpacks and mixes it. 38,400 steps a second */
#include "music.h"
#ifndef LEVEL
#define LEVEL 0x6500          /* 0x7FFF is the music as it is */
#endif
extern char _bss[]; static Gfx al[2][420] ALIGN16; static s16 pcm[4][640*2] ALIGN16; static u8 mus[2][720] ALIGN16; static s16 mst[2][16] ALIGN16; static int ab,pb,mb,mpos=-1; static u32 heard; static int fresh;
static void fetch(int k,int n) { IO(0x4600000)=PHYS(mus[k]); IO(0x4600004)=0x10001000u+((PHYS(_bss)-0x400+15)&~15)+n*720; IO(0x460000C)=719; }
static void play(float second) { while (IO(0x4600010)&3); mb=0; mpos=(int)(second*60); if (mpos>=MUSIC_LEN) mpos=-1; else fetch(0,mpos); fresh=1; }
static int sound(void) { Gfx* save=g; g=al[ab]; C(0x07000000,0); int play=mpos>=0&&mpos<MUSIC_LEN; for (int c=0;c<4;c++) { C(0x02000440,0x280);
		if (play) { C(0x0B000100,PHYS(book_music)); for (int k=0;k<2;k++) { u32 src=PHYS(mus[mb]+k*360+c*90); C(0x080002B0,104); C(0x04000000,src&~7); C(0x080002B0|(src&7),320); C(0x01000000|(fresh&&c==0?1:0)<<16,PHYS(mst[k])); C(0x08000000,0x140); C(0x0C000000|LEVEL,0x20<<16|(k?0x580:0x440)); } }
		C(0x08000000,0x280); C(0x0D000000,0x440<<16|0x580); C(0x06000000,PHYS(pcm[pb]+c*320)); }
	fresh=0; int n=g-al[ab]; g=save; flush(al[ab],n*8); return n; }
/* one round for every picture of the television that went by, so the music never waits for the pictures */
static void music_step(void) { u32 now=vtick; if (now-heard>4) heard=now-1; while (heard!=now) { heard++; while (IO(0x4600010)&3); int n=sound(); task(2,au_data,0x800,al[ab],n*8); await(M_SP); if (mpos>=0) { mpos++; if (mpos<MUSIC_LEN) { mb^=1; fetch(mb,mpos); } } ab^=1; while (IO(0x450000C)&0x80000000) await(M_AI); IO(0x4500000)=PHYS(pcm[pb]); IO(0x4500004)=2560; pb=pb+1&3; } }
static void sound_ready(void) { au_data[0]=1; au_data[0x28/4]=0x1e24138c; au_data[0x30/4]=0xf0000f00; flush(au_data,sizeof au_data); flush(book_music,sizeof book_music); IO(0x4500008)=1; IO(0x4500010)=48681812/38400; IO(0x4500014)=15; heard=vtick-2; }
