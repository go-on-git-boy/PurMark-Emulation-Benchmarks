/* fixed.h : broken numbers for a processor that can only count whole ones: 16 bits before the point, 16 behind it (own work). Included as C++ */
typedef int s32_; typedef unsigned u32_;
struct Fx { s32_ v; Fx()=default; constexpr Fx(int i):v((s32_)((u32_)i<<16)) {} constexpr Fx(unsigned i):v((s32_)(i<<16)) {} constexpr Fx(__SIZE_TYPE__ i,int):v((s32_)i) {} constexpr Fx(double f):v((s32_)(f*65536+(f<0?-.5:.5))) {} explicit constexpr operator int() const { return v<0?-(-v>>16):v>>16; } };
#define RAWF(x) Fx((__SIZE_TYPE__)(x),0)
#define AF static inline __attribute__((always_inline))
AF s32_ mul_(s32_ a,s32_ b) { s32_ h; __asm__("muls.l %2,%1:%0\n\tmove.w %1,%0\n\tswap %0":"+d"(a),"=&d"(h):"dmi"(b):"cc"); return a; }
AF s32_ div_(s32_ a,s32_ b) { s32_ h=a>>16; a=(s32_)((u32_)a<<16); if (!b) b=1; __asm__("divs.l %2,%1:%0":"+d"(a),"+d"(h):"dmi"(b):"cc"); return a; }
AF constexpr Fx operator+(Fx a,Fx b) { return Fx((__SIZE_TYPE__)(a.v+b.v),0); } AF constexpr Fx operator-(Fx a,Fx b) { return Fx((__SIZE_TYPE__)(a.v-b.v),0); } AF constexpr Fx operator-(Fx a) { return Fx((__SIZE_TYPE__)-a.v,0); }
AF Fx operator*(Fx a,Fx b) { if (__builtin_constant_p(a.v)&&__builtin_constant_p(b.v)) return RAWF((s32_)((long long)a.v*b.v>>16)); return RAWF(mul_(a.v,b.v)); } AF Fx operator*(Fx a,int b) { return RAWF(a.v*b); } AF Fx operator*(int a,Fx b) { return RAWF(b.v*a); } AF Fx operator*(Fx a,unsigned b) { return RAWF(a.v*(int)b); } AF Fx operator*(unsigned a,Fx b) { return RAWF(b.v*(int)a); }
AF Fx operator/(Fx a,Fx b) { if (__builtin_constant_p(a.v)&&__builtin_constant_p(b.v)) return RAWF((s32_)(((long long)a.v<<16)/b.v)); return RAWF(div_(a.v,b.v)); } AF Fx operator/(Fx a,int b) { return RAWF(a.v/b); } AF Fx operator/(int a,Fx b) { if (__builtin_constant_p(b.v)&&!(b.v&0xFFFF)) return RAWF((a<<16)/(b.v>>16)); return RAWF(div_(a<<16,b.v)); } AF Fx operator/(unsigned a,Fx b) { return (int)a/b; }
AF Fx& operator+=(Fx& a,Fx b) { a.v+=b.v; return a; } AF Fx& operator-=(Fx& a,Fx b) { a.v-=b.v; return a; } AF Fx& operator*=(Fx& a,Fx b) { a=a*b; return a; }
AF constexpr bool operator<(Fx a,Fx b) { return a.v<b.v; } AF constexpr bool operator>(Fx a,Fx b) { return a.v>b.v; } AF constexpr bool operator<=(Fx a,Fx b) { return a.v<=b.v; } AF constexpr bool operator>=(Fx a,Fx b) { return a.v>=b.v; } AF constexpr bool operator==(Fx a,Fx b) { return a.v==b.v; } AF constexpr bool operator!=(Fx a,Fx b) { return a.v!=b.v; }
#define float Fx
