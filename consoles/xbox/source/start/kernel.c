/* A small start program for Xbox emulators, written for the Xbox Benchmark: it finds default.xbe on the disc, loads it and gives it
   the few services of the system that it asks for. Everything here is our own work; it is no copy of the console's system. */
#include <xboxkrnl/xboxkrnl.h>
#include "font.h"
typedef unsigned char u8; typedef unsigned short u16; typedef unsigned u32; typedef unsigned long long u64;
#define STD __stdcall
#define P(a) ((void*)((u32)(a)|0x80000000u))
#define GPU(a) (*(volatile u32*)(0xFD000000u+(a)))
#define GPU8(a) (*(volatile u8*)(0xFD000000u+(a)))
static inline void outb(u16 p,u8 v) { __asm__ volatile("outb %0,%1"::"a"(v),"Nd"(p)); } static inline u8 inb(u16 p) { u8 v; __asm__ volatile("inb %1,%0":"=a"(v):"Nd"(p)); return v; }
static inline void outl(u16 p,u32 v) { __asm__ volatile("outl %0,%1"::"a"(v),"Nd"(p)); } static inline u32 inl(u16 p) { u32 v; __asm__ volatile("inl %1,%0":"=a"(v):"Nd"(p)); return v; }
static inline u16 inw(u16 p) { u16 v; __asm__ volatile("inw %1,%0":"=a"(v):"Nd"(p)); return v; } static inline void outw(u16 p,u16 v) { __asm__ volatile("outw %0,%1"::"a"(v),"Nd"(p)); }
static inline u32 locki(void) { u32 f; __asm__ volatile("pushfl; popl %0; cli":"=r"(f)); return f; } static inline void unlock(u32 f) { __asm__ volatile("pushl %0; popfl"::"r"(f):"cc"); }
#define cli() __asm__ volatile("cli")
#define sti() __asm__ volatile("sti")
void* memset(void* d,int c,unsigned n) { u8* p=d; while (n--) *p++=c; return d; }
void* memcpy(void* d,const void* s,unsigned n) { __asm__ volatile("rep movsb":"+D"(d),"+S"(s),"+c"(n)::"memory"); return d; }
static int cmp(const void* a,const void* b,unsigned n) { const u8 *p=a,*q=b; while (n--) if (*p++!=*q++) return 1; return 0; }

/* ---- a plain screen for messages, only seen when something goes wrong ---- */
static u32 screen; static int cx,cy;
static void crt(int i,int v) { GPU8(0x6013D4)=i; GPU8(0x6013D5)=v; }
static void mode(u32 fb,int pitch,int w,int h,int bpp) { GPU8(0xC03C2)=0xE3; static const u8 sq[5]={3,1,15,0,14}; for (int i=0;i<5;i++) { GPU8(0xC03C4)=i; GPU8(0xC03C5)=sq[i]; } static const u8 gr[9]={0,0,0,0,0,0x40,5,15,255}; for (int i=0;i<9;i++) { GPU8(0xC03CE)=i; GPU8(0xC03CF)=gr[i]; }
	int ht=100,vt=h+45; crt(0x1F,0x57); crt(0x11,0); crt(0,ht-5); crt(1,w/8-1); crt(2,w/8-1); crt(3,0x80|((ht-1)&31)); crt(4,w/8+2); crt(5,((ht-1)&32)<<2|((w/8+14)&31)); int ov=0,ve=h-1,vs=h+10; ov|=((vt-2)>>8&1)|(ve>>8&1)<<1|(vs>>8&1)<<2|(ve>>8&1)<<3|1<<4|((vt-2)>>9&1)<<5|(ve>>9&1)<<6|(vs>>9&1)<<7;
	crt(6,vt-2); crt(7,ov); crt(8,0); crt(9,0x40); for (int i=10;i<16;i++) crt(i,0); crt(0x10,vs); crt(0x11,(vs+2)&15); crt(0x12,ve); crt(0x13,pitch/8); crt(0x14,0); crt(0x15,ve); crt(0x16,vt-1); crt(0x17,0xE3); crt(0x18,255); crt(0x19,(pitch/8>>3)&0xE0); crt(0x25,(pitch/8>>6)&0x20); crt(0x1A,0x3C); crt(0x28,bpp==32?3:bpp==16?2:1);
	(void)GPU8(0x6013DA); for (int i=0;i<16;i++) { GPU8(0x6013C0)=i; GPU8(0x6013C0)=i; } GPU8(0x6013C0)=0x10; GPU8(0x6013C0)=1; GPU8(0x6013C0)=0x11; GPU8(0x6013C0)=0; GPU8(0x6013C0)=0x12; GPU8(0x6013C0)=15; GPU8(0x6013C0)=0x13; GPU8(0x6013C0)=0; GPU8(0x6013C0)=0x14; GPU8(0x6013C0)=0; (void)GPU8(0x6013DA); GPU8(0x6013C0)=0x20;
	GPU(0x680600)=bpp==32?0x00100130:0x00100130; /* full colours */ GPU(0x680800)=ve; GPU(0x680804)=vt-1; GPU(0x680820)=w-1; GPU(0x680824)=799; GPU8(0x6813C6)=255; GPU8(0x6813C8)=0; for (int i=0;i<768;i++) GPU8(0x6813C9)=i/3; GPU(0x600800)=fb&0x03FFFFFF; }
