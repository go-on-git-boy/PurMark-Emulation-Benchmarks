/* Program for the sound processor (ARM7): unpacks the music (4 bits a sample, stereo, 32000 Hz), adds the echo of a small room and writes two rings of samples that channels 8 and 9 play */
typedef volatile unsigned vu32; typedef unsigned u32;
#define RING(c) ((vu32*)(0x8000+(c)*0x4000)) /* 8192 samples of 16 bits each, two in a word */
#define BOX  ((vu32*)0x7F00) /* 0: a new number starts the music, 1: at this byte, 2: samples made so far */
#define ROOM(c) ((int*)(0x2000+(c)*0x2000)) /* 2048 places each */
#define MUSIC ((const unsigned char*)0x10000)
__asm__(".section .text.start\n.globl _start\n_start: b go\n b .\n b .\n b .\n b .\n b .\n b .\n subs pc,lr,#4\ngo: mov sp,#0x7F00\n b main\n.text\n");
static const int grow[8]={230,230,230,230,307,409,512,614}; extern const u32 length;
static int value[2],width[2];
void main(void) { u32 run=0,at=0,end=0,made=0; int w=0,room=0;
	for (;;) { *(vu32*)0x80280C=8<<8; u32 play=*(vu32*)0x802814&0x1fff; if (((w-play)&0x1fff)>2048) continue; /* far enough ahead */
		if (BOX[0]!=run) { run=BOX[0]; at=BOX[1]; end=BOX[3]; for (int c=0;c<2;c++) { value[c]=0; width[c]=127; } }
		for (int c=0;c<2;c++) { const unsigned char* p=MUSIC+at; int x=value[c],s=width[c],shift=c*4,q=room; int* r=ROOM(c); vu32* o=RING(c)+(w>>1); u32 first=0; int on=at<end;
			for (int i=0;i<128;i++) { if (on) { int n=*p++>>shift,k=n&7,e=(1+2*k)*s>>3; if (n&8) { x-=e; if (x<-32768) x=-32768; } else { x+=e; if (x>32767) x=32767; } s=s*grow[k]>>8; if (s<127) s=127; if (s>24576) s=24576; } else x-=x>>6;
				int back=r[q],y=x+(back>>3); r[q]=(x>>1)+(back>>2); q=(q+1)&2047; if (y>32767) y=32767; if (y<-32768) y=-32768; if (i&1) *o++=first|(u32)y<<16; else first=y&0xffff; }
			value[c]=x; width[c]=s; if (c) room=q; }
		if (at<end) at+=128; w=(w+128)&0x1fff; made+=128; BOX[2]=made; } }
