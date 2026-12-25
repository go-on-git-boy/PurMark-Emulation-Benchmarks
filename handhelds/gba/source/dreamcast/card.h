/* waits the way most games do: a loop that calls a small function, which looks at memory set by the interrupt */
static u32 __attribute__((noinline)) happened(u32 bits) { return irqs&bits; }
static void await(u32 bits) { while (!happened(bits)); }

/* ---- memory card: its clock is real time, also in emulators, and the results are kept on it as a normal save file ---- */
static u32 mbuf[512] __attribute__((aligned(32))); /* used only through the uncached address */
#define MB ((vu32*)((u32)mbuf|0xA0000000))
static int card=-1; /* address of the card, -1 without one */
static int maple(int at,int cmd,int n,const u32* d) { /* one question to a device: gives the kind of answer, the answer is at MB+64 */
	vu32* m=MB; while (R(0xA05F6C18)&1); m[0]=0x80000000u|((u32)(at>>6)<<16)|n; m[1]=((u32)mbuf+256)&0x1fffffff; m[2]=cmd|(at<<8)|((at&0xC0)<<16)|((u32)n<<24); for (int i=0;i<n;i++) m[3+i]=d[i]; m[64]=0xffffffff;
	R(0xA05F6C04)=(u32)mbuf&0x1fffffff; R(0xA05F6C18)=1; for (u32 i=0;R(0xA05F6C18)&1;i++) if (i>4000000) return -1; return (int)(signed char)(m[64]&0xff); }
static u32 swapped(u32 b) { return (b&255)<<24|(b>>8&255)<<16; }
/* the clock: asked in one step and read in the next, so that nobody waits for the card */
static void ask(void) { if (card<0) return; vu32* m=MB; while (R(0xA05F6C18)&1); m[0]=0x80000000u|((u32)(card>>6)<<16)|2; m[1]=((u32)mbuf+256)&0x1fffffff; m[2]=11|(card<<8)|((card&0xC0)<<16)|(2u<<24); m[3]=0x08000000; m[4]=0; m[64]=0xffffffff; R(0xA05F6C04)=(u32)mbuf&0x1fffffff; R(0xA05F6C18)=1; }
static int told(void) { if (card<0||(R(0xA05F6C18)&1)||(MB[64]&0xff)!=8) return -1; u32 b=MB[67]; return (int)((b>>8&255)*60+(b>>16&255)); } /* minutes and seconds */
static int cread(int b,void* to) { u32 q[2]={0x02000000,swapped(b)}; for (int t=0;t<4;t++) if (maple(card,11,2,q)==8) { u32* o=to; for (int i=0;i<128;i++) o[i]=MB[67+i]; return 1; } return 0; }
static int cwrite(int b,const void* from) { for (int ph=0;ph<4;ph++) { u32 q[34]; q[0]=0x02000000; q[1]=swapped(b)|ph<<8; memcpy(q+2,(const u8*)from+ph*128,128); int ok=0; for (int t=0;t<4&&!ok;t++) { ok=maple(card,12,34,q)==7; u32 w=ticks; while (ticks-w<2); } if (!ok) return 0; } u32 q[2]={0x02000000,swapped(b)|4<<8}; maple(card,13,2,q); u32 w=ticks; while (ticks-w<2); return 1; }
typedef struct { u32 magic,version,runs,score,best,check,sum; } Kept; static Kept kept; static u32 lastscore;
static u32 mixin(u32 h,const void* p,u32 n) { const u8* b=p; while (n--) h=(h^*b++)*16777619u; return h; }
static u8 root[512] __attribute__((aligned(4))),fat[512] __attribute__((aligned(4))),dir[512] __attribute__((aligned(4))),file[1024] __attribute__((aligned(4)));
#define H(p,o) (*(u16*)((p)+(o)))
static const char fname[13]="DCBENCHMARK_";
static int fblock[2]={-1,-1};
static int plain(void) { if (!cread(255,root)) return 0; for (int i=0;i<16;i++) if (root[i]!=0x55) return 0; return H(root,0x46)<256&&H(root,0x4a)<256&&H(root,0x4c)<=13&&H(root,0x50)<=240&&cread(H(root,0x46),fat); }
static int locate(void) { int b=H(root,0x4a); for (int k=0;k<H(root,0x4c)&&k<13;k++) { if (!cread(b,dir)) return 0; for (int e=0;e<16;e++) { u8* d=dir+e*32; if (d[0]!=0x33) continue; int same=1; for (int i=0;i<12;i++) if (d[4+i]!=(u8)fname[i]) same=0; if (!same) continue; int f=H(d,2); if (f>255||H(d,24)!=2) return 0; fblock[0]=f; f=H(fat,f*2); if (f>255) return 0; fblock[1]=f; return 1; } b=H(fat,b*2); if (b>255) break; } return 0; }
static void findcard(void) {
#ifdef BOARD
	return;
#endif
	for (int p=0;p<4&&card<0;p++) for (int u=0;u<2&&card<0;u++) { int at=p<<6|1<<u; if (maple(at,1,0,0)==5&&(MB[65]&0x0A000000)==0x0A000000) card=at; } }