char logb[4096]; u32 logn;
static void ch(int c) { logb[logn++&4095]=c; if (!screen) return; if (c=='\n'||cx>=78) { cx=0; if (++cy>=36) { cy=0; memset(P(screen),0,640*480*4); } if (c=='\n') return; } if (c>='a'&&c<='z') c-=32; if (c<32||c>95) c='?'; u32* p=(u32*)P(screen)+(cy*13+6)*640+cx*8+8; for (int y=0;y<12;y++,p+=640) for (int x=0;x<8;x++) p[x]=font[c-32][y]>>x&1?0xFFE0E0E0:0xFF101830; cx++; }
static void put(const char* s) { while (*s) ch(*s++); } static void hex(u32 v) { for (int i=28;i>=0;i-=4) ch("0123456789ABCDEF"[v>>i&15]); ch(' '); }
static void showmsg(void) { mode(screen,2560,640,480,32); GPU(0x140)=0; }
static volatile u32 last; static void stop(const char* s,u32 v) { cli(); showmsg(); put("\nSTART PROGRAM STOPPED: "); put(s); ch(' '); hex(v); put("LAST SERVICE "); hex(last); for (;;) __asm__ volatile("hlt"); }

/* ---- memory: one byte for every page of 4 KB ---- */
#define PAGES 0x3F00 /* the last megabyte belongs to the picture chip */
static u8 used[PAGES]; static u16 runlen[PAGES]; static u32 freepages=PAGES;
static u32 grab(u32 n,u32 lo,u32 hi,u32 al,int down) { if (hi>PAGES) hi=PAGES; if (!al) al=1; if (n>hi||!n) return 0; if (down) { for (int a=(hi-n)/al*al;a>=(int)lo;a-=al) { u32 k=0; while (k<n&&!used[a+k]) k++; if (k==n) { for (k=0;k<n;k++) used[a+k]=1; runlen[a]=n; freepages-=n; return a; } } } else for (u32 a=(lo+al-1)/al*al;a+n<=hi;a+=al) { u32 k=0; while (k<n&&!used[a+k]) k++; if (k==n) { for (k=0;k<n;k++) used[a+k]=1; runlen[a]=n; freepages-=n; return a; } } return 0; }
static void giveback(u32 a) { u32 n=runlen[a]; runlen[a]=0; freepages+=n; while (n--) used[a++]=0; }
static u32* const small=(u32*)0x80100000; /* the small pages for addresses below 128 MB */
static void map(u32 va,u32 pa) { small[va>>12]=pa|3; __asm__ volatile("invlpg (%0)"::"r"(va)); }
static u32 vnext=0x04000000; typedef struct { u32 base,size; } Reg; static Reg regs[64];
static void* STD K_ContigEx(u32 n,u32 lo,u32 hi,u32 al,u32 prot) { u32 f=locki(),a=grab((n+4095)>>12,lo>>12,hi>>12<PAGES?(hi>>12)+1:PAGES,al>>12,1); unlock(f); return a?P(a<<12):0; }
static void* STD K_Contig(u32 n) { return K_ContigEx(n,0,~0u,0,4); }
static void STD K_FreeContig(void* p) { u32 f=locki(); giveback(((u32)p&0x3FFFFFF)>>12); unlock(f); }
static u32 STD K_AllocSize(void* p) { return (u32)p>=0x80000000u?runlen[((u32)p&0x3FFFFFF)>>12]<<12:4096; }
static u32 STD K_Phys(void* p) { u32 a=(u32)p; return a>=0x80000000u?a&0x03FFFFFF:(small[a>>12]&~4095u)|(a&4095); }
static void* STD K_ClaimGpu(u32 n,u32* pad) { *pad=0x10000; return (void*)0x83FF0000; }
static long STD K_VAlloc(u32* base,u32 zb,u32* size,u32 type,u32 prot) { u32 f=locki(),b=*base,n=*size; if (!b) { n=(n+0xFFFF)&~0xFFFFu; b=vnext; if (b+n>0x08000000) { unlock(f); return 0xC0000017; } vnext+=n; for (int i=0;i<64;i++) if (!regs[i].size) { regs[i].base=b; regs[i].size=n; break; } } else { n=((b&4095)+n+4095)&~4095u; b&=~4095u; }
	if (type&0x1000) for (u32 a=b;a<b+n;a+=4096) if (!(small[a>>12]&1)) { u32 p=grab(1,0x200,PAGES,1,0); if (!p) { unlock(f); return 0xC0000017; } memset(P(p<<12),0,4096); map(a,p<<12); } *base=b; *size=n; unlock(f); return 0; }
