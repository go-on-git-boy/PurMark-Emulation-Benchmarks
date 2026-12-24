/* rom.c : the part of the test start file in C. It answers the few calls that the game makes */
typedef unsigned char u8; typedef unsigned u32; typedef int s32;
#define IOC(r) (*(volatile u8*)(0x3200000+(r)))
#define VIDC(v) (*(volatile u32*)0x3400000=(v))
#define SET(a) do { u32 z_=(a); *(volatile u32*)z_=z_; } while (0)	/* the address is the value */
#define MEMC(n,a) SET(0x3600000|(n)<<17|((a)>>4)<<2)
struct var { u32 time,half,noise; u32 pos[8],add[8],left[8]; u8 amp[8],kind[8]; u8 vdu,bank; };
#define V ((struct var*)0x1C00000)
#define SCREEN 0x1FD8000
#define SOUND 0x28000		/* where the sound lies in the memory chips: page 20 of 8 KB */
static void palette(void) { u32 i; for (i=0;i<16;++i) VIDC(i<<26|((i&3)|(i&8)>>1)<<8|(i&3)<<4|(i&3)|(i&4)); }
void setup(void) { u32 *p=(u32*)0x1C00000,i; static const u32 R[]={0x80,255,0x84,36,0x88,62,0x8C,60,0x90,220,0x94,222,0xA0,311,0xA4,2,0xA8,34,0xAC,34,0xB0,290,0xB4,290,0xB8,0,0xBC,0};
	for (i=0;i<256;++i) p[i]=0; V->noise=1; VIDC(0xE000000C); for (i=0;i<sizeof R/4;i+=2) VIDC(R[i]<<24|R[i+1]<<14); palette(); VIDC(0x40000000); 
	for (i=0;i<8;++i) VIDC(0x60000000+(i<<26)|4); VIDC(0xC0000000|0x100|10);
	MEMC(0,0); MEMC(1,0); MEMC(2,0x28000-16); MEMC(4,SOUND); MEMC(5,SOUND+816); SET(0x36E0000|1<<2|1<<8|1<<10|1<<11);
	IOC(0x40)=19999&255; IOC(0x44)=19999>>8; IOC(0x48)=0; IOC(0x14)=0xFF; IOC(0x18)=0x20; IOC(0x28)=2; }
/* 104 steps of 8 channels at 10417 a second */
static void sound(void) { u32 c,n; u8* p; V->half^=1; p=(u8*)0x1C08000+V->half*1024;
	for (c=0;c<8;++c) { u32 a=V->pos[c],d=V->add[c],v=V->amp[c]<<1; u8* q=p+c; if (!V->left[c]) { for (n=0;n<104;++n,q+=8) *q=0; continue; } --V->left[c];
		if (V->kind[c]) { u32 z=V->noise; for (n=0;n<104;++n,q+=8) { z=z>>1^(-(z&1)&0xA3000000); *q=v|(z&1); } V->noise=z; } else { for (n=0;n<104;++n,q+=8) { a+=d; *q=v|a>>31; } V->pos[c]=a; } }
	MEMC(4,SOUND+V->half*1024); MEMC(5,SOUND+V->half*1024+816); }
void irq(void) { if (IOC(0x10)&0x20) { IOC(0x14)=0x20; ++V->time; } if (IOC(0x20)&2) sound(); }
static u32 step_(s32 p) { static const u32 F[13]={107874,114288,121084,128284,135912,143994,152557,161628,171239,181421,192209,203638,215748}; s32 o; u32 k,s; p-=0x1000; o=p>>12; k=((p&4095)*12)>>12; s=F[k>12?12:k]*250; return o>=0?s<<o:s>>-o; }
void swi_c(u32 n,s32* r) { static const u8 L[1]; n&=0xDFFFF; (void)L;
	if (n==0x42) r[0]=V->time;
	else if (n==0x31) { s32 *i=(s32*)r[0],*o=(s32*)r[1]; for (;*i>=0;++i,++o) *o=*i==150?0x28000:*i==148||*i==149?SCREEN+V->bank*0x14000:0; }
	else if (n==6) { if (r[0]==112) V->bank=r[1]-1; else if (r[0]==113) MEMC(0,(r[1]-1)*0x14000); else if (r[0]==19) { IOC(0x14)=8; while (!(IOC(0x10)&8)); } }
	else if (n==0x40185) V->kind[r[0]-1]=r[1]>=8;
	else if (n==0x40189) { u32 c=r[0]-1,a=r[1]; V->amp[c]=a&127; V->add[c]=step_(r[2]); V->left[c]=(a&127)?r[3]*5:0; } 
	else if (n==0x10) r[1]=0xA0000; }
