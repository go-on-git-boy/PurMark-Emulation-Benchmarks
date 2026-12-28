/* main68.c : the Mega Drive's part. It switches its own picture off, lets the SH2s start and at the end writes their result where a tool can find it */
typedef unsigned char u8; typedef unsigned short u16; typedef unsigned long u32;
#define COMM(n) (((volatile u16*)0xA15120)[n])
#define CTRL (*(volatile u16*)0xC00004)
volatile u16 tick; static volatile u16 mark[12]; /* "PMRK", 1, 9, the number, the four rates, the four lowest */
void each_picture(void) { (void)CTRL; }
int main(void) {
	static const u8 set[19]={0x04,0x34,0x30,0x30,0x07,0x7C,0,0,0,0,0xFF,0,0x81,0x3F,0,2,1,0,0}; for (u16 i=0;i<19;i++) CTRL=0x8000|i<<8|set[i];
	*(volatile u32*)0xC00004=0xC0000000; for (u16 i=0;i<64;i++) *(volatile u16*)0xC00000=0;
	while (*(volatile u32*)0xA15120!=0x4D5F4F4B); while (*(volatile u32*)0xA15124!=0x535F4F4B); *(volatile u16*)0xA15100|=0x8000; for (u16 i=0;i<8;i++) COMM(i)=0; /* now they may start */
	while (!COMM(7)); 
	u8 m[24]={'P','M','R','K',1,9}; for (u16 i=0;i<8;i++) { u16 v=COMM(i); m[6+i*2]=v>>8; m[7+i*2]=v; }
	/* the memory as a tool sees it has every word's bytes the other way round */
	for (u16 i=11;i>0;i--) mark[i]=m[i*2+1]<<8|m[i*2]; mark[0]=m[1]<<8|m[0];
	for (;;); }