static long STD K_VFree(u32* base,u32* size,u32 type) { u32 f=locki(),b=*base&~4095u,n=*size; if (!n) for (int i=0;i<64;i++) if (regs[i].base==b) { n=regs[i].size; regs[i].size=0; } for (u32 a=b;a<b+n;a+=4096) if (small[a>>12]&1) { giveback(small[a>>12]>>12); small[a>>12]=0; __asm__ volatile("invlpg (%0)"::"r"(a)); } *size=n; unlock(f); return 0; }
static void* STD K_Pool(u32 n) { return K_ContigEx(n,0,~0u,0,4); } static void* STD K_PoolTag(u32 n,u32 t) { return K_Pool(n); }

/* ---- threads that take turns only when they wait, events, interrupts ---- */
typedef struct { int type,on,manual; u32 pulses; int limit; struct Thr* th; } Obj; enum { EV=1,SEM,MUT,THR };
typedef struct Thr { KTHREAD k; u32 pad[32]; u32 esp; int live; Obj* o; u32 stack; void *rout,*ctx,*sys; } Thr;
static Thr thr[8]; static Thr* now_; static Obj objs[128]; static volatile u32 ticks; static u32 pcr[256] __attribute__((aligned(16)));
void swap(u32* old,u32 neu); extern u32 isrs[64];
static void setpcr(Thr* t) { pcr[1]=(u32)t->k.TlsData; pcr[2]=(u32)t->k.StackLimit; pcr[7]=(u32)pcr; pcr[8]=(u32)&pcr[10]; pcr[10]=(u32)t; }
static void yield(void) { u32 f=locki(); Thr* a=now_; int i=a-thr; for (int k=1;k<=8;k++) { Thr* b=&thr[(i+k)&7]; if (b->live&&b!=a) { now_=b; pcr[1]=(u32)b->k.StackBase; pcr[2]=(u32)b->k.StackLimit; pcr[10]=(u32)b; swap(&a->esp,b->esp); break; } } unlock(f); }
static void idle(void) { yield(); sti(); __asm__ volatile("hlt"); }
static Obj* obj(int type,int on,int manual) { u32 f=locki(); for (int i=0;i<128;i++) if (!objs[i].type) { objs[i]=(Obj){type,on,manual,0,0,0}; unlock(f); return &objs[i]; } stop("NO MORE OBJECTS",type); return 0; }
static void first(void) { sti(); Thr* t=now_; if (t->sys) ((void(STD*)(void*,void*))t->sys)(t->rout,t->ctx); else ((void(STD*)(void*))t->rout)(t->ctx); u32 f=locki(); (void)f; t->live=0; if (t->o) t->o->on=1; yield(); stop("THREAD LEFT",0); }
static long STD K_Thread(void** h,u32 ext,u32 stk,u32 tls,void** id,void* rout,void* ctx,u8 susp,u8 dbg,void* sys) { u32 f=locki(); for (int i=0;i<8;i++) if (!thr[i].live) { Thr* t=&thr[i]; memset(t,0,sizeof *t); if (stk<0x10000) stk=0x10000; stk=(stk+4095)&~4095u; t->stack=(u32)K_ContigEx(stk,0,~0u,0,4); if (!t->stack) break; memset((void*)t->stack,0,stk); u32 top=t->stack+stk-512; top=((top-tls)&~15u)-4; /* the own data of the thread: its second word on a multiple of 16 */
		t->k.TlsData=(void*)top; t->k.StackBase=(void*)(top+tls); t->k.StackLimit=(void*)t->stack; t->k.Priority=8; t->rout=rout; t->ctx=ctx; t->sys=sys; t->live=1; u32* s=(u32*)((top-64)&~15u); *--s=0; *--s=(u32)first; *--s=0; *--s=0; *--s=0; *--s=0; *--s=~0u; t->esp=(u32)s; t->o=obj(THR,0,1); t->o->th=t; if (h) *h=t->o; if (id) *id=(void*)(i+1); unlock(f); return 0; } unlock(f); return 0xC0000017; }
