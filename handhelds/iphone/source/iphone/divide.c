/* divide.c : whole numbers divided with the processor's floating point part, which is exact for 32 bits */
int __divsi3(int a,int b) { return (int)((double)a/(double)b); }
unsigned __udivsi3(unsigned a,unsigned b) { return (unsigned)((double)a/(double)b); }
int __modsi3(int a,int b) { return a-__divsi3(a,b)*b; }
unsigned __umodsi3(unsigned a,unsigned b) { return a-__udivsi3(a,b)*b; }
unsigned long long __udivdi3(unsigned long long a,unsigned long long b) { unsigned long long q=0,r=0; for (int i=63;i>=0;i--) { r=r<<1|(a>>i&1); if (r>=b) { r-=b; q|=1ull<<i; } } return q; }
long long __divdi3(long long a,long long b) { int n=(a<0)!=(b<0); unsigned long long q=__udivdi3(a<0?-a:a,b<0?-b:b); return n?-(long long)q:(long long)q; }
