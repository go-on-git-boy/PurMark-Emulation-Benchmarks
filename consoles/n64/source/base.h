/* base.h : start, interrupts and the ways to the other chips, all our own. No library, no program of the console's maker: the "microcode" is an empty block with only the name emulators look for */
typedef volatile unsigned vu32;
#define IO(a) (*(vu32*)(0xA0000000u|(a)))
#define PHYS(p) ((u32)(p)&0x1fffffff)
int main(void);
__asm__(".section .text.start,\"ax\"\n.set noreorder\n.set noat\n.globl _start\n_start:\n lui $29,0x8040\n lui $8,%hi(_bss)\n addiu $8,$8,%lo(_bss)\n lui $9,%hi(_end)\n addiu $9,$9,%lo(_end)\n1: sw $0,0($8)\n sltu $1,$8,$9\n bnez $1,1b\n addiu $8,$8,4\n"
" lui $8,0x2000\n ori $8,$8,0xff01\n lui $8,0x3000\n mtc0 $8,$12\n li $8,0x01000800\n ctc1 $8,$31\n jal main\n nop\n2: b 2b\n nop\n"
/* interrupts: the usual registers are saved, then the C part looks at who called. A waiting program sits in "idle" until its message is there. */
".globl vec\nvec: lui $26,%hi(entry)\n addiu $26,$26,%lo(entry)\n jr $26\n nop\n"
"entry: lui $27,%hi(frame)\n addiu $27,$27,%lo(frame)\n sd $1,0($27)\n sd $2,8($27)\n sd $3,16($27)\n sd $4,24($27)\n sd $5,32($27)\n sd $6,40($27)\n sd $7,48($27)\n sd $8,56($27)\n sd $9,64($27)\n sd $10,72($27)\n sd $11,80($27)\n sd $12,88($27)\n sd $13,96($27)\n sd $14,104($27)\n sd $15,112($27)\n sd $24,120($27)\n sd $25,128($27)\n sd $31,136($27)\n sd $29,144($27)\n mfhi $8\n mflo $9\n sd $8,152($27)\n sd $9,160($27)\n lui $29,%hi(istack+4080)\n addiu $29,$29,%lo(istack+4080)\n mfc0 $4,$14\n jal isr\n mfc0 $5,$13\n"
" mtc0 $2,$14\n lui $27,%hi(frame)\n addiu $27,$27,%lo(frame)\n ld $8,152($27)\n ld $9,160($27)\n mthi $8\n mtlo $9\n ld $1,0($27)\n ld $2,8($27)\n ld $3,16($27)\n ld $4,24($27)\n ld $5,32($27)\n ld $6,40($27)\n ld $7,48($27)\n ld $8,56($27)\n ld $9,64($27)\n ld $10,72($27)\n ld $11,80($27)\n ld $12,88($27)\n ld $13,96($27)\n ld $14,104($27)\n ld $15,112($27)\n ld $24,120($27)\n ld $25,128($27)\n ld $31,136($27)\n ld $29,144($27)\n eret\n nop\n"
".globl idle\nidle: mtc0 $4,$12\n nop\n nop\n1: b 1b\n nop\n.globl idle_end\nidle_end: jr $31\n nop\n.set at\n.set reorder\n.text\n");
extern u32 vec[4]; extern char idle_end[]; void idle(u32 status); /* lets interrupts in and waits: in one piece, so that none comes in between unseen */ u32 frame[44] ALIGN16; u8 istack[4096] ALIGN16;
void* memset(void* d,int c,u32 n) { u8* p=d; while (n--) *p++=c; return d; }
void* memcpy(void* d,const void* s,u32 n) { u8* p=d; const u8* q=s; if (!(((u32)d|(u32)s|n)&3)) { u32* a=d; const u32* b=s; for (n>>=2;n--;) *a++=*b++; } else while (n--) *p++=*q++; return d; }
static void flush(const void* p,u32 n) { const u8* a=(const u8*)((u32)p&~15); const u8* e=(const u8*)p+n; for (;a+64<=e;a+=64) __asm__ volatile("cache 0x19,0(%0)\n cache 0x19,16(%0)\n cache 0x19,32(%0)\n cache 0x19,48(%0)"::"r"(a)); for (;a<e;a+=16) __asm__ volatile("cache 0x19,0(%0)"::"r"(a)); } /* games write the data cache back before the other chips read it */
static u32 irqoff(void) { u32 s; __asm__ volatile("mfc0 %0,$12":"=r"(s)); __asm__ volatile("mtc0 %0,$12\nnop\nnop"::"r"(s&~1)); return s; }
static void irqset(u32 s) { __asm__ volatile("mtc0 %0,$12\nnop"::"r"(s)); }