static void STD K_ThreadEnd(long st) { cli(); now_->live=0; if (now_->o) now_->o->on=1; yield(); for (;;) { sti(); __asm__ volatile("hlt"); } }
static u64 clock_(void) { return (u64)ticks*10000ull+0x01C0000000000000ull; }
static int past(PLARGE_INTEGER t,u32 start) { if (!t) return 0; long long q=t->QuadPart; if (q<=0) return (u64)(ticks-start)*10000>=(u64)-q; return clock_()>=(u64)q; }
static int took(Obj* o,u32 pulses) { u32 f=locki(); int r=0; if (o->type==MUT) { if (o->on>0) { o->on--; o->th=now_; r=1; } else if (o->th==now_) { o->on--; r=1; } } else if (o->on>0) { r=1; if (o->type==SEM) o->on--; else if (!o->manual) o->on=0; } else if (o->pulses!=pulses) r=1; unlock(f); return r; }
static Obj* handle(void* h) { if ((u32)h==~1u) return now_->o; Obj* o=h; if (o<objs||o>=objs+128||!o->type) stop("STRANGE HANDLE",(u32)h); return o; }
static long STD K_WaitOne(void* h,u8 al,PLARGE_INTEGER t) { Obj* o=handle(h); u32 s=ticks,p=o->pulses; while (!took(o,p)) { if (past(t,s)) return 0x102; idle(); } return 0; }
static long STD K_WaitOneEx(void* h,char m,u8 al,PLARGE_INTEGER t) { return K_WaitOne(h,al,t); }
static long STD K_WaitMany(u32 n,void** h,int type,char m,u8 al,PLARGE_INTEGER t) { u32 s=ticks,p[8]; if (n>8) stop("WAITS FOR TOO MANY",n); for (u32 i=0;i<n;i++) p[i]=handle(h[i])->pulses; if (type==0) { for (u32 i=0;i<n;i++) while (!took(handle(h[i]),p[i])) { if (past(t,s)) return 0x102; idle(); } return 0; } for (;;) { for (u32 i=0;i<n;i++) if (took(handle(h[i]),p[i])) return i; if (past(t,s)) return 0x102; idle(); } }
static long STD K_Delay(char m,u8 al,PLARGE_INTEGER t) { u32 s=ticks; do idle(); while (!past(t,s)); return 0; }
static long STD K_Yield(void) { yield(); return 0; }
static long STD K_Event(void** h,void* a,int type,u8 on) { *h=obj(EV,on,type==0); return 0; } static long STD K_Sem(void** h,void* a,long n,long lim) { Obj* o=obj(SEM,n,0); o->limit=lim; *h=o; return 0; } static long STD K_Mutant(void** h,void* a,u8 own) { Obj* o=obj(MUT,own?0:1,0); if (own) o->th=now_; *h=o; return 0; }
static long STD K_Set(void* h,long* old) { Obj* o=handle(h); if (old) *old=o->on; o->on=1; return 0; } static long STD K_Clear(void* h) { handle(h)->on=0; return 0; } static long STD K_Pulse(void* h,long* old) { Obj* o=handle(h); if (old) *old=o->on; o->on=0; o->pulses++; return 0; }
static long STD K_SemRel(void* h,long n,long* old) { Obj* o=handle(h); u32 f=locki(); if (old) *old=o->on; o->on+=n; unlock(f); return 0; } static long STD K_MutRel(void* h,long* old) { Obj* o=handle(h); u32 f=locki(); if (old) *old=o->on; if (++o->on>0) o->th=0; unlock(f); return 0; }
static long STD K_Close(void* h) { if ((u32)h>=~1u) return 0; if (!h) return 0xC0000008; Obj* o=handle(h); if (o->type==THR&&o->th) o->th->o=0; o->type=0; return 0; }
static long STD K_Susp(void* h,u32* c) { if (c) *c=0; return 0; }
static long STD K_Ref(void* h,void* type,void** out) { Obj* o=(u32)h==~1u?0:handle(h); Thr* t=o?o->th:now_; if (!t) return 0xC0000008; *out=t; return 0; } static void __fastcall K_Deref(void* o) { }
static PKTHREAD STD K_Current(void) { return &now_->k; } static long STD K_Prio(PKTHREAD t,long p) { return 0; }
typedef struct { u32 a; long lock,rec; void* own; } Crit; /* only what a section needs, in the place of the real one: lock at 16, count at 20, owner at 24 */
typedef struct { u32 ev[4]; long LockCount,RecursionCount; void* Owner; } CS;
static void STD K_CSInit(CS* c) { memset(c,0,sizeof *c); c->LockCount=-1; } static u32 STD K_CSTry(CS* c) { u32 f=locki(),r=0; if (!c->Owner||c->Owner==now_) { c->Owner=now_; c->LockCount++; c->RecursionCount++; r=1; } unlock(f); return r; } static void STD K_CSEnter(CS* c) { while (!K_CSTry(c)) idle(); } static void STD K_CSLeave(CS* c) { u32 f=locki(); c->LockCount--; if (--c->RecursionCount<=0) { c->RecursionCount=0; c->Owner=0; } unlock(f); }
static PKINTERRUPT ints[16]; static PKDPC dpcs[32]; static volatile int ndpc,indpc; static KIRQL irql;
static void STD K_IntInit(PKINTERRUPT i,void* r,void* c,u32 vec,u8 q,int mode,u8 share) { memset(i,0,sizeof *i); i->ServiceRoutine=r; i->ServiceContext=c; i->BusInterruptLevel=vec-0x30; i->Irql=q; i->Mode=mode; }
static u8 STD K_IntOn(PKINTERRUPT i) { int n=i->BusInterruptLevel&15; u32 f=locki(); ints[n]=i; i->Connected=1; if (n>7) { outb(0xA1,inb(0xA1)&~(1<<(n-8))); outb(0x21,inb(0x21)&~4); } else outb(0x21,inb(0x21)&~(1<<n)); unlock(f); return 1; } static u8 STD K_IntOff(PKINTERRUPT i) { int n=i->BusInterruptLevel&15; u8 r=i->Connected; if (n>7) outb(0xA1,inb(0xA1)|1<<(n-8)); else outb(0x21,inb(0x21)|1<<n); ints[n]=0; i->Connected=0; return r; }
static u32 STD K_IntVec(u32 n,u8* q) { *q=26-n; return 0x30+n; }
static void STD K_DpcInit(PKDPC d,void* r,void* c) { memset(d,0,sizeof *d); d->DeferredRoutine=r; d->DeferredContext=c; }
static u8 STD K_DpcIn(PKDPC d,void* a,void* b) { u32 f=locki(); u8 r=0; if (!d->Inserted&&ndpc<32) { d->Inserted=1; d->SystemArgument1=a; d->SystemArgument2=b; dpcs[ndpc++]=d; r=1; } unlock(f); return r; }
static u8 STD K_DpcOut(PKDPC d) { u32 f=locki(); u8 r=0; for (int i=0;i<ndpc;i++) if (dpcs[i]==d) { for (;i<ndpc-1;i++) dpcs[i]=dpcs[i+1]; ndpc--; d->Inserted=0; r=1; } unlock(f); return r; }
void trap(u32* r) { u32 n=r[8]; if (n<32) { showmsg(); put("\nTHE PROGRAM STOPPED WITH FAULT "); hex(n); hex(r[9]); put("AT "); hex(r[10]); u32 a; __asm__ volatile("movl %%cr2,%0":"=r"(a)); put("ADDRESS "); hex(a); ch('\n'); for (int i=0;i<8;i++) hex(r[i]); u32* s=(u32*)r[3]+3; for (int i=0;i<24;i++) { if (!(i&7)) ch('\n'); hex(s[i]); } for (;;) __asm__ volatile("cli; hlt"); }
	n-=32; if (n==0) ticks++; else if (n<16&&ints[n]) ((u8(STD*)(void*,void*))ints[n]->ServiceRoutine)(ints[n],ints[n]->ServiceContext); if (n>7) outb(0xA0,0x20); outb(0x20,0x20);
	if (!indpc) { indpc=1; while (ndpc) { PKDPC d=dpcs[0]; for (int i=0;i<ndpc-1;i++) dpcs[i]=dpcs[i+1]; ndpc--; d->Inserted=0; sti(); ((void(STD*)(void*,void*,void*,void*))d->DeferredRoutine)(d,d->DeferredContext,d->SystemArgument1,d->SystemArgument2); cli(); } indpc=0; } }
