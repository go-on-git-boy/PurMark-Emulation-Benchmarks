/* boot.c : a start program for the ST-V board, for emulators that ask for one. It copies the game from the cartridge to memory and starts it. It shows nothing and has no menu, no test mode and no check of the cartridge */
typedef unsigned u32; typedef unsigned short u16; typedef unsigned char u8;
#define R32(a) (*(volatile u32*)(a))
#define R8(a) (*(volatile u8*)(a))
/* the game's chip sits on every second byte */
static u32 chip(u32 at) { u32 v=0; for (int i=0;i<4;i++) v=v<<8|R8(0x22000001+(at+i)*2); return v; }
void boot(void) { R32(0x25FE00A0)=0xBFFF; R32(0x25FE00A4)=0; R32(0x25FE00B0)=0x1FF01FF0; R32(0x25FE00B4)=0x1FF01FF0; R32(0x25FE00B8)=0x1F; for (u32 a=0x26002000;a<0x26100000;a+=4) R32(a)=0;
	R8(0x2010007D)=3; R8(0x2010007F)=0; R8(0x20100079)=0x1F; R8(0x20100075)=0; /* first of the four cartridge places */ for (volatile u32 i=0;i<20000;i++); u32 to=chip(16),n=chip(20); for (u32 i=0;i<n;i+=4) R32((to|0x20000000)+i)=chip(256+i); ((void(*)(void))to)(); for (;;); }
