/* the disc drive of the CD32, driven through its chip Akiko. BUF: 64 KB for sectors, on a multiple of 64 KB; MISC: 1 KB for commands and answers */
#define AK8(o) (*(volatile u8*)(0xB80000+(o)))
#define AK16(o) (*(volatile u16*)(0xB80000+(o)))
#define AK32(o) (*(volatile u32*)(0xB80000+(o)))
#define BCD(v) ((v)/10<<4|(v)%10)
static volatile u8 *cd_buf,*cd_misc; static u8 cd_tx,cd_rx,cd_seq; static u8 cd_answer[24];
static void cd_wait(u32 n) { while (n--) (void)*(volatile u8*)0xBFE001; } /* about 1.4 us each */
static void cd_open(u8* buf,u8* misc) { u32 i; cd_buf=buf; cd_misc=misc; AK32(8)=0; AK32(0x24)=0; cd_wait(1000); AK32(0x10)=(u32)buf; AK32(0x14)=(u32)misc; for (i=0;i<1024;++i) misc[i]=0; cd_tx=AK8(0x19); cd_rx=AK8(0x1A); AK8(0x1D)=cd_tx; AK8(0x1F)=cd_rx-1; AK32(0x24)=0x60000000; }
/* takes one whole answer, if there's one */
static u32 cd_packet(void) { static const u8 LONG[16]={1,2,2,2,2,2,15,20,1,1,2,1,1,1,1,1}; u32 have=(u8)(AK8(0x1A)-cd_rx),n,i; if (!have) return 0; n=LONG[cd_misc[cd_rx]&15]+1; if (have<n) return 0; for (i=0;i<n;++i) cd_answer[i]=cd_misc[cd_rx++]; AK8(0x1F)=cd_rx-1; return n; }
static u32 cd_await(u32 op) { u32 n; for (n=0;n<1500000;++n) if (cd_packet()&&(cd_answer[0]&15)==op) return 1; else cd_wait(1); return 0; }
static u32 cd_ask(const u8* c,u32 n) { u32 i; u8 sum=0,op=c[0]; cd_seq=(cd_seq+16)|0; for (i=0;i<n;++i) { u8 v=i?c[i]:op|(cd_seq&0xF0); sum+=v; cd_misc[512+cd_tx++]=v; } cd_misc[512+cd_tx++]=255-sum; AK8(0x1D)=cd_tx; return cd_await(op); }
static void cd_msf(u8* p,u32 lba) { lba+=150; p[0]=BCD(lba/4500); p[1]=BCD(lba/75%60); p[2]=BCD(lba%75); }
/* from sector A up to B: reads data when READ is set, or plays the music there */
static u32 cd_go(u32 a,u32 b,u32 read) { u8 c[12]={4}; cd_msf(c+1,a); cd_msf(c+4,b); if (read) { c[7]=0x80; c[8]=0x40; } else c[10]=4; return cd_ask(c,12); }
static u32 cd_stop(void) { u8 c[2]={1}; return cd_ask(c,2); }
static u32 cd_start(void) { u8 c=7; return cd_ask(&c,1); }