static u8 STD K_Irql(void) { return irql; } static u8 STD K_Raise(void) { u8 o=irql; irql=2; return o; } static void __fastcall K_Lower(u8 q) { irql=q; } static u8 __fastcall K_RaiseTo(u8 q) { u8 o=irql; irql=q; return o; }

/* ---- PCI, the screen, times, small things ---- */
static void pcig(u32 bus,u32 dev,u32 fn,u32 reg) { outl(0xCF8,0x80000000u|bus<<16|dev<<11|fn<<8|(reg&0xFC)); }
static void pciw(u32 bus,u32 dev,u32 fn,u32 reg,u32 v) { pcig(bus,dev,fn,reg); outl(0xCFC,v); }
static void STD K_Pci(u32 bus,u32 slot,u32 reg,void* b,u32 n,u8 wr) { u8* p=b; u32 dev=slot&31,fn=slot>>5&7; for (;n;n--,reg++,p++) { pcig(bus,dev,fn,reg); if (wr) outb(0xCFC+(reg&3),*p); else *p=inb(0xCFC+(reg&3)); } }
static void* saved; static void* STD K_Saved(void) { return saved; } static void STD K_SetSaved(void* p) { saved=p; }
static void STD K_TvOption(void* base,u32 opt,u32 par,u32* res) { if (res) *res=0; if (opt==6&&res) *res=AV_PACK_HDTV|0x100|0x80000; }
static u32 STD K_Mode(void* base,u32 step,u32 m,u32 fmt,u32 pitch,u32 fb) { int w=m==0x88080801?720:640; mode(fb,pitch,w,480,fmt==0x12?32:16); return 0; }
static void STD K_Time(PLARGE_INTEGER t) { t->QuadPart=clock_(); } static u64 STD K_Perf(void) { u32 a,d; __asm__ volatile("rdtsc":"=a"(a),"=d"(d)); return (u64)d<<32|a; } static u64 STD K_PerfHz(void) { return 733333333; }
static void STD K_InitStr(PANSI_STRING d,const char* s) { u32 n=0; if (s) while (s[n]) n++; d->Length=n; d->MaximumLength=n+1; d->Buffer=(char*)s; }
static void STD K_Reg(void* r,u8 on) { } static void STD K_Persist(void* p,u32 n,u8 on) { } static void STD K_LockP(void* p,u32 n,u8 un) { }
static long __fastcall K_Xchg(long volatile* p,long v) { __asm__ volatile("xchgl %0,%1":"+r"(v),"+m"(*p)); return v; } static long __fastcall K_IncL(long volatile* p) { return __sync_add_and_fetch(p,1); } static long __fastcall K_DecL(long volatile* p) { return __sync_sub_and_fetch(p,1); } static long __fastcall K_CmpX(long volatile* p,long x,long c) { return __sync_val_compare_and_swap(p,c,x); }
static void STD K_Zero(void* p,u32 n) { memset(p,0,n); } static u32 STD K_Err(long s) { return s?31:0; } static long STD K_Setting(u32 i,u32* t,void* v,u32 n,u32* got) { if (v) memset(v,0,n); if (got) *got=n; if (t) *t=4; return 0; }
static long STD K_VQuery(u32 a,u32* m) { memset(m,0,28); m[0]=a&~4095u; m[1]=m[0]; m[2]=4; m[3]=4096; m[4]=0x1000; m[5]=4; return 0; } static long STD K_Protect(void** b,u32* n,u32 p,u32* o) { if (o) *o=4; return 0; }
static long STD K_No4(u32 a,u32 b,u32 c,u32 d) { return 0xC0000034; } static long STD K_NoLink(void* a,void* b) { return 0; } static long STD K_NoOpen(void** h,u32 a,void* o,u32* io,u32 s,u32 opt) { return 0xC0000034; } static long STD K_NoFull(void* a,void* b) { return 0xC0000034; }
static void K_Print(const char* s,...) { put(s); } static void STD K_Back(u32 why) { stop("THE GAME ENDED",why); } static void STD K_Raise_(u32* rec) { stop("THE GAME REPORTS",rec[0]); }
static void STD K_Sum0(u32* c) { *c=0x1234567; } static void STD K_Sum(u32* c,const u8* p,u32 n) { while (n--) *c=*c*31+*p++; } static void STD K_SumEnd(u32* c,u32* out) { for (int i=0;i<5;i++) out[i]=*c=*c*1103515245u+12345; } /* a plain sum, not the real one: nxdk only wants some number */
static ANSI_STRING xbename={31,32,"\\Device\\CdRom0\\default.xbe\0\0\0\0"}; static u32 launch; static u32 typ[4];

