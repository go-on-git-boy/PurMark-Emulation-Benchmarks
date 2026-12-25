/* sound.c : the program of the sound processor (68000 at 16 MHz with the sample chip RF5C400), own work. The main processor leaves three numbers: a count that says there is something new, what to do, how loud */
typedef unsigned char u8; typedef unsigned short u16; typedef unsigned u32;
#define CHIP(r) (*(volatile u16*)(0x200000+(r)*2))
#define BOX(r) (*(volatile u8*)(0x300001+(r)*2))
#define TUNE 188160u
static const u8 HOW[12]={0,2,5,8,12,17,22,28,35,43,53,65}; /* how much softer, in steps of the chip */
static void voice(int v,u32 from,u32 end,u16 step,u16 pan,u16 soft,int loops) { u32 size=end-from+1; int b=0x400+v*32; CHIP(1)=v; if (!loops) { end+=32; size=32; } /* runs on in the silence behind it */
	CHIP(b)=(from>>16)<<8; CHIP(b+1)=from; CHIP(b+2)=step; CHIP(b+3)=end; CHIP(b+4)=(size>>16)<<8|end>>16; CHIP(b+5)=size; CHIP(b+6)=pan; CHIP(b+7)=0xFFFF; CHIP(b+8)=soft; CHIP(b+9)=0x100; CHIP(b+12)=0x100; CHIP(b+14)=0x100; CHIP(1)=0x60|v; }
void sound(void) { u8 had=0,n; int v,k=0; for (v=0;v<32;++v) CHIP(1)=v; for (;;) { n=BOX(0); if (n==had) continue; had=n; n=BOX(1);
	if (n==1) for (v=0;v<4;++v) voice(v,v&1?TUNE:0,v&1?TUNE*2-1:TUNE-1,0x5000,v&1?0x00FF:0xFF00,v<2?0:SOFT,1);
	if (n==2) for (v=0;v<4;++v) CHIP(1)=v;
	if (n==3) { n=BOX(2); k=(k+1)&3; voice(4+k,TUNE*2,TUNE*2+23999,n>150?0x5000:0x5600,k&1?0x0C00:0x000C,n>150?0:12,0); } } }
