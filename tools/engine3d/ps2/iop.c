/* iop.c : takes the packed music into the sound chip's memory and starts its two voices (left, right) at the wanted place */
#include "irx.h"
#include "loadcore.h"
#include "thbase.h"
#include "sifcmd.h"
IRX_ID("purmark_sound",1,1);
typedef volatile unsigned short vu;
#define S(c,o) (*(vu*)(0xBF900000+(c)*0x400+(o)))
#define V(c,v,o) S(c,(v)*16+(o))
#define A(c,v,o) S(c,0x1C0+(v)*12+(o))
#define G(o) (*(vu*)(0xBF900000+(o)))
static unsigned buf[(0x8000+64)/4] __attribute__((aligned(64)));
static void setup(void) { S(0,0x19A)=0; S(1,0x19A)=0; DelayThread(1000); S(0,0x19A)=0x8000; S(1,0x19A)=0x8000; DelayThread(1000);
	G(0x7C0)=0xC032; G(0x7C6)=0x0900; G(0x7CA)=8; /* the digital output */
	for (int c=0;c<2;c++) { G(0x760+c*0x28)=0; G(0x762+c*0x28)=0; for (int v=0;v<24;v++) { V(c,v,0)=V(c,v,2)=0; V(c,v,4)=0; } S(c,0x180)=S(c,0x182)=S(c,0x184)=S(c,0x186)=0; S(c,0x188)=S(c,0x190)=0xFFFF; S(c,0x18A)=S(c,0x192)=0xFF; S(c,0x18C)=S(c,0x18E)=S(c,0x194)=S(c,0x196)=0; }
	S(0,0x198)=0xFF0; S(1,0x198)=0xFFC; G(0x764)=G(0x766)=G(0x768)=G(0x76A)=G(0x76C)=G(0x76E)=0; G(0x78C)=G(0x78E)=0; G(0x790)=G(0x792)=0x7FFF; G(0x794)=G(0x796)=0;
	S(0,0x19A)=0xC000; S(1,0x19A)=0xC000; for (int c=0;c<2;c++) G(0x760+c*0x28)=G(0x762+c*0x28)=VOLUME; }
static void upload(unsigned at,const unsigned char* from,unsigned n) { const unsigned short* p=(const unsigned short*)from; unsigned w=at>>1; S(0,0x19A)=0xC000; S(0,0x1A8)=w>>16; S(0,0x1AA)=w;
	for (unsigned i=0;i<n/2;) { for (int k=0;k<32;k++) S(0,0x1AC)=p[i++]; S(0,0x19A)=0xC010; for (int t=0;t<2000&&(S(0,0x344)&0x400);t++) for (vu d=0;d<20;d++); S(0,0x19A)=0xC000; } }
static void play(unsigned left,unsigned right) { S(0,0x1A4)=3; DelayThread(200);
	for (int v=0;v<2;v++) { unsigned w=(v?right:left)>>1; V(0,v,0)=v?0:0x3FFF; V(0,v,2)=v?0x3FFF:0; V(0,v,4)=2731; V(0,v,6)=0x00FF; V(0,v,8)=0x1FC0; A(0,v,0)=w>>16; A(0,v,2)=w; A(0,v,4)=w>>16; A(0,v,6)=w; }
	S(0,0x1A0)=3; }
static void* serve(int fno,void* data,int size) { unsigned* m=data; if (fno==1) upload(m[0],(const unsigned char*)(m+16),m[1]); else if (fno==2) play(m[0],m[1]); return data; }
static SifRpcDataQueue_t queue; static SifRpcServerData_t server;
static void run(void* a) { sceSifInitRpc(0); setup(); sceSifSetRpcQueue(&queue,GetThreadId()); sceSifRegisterRpc(&server,0x50555231,serve,buf,0,0,&queue); sceSifRpcLoop(&queue); }
int _start(int argc,char** argv) { iop_thread_t t; t.attr=TH_C; t.option=0; t.thread=run; t.stacksize=0x1000; t.priority=30; int id=CreateThread(&t); if (id>0) StartThread(id,0); return MODULE_RESIDENT_END; }