/* ---- the disc ---- */
static void iw(void) { while (inb(0x1F7)&0x80); }
static int sector(u32 lba,u32 n,u8* to) { while (n) { u32 k=n>16?16:n; iw(); outb(0x1F6,0xB0); for (int i=0;i<4;i++) inb(0x3F6); iw(); outb(0x1F1,0); outb(0x1F4,0); outb(0x1F5,8); outb(0x1F7,0xA0); iw(); if (!(inb(0x1F7)&8)) return 1; u8 c[12]={0x28,0,lba>>24,lba>>16,lba>>8,lba,0,0,k,0,0,0}; for (int i=0;i<12;i+=2) outw(0x1F0,c[i]|c[i+1]<<8); 
		u32 left=k*2048; while (left) { iw(); u8 s=inb(0x1F7); if (s&1) return 2; if (!(s&8)) continue; u32 m=inb(0x1F4)|inb(0x1F5)<<8; for (u32 i=0;i<m;i+=2) { u16 v=inw(0x1F0); if (left) { *to++=v; *to++=v>>8; left-=2; } } } iw(); lba+=k; n-=k; } return 0; }
static u8 buf[4096] __attribute__((aligned(16)));
static u32 fstart; static void fread_(u32 off,u32 n,u8* to) { while (n) { u32 in=off&2047,s=off/2048; if (!in&&n>=2048) { u32 k=n/2048; if (sector(fstart+s,k,to)) stop("DISC READING FAILED",s); to+=k*2048; off+=k*2048; n-=k*2048; } else { u32 k=2048-in; if (k>n) k=n; if (sector(fstart+s,1,buf)) stop("DISC READING FAILED",s); memcpy(to,buf+in,k); to+=k; off+=k; n-=k; } } }
static int find(u8* dir,u32 at,u32 size) { while (at*4+14<size) { u8* e=dir+at*4; u32 l=*(u16*)e,r=*(u16*)(e+2),n=e[13]; static const char want[]="default.xbe"; if (n==11) { int d=0; for (int i=0;i<11;i++) { int c=e[14+i]; if (c>='A'&&c<='Z') c+=32; if (c!=want[i]) d=1; } if (!d) { fstart=*(u32*)(e+4); return 1; } } if (l&&l!=0xFFFF&&find(dir,l,size)) return 1; if (!r||r==0xFFFF) return 0; at=r; } return 0; }

