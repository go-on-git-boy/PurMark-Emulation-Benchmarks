/* lib.c : the few helpers that the compiler asks for, written for this game: the processor's word begins with its high byte, for which the usual library has no version */
typedef unsigned u32; typedef unsigned long long u64; typedef unsigned char u8;
void* memset(void* d,int v,unsigned n) { u8* p=d; while (n&&((u32)p&3)) { *p++=(u8)v; n--; } u32 w=(u8)v*0x01010101u,*q=(u32*)p; for (;n>=16;n-=16) { __asm__ volatile("":"+r"(q)); q[0]=w; q[1]=w; q[2]=w; q[3]=w; q+=4; } p=(u8*)q; while (n--) { __asm__ volatile("":"+r"(p)); *p++=(u8)v; } return d; }
void* memcpy(void* d,const void* s,unsigned n) { u8* p=d; const u8* q=s; if (!(((u32)p|(u32)q)&3)) for (;n>=4;n-=4) { __asm__ volatile("":"+r"(p)); *(u32*)p=*(const u32*)q; p+=4; q+=4; } while (n--) { __asm__ volatile("":"+r"(p)); *p++=*q++; } return d; }
void* memmove(void* d,const void* s,unsigned n) { u8* p=d; const u8* q=s; if (p<=q||p>=q+n) return memcpy(d,s,n); while (n--) { __asm__ volatile("":"+r"(p)); p[n]=q[n]; } return d; }
/* division: remainder and result, one bit after the other, beginning at the first that matters */
static inline u32 divide(u32 a,u32 b,u32* r) { u32 q=0,bit=1; if (!b) { *r=a; return 0; } while (b<a&&!(b>>31)) { b<<=1; bit<<=1; } for (;bit;bit>>=1,b>>=1) if (a>=b) { a-=b; q|=bit; } *r=a; return q; }
u32 __aeabi_uidiv(u32 a,u32 b) { u32 r; return divide(a,b,&r); }
int __aeabi_idiv(int a,int b) { u32 r,q=divide(a<0?-(u32)a:(u32)a,b<0?-(u32)b:(u32)b,&r); return (a^b)<0?-(int)q:(int)q; }
/* these two give the result in r0 and the remainder in r1 */
u64 __aeabi_uidivmod(u32 a,u32 b) { u32 r,q=divide(a,b,&r); return (u64)q<<32|r; }
u64 __aeabi_idivmod(int a,int b) { u32 r,q=divide(a<0?-(u32)a:(u32)a,b<0?-(u32)b:(u32)b,&r); if ((a^b)<0) q=-q; if (a<0) r=-r; return (u64)q<<32|r; }
static u64 divide64(u64 a,u64 b,u64* r) { u64 q=0; int n=0; if (!b) { *r=a; return 0; } while (b<a&&!(b>>63)) { b<<=1; n++; } for (;n>=0;n--,b>>=1) { q<<=1; if (a>=b) { a-=b; q|=1; } } *r=a; return q; }
u64 udiv64(u64 a,u64 b,u64* r) { return divide64(a,b,r); }
u64 ldiv64(long long a,long long b,u64* r) { u64 m,q=divide64(a<0?-(u64)a:(u64)a,b<0?-(u64)b:(u64)b,&m); *r=a<0?-m:m; return (a^b)<0?-q:q; }
