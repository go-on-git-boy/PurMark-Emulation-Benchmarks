/* maths.h : the few things of a C library the game needs, our own */
void* memcpy(void* d,const void* s,size_t n) { U8* a=d; const U8* b=s; if (!(((size_t)a|(size_t)b)&7)) for (;n>7;n-=8,a+=8,b+=8) *(U64*)a=*(const U64*)b; else if (!(((size_t)a|(size_t)b)&3)) for (;n>3;n-=4,a+=4,b+=4) *(U32*)a=*(const U32*)b; while (n--) *a++=*b++; return d; }
void* memset(void* d,int c,size_t n) { U8* a=d; U64 v=(c&255)*0x0101010101010101ull; for (;n&&(size_t)a&7;n--) *a++=c; for (;n>7;n-=8,a+=8) *(U64*)a=v; while (n--) *a++=c; return d; }
#define sqrtf(x) __builtin_sqrtf(x)
#define fabsf(x) __builtin_fabsf(x)
static inline long lrintf(float x) { union { double d; int i[2]; } u; __asm__("fctiw %0,%1":"=d"(u.d):"d"((double)x)); return u.i[1]; }
static inline float floorf(float x) { long i=(long)x; float f=i; return f>x?f-1:f; }
static float fmodf(float a,float b) { double q=(double)a/b; return a-(double)(long)q*b; }
static double sind(double x) { double k=x*0.31830988618379067; long n=(long)(k+(k<0?-.5:.5)); x-=n*3.14159265358979324; double y=x*x,s=x*(1+y*(-1/6.+y*(1/120.+y*(-1/5040.+y*(1/362880.+y*(-1/39916800.+y/6227020800.)))))); return n&1?-s:s; }
static float sinf(float x) { return sind(x); } static float cosf(float x) { return sind(x+1.57079632679489662); }
static double exp2d(double x) { if (x<-1000) return 0; if (x>1000) x=1000; long n=(long)(x+(x<0?-.5:.5)); double f=(x-n)*0.69314718055994531,r=1+f*(1+f*(.5+f*(1/6.+f*(1/24.+f*(1/120.+f*(1/720.+f/5040.)))))); union { U64 u; double d; } k; k.u=(U64)(n+1023)<<52; return r*k.d; }
static double log2d(double x) { union { double d; U64 u; } k; k.d=x; long n=(long)(k.u>>52)-1023; k.u=(k.u&0xFFFFFFFFFFFFFull)|1023ull<<52; double m=k.d; if (m>1.41421356) { m*=.5; n++; } double z=(m-1)/(m+1),y=z*z; return n+2.88539008177792681*z*(1+y*(1/3.+y*(1/5.+y*(1/7.+y*(1/9.+y/11.))))); }
static float expf(float x) { return exp2d(x*1.44269504088896341); } static float powf(float a,float b) { return b==0?1:a<=0?0:exp2d(b*log2d(a)); }
static double atand(double x) { int inv=0,neg=x<0; if (neg) x=-x; if (x>1) { x=1/x; inv=1; } double o=0; if (x>.41421356) { x=(x-1)/(x+1); o=.785398163397448; } double y=x*x,r=o+x*(1+y*(-1/3.+y*(1/5.+y*(-1/7.+y*(1/9.+y*(-1/11.+y*(1/13.-y/15.))))))); if (inv) r=1.57079632679489662-r; return neg?-r:r; }
static float atan2f(float y,float x) { if (x==0&&y==0) return 0; if (x>0) return atand((double)y/x); if (x<0) return atand((double)y/x)+(y<0?-3.14159265358979324:3.14159265358979324); return y<0?-1.57079632679489662:1.57079632679489662; }
static float asinf(float x) { return atan2f(x,sqrtf(1-x*x)); }
static int abs(int x) { return x<0?-x:x; }
