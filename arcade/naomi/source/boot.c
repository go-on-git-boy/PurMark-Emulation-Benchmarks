/* boot.c : see boot.S. The memory controller gets the values these boards' own data sheets ask for; emulators don't look at them */
typedef unsigned u32; typedef unsigned short u16;
#define R(a) (*(volatile u32*)(a))
#define H(a) (*(volatile u16*)(a))
#ifdef ATOMISWAVE
/* the cartridge's own code is scrambled for its direct path; this path gives the words as they are */
static u32 word(u32 at) { H(0xA05F7000)=at>>1; H(0xA05F7004)=at>>17; u32 v=H(0xA05F7080); H(0xA05F7000)=(at>>1)+1; H(0xA05F7004)=((at>>1)+1)>>16; return v|(u32)H(0xA05F7080)<<16; }
#else
static u32 word(u32 at) { H(0xA05F7000)=0x8000|at>>16; H(0xA05F7004)=at; u32 v=H(0xA05F7008); return v|(u32)H(0xA05F7008)<<16; }
#endif
void boot(void) { for (u32 a=0xAC000000;a<0xACFFF000;a+=16) R(a)=R(a+4)=R(a+8)=R(a+12)=0; u32 from=word(0x360),to=word(0x364),n=word(0x368); for (u32 i=0;i<n;i+=4) R((to|0xA0000000)+i)=word(from+i); ((void(*)(void))(word(0x420)|0x80000000))(); for (;;); }
