/* the start program for the Amiga CD32: it finds the file BENCH on the disc, loads it and starts it. Written from scratch, no part of Commodore's system */
typedef unsigned char u8; typedef unsigned short u16; typedef unsigned int u32;
#include "cdrom_cd32.h"
#define COLOUR(v) (*(volatile u16*)0xDFF180=(v))
static void fail(u32 c) { for (;;) { COLOUR(c); cd_wait(100000); COLOUR(0); cd_wait(100000); } }
static u32 load(u32 at,u32 n,u8* to) { u32 done=0,i,wait=0; const u32 *s; u32* d=(u32*)to; if (!cd_go(at,at+n+64,1)) return 0; AK32(0x24)=0x3C000000; /* 16 places at a time: Akiko always fills the highest free one first */
	while (done<n) { u32 slot=15-(done&15); if (!(done&15)&&!wait) AK16(0x20)=0xFFFF; if (AK16(0x20)>>slot&1) { if (++wait>3000000) return 0; continue; } wait=0; s=(const u32*)(cd_buf+slot*4096+16); COLOUR(done&8?0x024:0x012); for (i=0;i<64;++i) { *d++=*s++; *d++=*s++; *d++=*s++; *d++=*s++; *d++=*s++; *d++=*s++; *d++=*s++; *d++=*s++; } ++done; }
	AK32(0x24)=0x60000000; cd_wait(2000); cd_stop(); return 1; }
void rom_main(void) { u8 *t=(u8*)0x1D0000; u32 at,len,i; for (i=0x1C0000;i<0x1F5000;i+=4) *(u32*)i=0; COLOUR(0x012); cd_open((u8*)0x1E0000,(u8*)0x1F0000); cd_await(10); if (!cd_start()) fail(0xF00); if (!load(16,1,t)) fail(0xFF0); at=*(u32*)(t+156+6); if (!load(at,1,t)) fail(0xF0F);
	for (i=0;i<2048&&t[i];i+=t[i]) { u8* n=t+i+33; if (n[0]=='B'&&n[1]=='E'&&n[2]=='N'&&n[3]=='C'&&n[4]=='H') { at=*(u32*)(t+i+6); len=*(u32*)(t+i+14); if (!load(at,(len+2047)>>11,(u8*)0x80000)) fail(0x0FF); AK32(0x24)=0; COLOUR(0); ((void(*)(u32,u32))(0x80000+32))(0,0xCD32CD32); } } fail(0xFFF); }