static void load(void) { memset(&kept,0,sizeof kept); if (card>=0&&plain()&&locate()&&cread(fblock[0],file)&&cread(fblock[1],file+512)) memcpy(&kept,file+640,sizeof kept); if (kept.magic!=0x42454E43||kept.version!=VERSION||kept.sum!=mixin(2166136261u,&kept,sizeof kept-4)) memset(&kept,0,sizeof kept); lastscore=kept.score; }
static void save(void) { if (card<0||!plain()) return; int have=locate(); memset(file,0,1024); memcpy(file,"DC BENCHMARK    DREAMCAST BENCHMARK RESULTS     DCBENCHMARK     ",64); H(file,64)=1; *(u32*)(file+72)=384; H(file,96)=0xF125; H(file,98)=0xFFFF; H(file,100)=0xFFB3;
	for (int y=0;y<32;y++) for (int x=0;x<32;x++) { int bar=x/8,h=8+bar*7,v=x%8>0&&x%8<7&&31-y<h&&y<31?1+(bar==3):0; file[128+y*16+x/2]|=v<<(x&1?0:4); } memcpy(file+640,&kept,sizeof kept);
	u32 n=0; for (int i=0;i<1024;i++) { n^=(u32)file[i]<<8; for (int k=0;k<8;k++) n=n&0x8000?(n<<1)^4129:n<<1; } H(file,70)=(u16)n;
	if (have) { cwrite(fblock[0],file); cwrite(fblock[1],file+512); return; }
	int f[2],c=0; for (int b=H(root,0x50)-1;b>=0&&c<2;b--) if (H(fat,b*2)==0xFFFC) f[c++]=b; if (c<2) return; int db=H(root,0x4a),e=-1; for (int k=0;k<H(root,0x4c)&&k<13;k++) { if (!cread(db,dir)) return; for (e=0;e<16&&dir[e*32];e++); if (e<16) break; e=-1; db=H(fat,db*2); if (db>255) return; } if (e<0) return;
	/* first the contents, then the table, the name last: a card pulled out in between keeps everything else */
	if (!cwrite(f[0],file)||!cwrite(f[1],file+512)) return; H(fat,f[0]*2)=(u16)f[1]; H(fat,f[1]*2)=0xFFFA; if (!cwrite(H(root,0x46),fat)) return; u8* d=dir+e*32; memset(d,0,32); d[0]=0x33; H(d,2)=(u16)f[0]; memcpy(d+4,fname,12); static const u8 day[8]={0x20,0x26,0x12,0x23,0x12,0,0,2}; memcpy(d+16,day,8); H(d,24)=2; cwrite(db,dir); }

/* ---- the run ---- */