#define LIST X(1,K_Saved) X(2,K_TvOption) X(3,K_Mode) X(4,K_SetSaved) X(8,K_Print) X(14,K_Pool) X(15,K_PoolTag) X(17,K_FreeContig) X(24,K_Setting) X(44,K_IntVec) X(46,K_Pci) X(47,K_Reg) X(49,K_Back) \
	X(51,K_CmpX) X(52,K_DecL) X(53,K_IncL) X(54,K_Xchg) X(67,K_NoLink) X(69,K_Err) X(98,K_IntOn) X(99,K_Delay) X(100,K_IntOff) X(103,K_Irql) X(104,K_Current) X(107,K_DpcInit) X(109,K_IntInit) X(119,K_DpcIn) X(126,K_Perf) X(127,K_PerfHz) X(128,K_Time) X(129,K_Raise) X(160,K_RaiseTo) X(161,K_Lower) X(137,K_DpcOut) X(143,K_Prio) X(165,K_Contig) X(166,K_ContigEx) X(168,K_ClaimGpu) X(171,K_FreeContig) X(173,K_Phys) X(175,K_LockP) X(178,K_Persist) X(180,K_AllocSize) \
	X(184,K_VAlloc) X(186,K_Clear) X(187,K_Close) X(189,K_Event) X(190,K_NoOpen) X(192,K_Mutant) X(193,K_Sem) X(199,K_VFree) X(201,K_NoLink) X(202,K_NoOpen) X(203,K_NoLink) X(204,K_NoLink) X(205,K_Pulse) X(205,K_Pulse) X(210,K_NoFull) X(217,K_VQuery) X(221,K_MutRel) X(222,K_SemRel) X(224,K_Susp) X(225,K_Set) X(231,K_Susp) X(233,K_WaitOne) X(234,K_WaitOneEx) X(235,K_WaitMany) X(238,K_Yield) X(246,K_Ref) X(250,K_Deref) X(255,K_Thread) X(258,K_ThreadEnd) X(277,K_CSEnter) X(289,K_InitStr) X(291,K_CSInit) X(294,K_CSLeave) X(301,K_Err) X(302,K_Raise_) X(306,K_CSTry) X(320,K_Zero) X(335,K_Sum0) X(336,K_Sum) X(337,K_SumEnd)
