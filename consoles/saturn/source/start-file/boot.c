/* boot.c : a small start program for the Sega Saturn, for emulators that ask for one. It reads the disc's first file the way every disc describes it (ISO 9660) and starts it. It shows nothing and has no menu, no memory manager and no check of the disc */
typedef unsigned u32; typedef unsigned short u16; typedef unsigned char u8;
#define R16(a) (*(volatile u16*)(a))
#define R32(a) (*(volatile u32*)(a))
#define HIRQ R16(0x25890008)
static u16 cr[4];
static void order(u32 a,u32 b,u32 c,u32 d) { HIRQ=0xFFFE; R16(0x25890018)=a; R16(0x2589001C)=b; R16(0x25890020)=c; R16(0x25890024)=d; for (volatile u32 i=0;i<400000&&!(HIRQ&1);i++); cr[0]=R16(0x25890018); cr[1]=R16(0x2589001C); cr[2]=R16(0x25890020); cr[3]=R16(0x25890024); }
static void sectors(u32 fad,u32 n,u32 to) { order(0x1080|fad>>16&15,fad,0x0080|n>>16,n); volatile u32* p=(volatile u32*)to; while (n) { order(0x5100,0,0,0); u32 k=cr[3]; if (!k||k>200) { for (volatile u32 i=0;i<2000;i++); continue; } if (k>n) k=n; if (k>16) k=16; HIRQ=0xFFFD&~0x80; order(0x6300,0,0,k); for (volatile u32 i=0;i<400000&&!(HIRQ&2);i++); for (u32 i=0;i<k*512;i++) *p++=R32(0x25818000); order(0x0600,0,0,0); for (volatile u32 i=0;i<400000&&!(HIRQ&0x80);i++); n-=k; } }
static u32 le(const u8* p) { return p[0]|p[1]<<8|p[2]<<16|(u32)p[3]<<24; }
void boot(void) { R32(0x25FE00A0)=0xBFFF; R32(0x25FE00A4)=0; R32(0x25FE00B0)=0x1FF01FF0; R32(0x25FE00B4)=0x1FF01FF0; R32(0x25FE00B8)=0x1F; for (u32 a=0x26002000;a<0x26100000;a+=4) R32(a)=0;
	for (volatile u32 i=0;i<200000;i++); do { for (volatile u32 i=0;i<20000;i++); order(0,0,0,0); } while ((cr[0]>>8&15)==0||(cr[0]>>8&15)>9);
	HIRQ=0xFDFF; order(0xE000,0,0,0); for (volatile u32 i=0;i<3000000&&!(HIRQ&0x200);i++); order(0x48FC,0,0,0); for (volatile u32 i=0;i<20000;i++); order(0x6000,0,0,0); order(0x3000,0,0,0);
	const u8* s=(const u8*)0x26010000; u32 head=0x26002000; sectors(150,2,head); u32 addr=R32(head+0xF0); sectors(166,1,(u32)s); u32 dir=le(s+156+2); sectors(150+dir,1,(u32)s); s+=s[0]; s+=s[0]; u32 lba=le(s+2),size=le(s+10);
	sectors(150+lba,(size+2047)>>11,addr|0x20000000); order(0x0400,0,0,0x040F); ((void(*)(void))addr)(); for (;;); }