/* ---- messages ---- */
enum { M_VI=1, M_SP=2, M_DP=4, M_AI=8, M_PI=16 };
static volatile u32 got, waitfor, vtick; static volatile u32 vi_next; 
u32 isr(u32 epc,u32 cause) {
	u32 mi=IO(0x4300008); if (cause&0x8000) { u32 c; __asm__ volatile("mfc0 %0,$9":"=r"(c)); __asm__ volatile("mtc0 %0,$11"::"r"(c-1)); }
	if (mi&1) { IO(0x4040010)=8; got|=M_SP; } if (mi&8) { IO(0x4400010)=0; vtick++; got|=M_VI; if (vi_next) IO(0x4400004)=vi_next; } if (mi&2) IO(0x4800018)=0; if (mi&4) { IO(0x450000C)=0; got|=M_AI; } if (mi&16) { IO(0x4600010)=2; got|=M_PI; } if (mi&32) { IO(0x4300000)=0x800; got|=M_DP; }
	if (waitfor&got) { waitfor=0; if (epc-(u32)idle<(u32)idle_end-(u32)idle) return (u32)idle_end; } return epc; }
static void await(u32 m) { for (;;) { u32 s=irqoff(); if (got&m) { got&=~m; irqset(s); return; } waitfor=m; idle(s); } }

static float root(float x) { float r; __asm__("sqrt.s %0,%1":"=f"(r):"f"(x)); return r; }
static u32 au_data[64] ALIGN16,ucode[1024] ALIGN16,gf_data[512] ALIGN16;
static void task(int type,const void* data,u32 dsize,const void* list,u32 lsize) { static u32 t[16] ALIGN16; t[0]=type; t[1]=0; t[2]=PHYS(ucode); t[3]=0xd0; t[4]=PHYS(ucode); t[5]=0x1000; t[6]=PHYS(data); t[7]=dsize; t[8]=t[9]=t[10]=t[11]=0; t[12]=PHYS(list); t[13]=lsize; t[14]=t[15]=0; flush(t,64);
	while (!(IO(0x4040010)&1)); IO(0x4040000)=0xFC0; IO(0x4040004)=PHYS(t); IO(0x4040008)=63; while (IO(0x4040018)&1); IO(0x4080000)=0; IO(0x4040010)=0x125; }
static void ucodes(void) { static const char n[]="RSP Gfx ucode F3DEX       fifo 2.08  PurMark, only the name for emulators\n"; memcpy((u8*)gf_data+0x100,n,sizeof n); }
/* The real time, seen from inside: the clock some cartridges have. Emulators give it the time of the machine they run on, so it goes on at its own pace when the emulator is slow. -1: no such clock */
static int seconds(void) { static u32 pif[16] ALIGN16; for (int i=0;i<16;i++) pif[i]=0; pif[1]=0x02090702; pif[4]=0x00FE0000; pif[15]=1; flush(pif,64);
	for (int i=0;i<100000&&IO(0x4800018)&3;i++); IO(0x4800000)=PHYS(pif); IO(0x4800010)=0x1FC007C0; for (int i=0;i<100000&&IO(0x4800018)&3;i++); IO(0x4800000)=PHYS(pif); IO(0x4800004)=0x1FC007C0; for (int i=0;i<100000&&IO(0x4800018)&3;i++); IO(0x4800018)=0;
	const volatile u8* p=(const volatile u8*)(PHYS(pif)|0xA0000000); if (p[5]&0xC0) return -1; int c=p[8]; return (c>>4)*10+(c&15); }
/* long divisions, by the processor itself */
unsigned long long __udivdi3(unsigned long long a,unsigned long long b) { volatile unsigned long long x[3]={a,b,0}; __asm__ volatile(".set push\n.set mips3\n.set noreorder\n ld $8,0(%0)\n ld $9,8(%0)\n ddivu $0,$8,$9\n mflo $8\n nop\n nop\n sd $8,16(%0)\n.set pop"::"r"(x):"$8","$9","hi","lo","memory"); return x[2]; }
long long __divdi3(long long a,long long b) { int n=(a<0)^(b<0); long long q=__udivdi3(a<0?-a:a,b<0?-b:b); return n?-q:q; }