static void* table[380]; static u8 stubs[380][16];
static void STD missing(u32 n) { stop("THE GAME ASKS FOR A SERVICE THAT IS NOT HERE, NUMBER",n); }
typedef struct { u16 lo,sel; u8 z,at; u16 hi; } Gate; static Gate idt[64]; static u64 gdt[8];
void kmain(void) {
	for (u32 i=0;i<0x150;i++) used[i]=1; /* the start program itself, the page lists */
	{ struct __attribute__((packed)) { u16 l; void* b; } g={sizeof gdt-1,gdt},d={sizeof idt-1,idt}; gdt[1]=0x00CF9B000000FFFFull; gdt[2]=0x00CF93000000FFFFull; u32 p=(u32)pcr; gdt[4]=0x0000930000000FFFull|(u64)(p&0xFFFFFF)<<16|(u64)(p>>24)<<56|(u64)0x40<<48; for (int i=0;i<64;i++) idt[i]=(Gate){isrs[i],8,0,0x8E,isrs[i]>>16}; __asm__ volatile("lgdt %0; ljmp $8,$1f; 1: movw $16,%%ax; movw %%ax,%%ds; movw %%ax,%%es; movw %%ax,%%ss; movw $32,%%ax; movw %%ax,%%fs; lidt %1"::"m"(g),"m"(d):"eax"); }
	/* where the parts of the console answer */
	pciw(0,1,0,0x64,0); pciw(0,1,0,0x68,0x00031000); pciw(0,1,0,0x6C,0x0E065491); pciw(0,1,0,0x10,0x8001); pciw(0,1,0,4,3); pciw(0,1,1,0x10,0x1001); pciw(0,1,1,0x14,0xC001); pciw(0,1,1,0x18,0xC201); pciw(0,1,1,4,1);
	pciw(0,2,0,0x10,0xFED00000); pciw(0,2,0,4,6); pciw(0,3,0,0x10,0xFED08000); pciw(0,3,0,4,6); pciw(0,4,0,0x10,0xFEF00000); pciw(0,4,0,0x14,0xE001); pciw(0,5,0,0x10,0xFE800000); pciw(0,5,0,4,6); pciw(0,6,0,0x10,0xD001); pciw(0,6,0,0x14,0xD201); pciw(0,6,0,0x18,0xFEC00000); pciw(0,6,0,4,7); pciw(0,9,0,0x20,0xFF61); pciw(0,9,0,4,5);
	pciw(0,30,0,0x18,0x00010100); pciw(0,30,0,0x20,0xFDF0FD00); pciw(0,30,0,0x24,0xF7F0F000); pciw(0,30,0,4,7); pciw(1,0,0,0x10,0xFD000000); pciw(1,0,0,0x14,0xF0000000); pciw(1,0,0,4,7);
	outb(0x20,0x11); outb(0xA0,0x11); outb(0x21,32); outb(0xA1,40); outb(0x21,4); outb(0xA1,2); outb(0x21,1); outb(0xA1,1); outb(0x21,0xFE); outb(0xA1,0xFF); outb(0x4D0,0x7A); outb(0x4D1,0x02); outb(0x43,0x34); outb(0x40,1125&255); outb(0x40,1125>>8);
	GPU(0x200)=~0u; GPU(0x100200)=0x03070103; GPU(0x100204)=0x11448000; GPU(0x680500)=0x00011C01; GPU(0x140)=0; GPU(0x600140)=0; screen=grab(300,0x200,PAGES,1,1)<<12; memset(P(screen),0,640*480*4); showmsg(); put("START PROGRAM FOR THE XBOX BENCHMARK\n");
	if (sector(32,1,buf)) { sector(32,1,buf); if (sector(32,1,buf)) stop("NO DISC",inb(0x1F1)); } if (cmp(buf,"MICROSOFT*XBOX*MEDIA",20)) stop("NO XBOX DISC",*(u32*)buf);
	u32 ds=*(u32*)(buf+20),dn=*(u32*)(buf+24); static u8 dir[16384]; if (dn>sizeof dir) dn=sizeof dir; if (sector(ds,(dn+2047)/2048,dir)) stop("THE LIST OF FILES CAN'T BE READ",ds); if (!find(dir,0,dn)) stop("NO DEFAULT.XBE",dn);
	fread_(0,4096,buf); static u8 head[4096]; memcpy(head,buf,4096); if (cmp(head,"XBEH",4)) stop("DEFAULT.XBE IS NO PROGRAM",*(u32*)head); u32 size=*(u32*)(head+0x10C),hs=*(u32*)(head+0x108); size=(size+4095)&~4095u; if (size>0x2800000) stop("THE GAME IS TOO BIG",size);
	u32 pg=grab(size>>12,0x200,PAGES,1,0); if (!pg) stop("NO ROOM FOR THE GAME",size); memset(P(pg<<12),0,size); for (u32 a=0;a<size;a+=4096) map(0x10000+a,(pg<<12)+a); fread_(0,hs,(u8*)0x10000); u32 ns=*(u32*)(head+0x11C),sh=*(u32*)(head+0x120); for (u32 i=0;i<ns;i++) { u32* s=(u32*)(sh+i*56); fread_(s[3],s[4],(u8*)s[1]); }
	for (int i=0;i<380;i++) { u8* c=stubs[i]; c[0]=0x68; *(u32*)(c+1)=i; c[5]=0xB8; *(u32*)(c+6)=(u32)missing; c[10]=0xFF; c[11]=0xD0; table[i]=c; }
	#define X(n,f) table[n]=(void*)f;
	LIST
	table[156]=(void*)&ticks; table[164]=&launch; table[326]=&xbename; table[259]=typ; 
	u32 th=*(u32*)(head+0x158),e=*(u32*)(head+0x128); u32 t=th^0x5B6D40B6,en=e^0xA8FC57AB; if (t<0x10000||t>=0x10000+size) { t=th^0xEFB1F152; en=e^0x94859D4B; } for (u32* q=(u32*)t;*q;q++) { u32 n=*q&0x7FFFFFFF; if (n>=380) stop("STRANGE SERVICE",n); u8* c=stubs[n]; if (table[n]!=c&&n!=156&&n!=164&&n!=326&&n!=259) { c[0]=0xC7; c[1]=5; *(u32*)(c+2)=(u32)&last; *(u32*)(c+6)=n; c[10]=0xE9; *(u32*)(c+11)=(u32)table[n]-(u32)(c+15); *q=(u32)c; } else *q=(u32)table[n]; }
	now_=&thr[0]; now_->live=1; void* h; K_Thread(&h,0,0x10000,64,0,(void*)en,0,0,0,0); { Thr* x=&thr[1]; x->sys=0; } thr[0].live=1; pcr[7]=(u32)pcr; pcr[8]=(u32)&pcr[10]; GPU(0x140)=0; sti(); for (;;) idle(); }
