/* divide.c : divisions for processors that don't have them; 32 bits through the floating point part, which is exact for them */
typedef unsigned long long u64; typedef long long s64;
u64 __udivdi3(u64 a,u64 b) { u64 q=0,r=0; for (int i=63;i>=0;i--) { r=r<<1|(a>>i&1); if (r>=b) { r-=b; q|=1ull<<i; } } return q; }
s64 __divdi3(s64 a,s64 b) { int n=(a<0)!=(b<0); u64 q=__udivdi3(a<0?-(u64)a:(u64)a,b<0?-(u64)b:(u64)b); return n?-(s64)q:(s64)q; }
#ifdef __arm__
int __aeabi_idiv(int a,int b) { return (int)((double)a/(double)b); }
unsigned __aeabi_uidiv(unsigned a,unsigned b) { return (unsigned)((double)a/(double)b); }
u64 __aeabi_idivmod(int a,int b) { int q=__aeabi_idiv(a,b); return (u64)(unsigned)(a-q*b)<<32|(unsigned)q; }
u64 __aeabi_uidivmod(unsigned a,unsigned b) { unsigned q=__aeabi_uidiv(a,b); return (u64)(a-q*b)<<32|q; }
s64 bench_div(s64 a,s64 b) __asm__("bench_div"); s64 bench_div(s64 a,s64 b) { return __divdi3(a,b); }
u64 bench_udiv(u64 a,u64 b) __asm__("bench_udiv"); u64 bench_udiv(u64 a,u64 b) { return __udivdi3(a,b); }
/* these give the rest in r2 and r3 too; the game doesn't ask for it */
__asm__(".globl __aeabi_ldivmod\n.type __aeabi_ldivmod,%function\n__aeabi_ldivmod: b bench_div\n.globl __aeabi_uldivmod\n.type __aeabi_uldivmod,%function\n__aeabi_uldivmod: b bench_udiv\n");
void* memset(void*,int,unsigned); void __aeabi_memclr4(void* p,unsigned n) { memset(p,0,n); } void __aeabi_memclr8(void* p,unsigned n) { memset(p,0,n); } void __aeabi_memclr(void* p,unsigned n) { memset(p,0,n); }
#endif
