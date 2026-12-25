#!/bin/bash
# prep.sh DREAMCAST_SOURCE : the Dreamcast benchmark's drawing code, made ready for this computer in src/
rm -rf src; mkdir src; cp "$1"/{base.h,shapes.h,colormap.h,art.h,models.h,load.h,scenes.h,font.h,jokes.h} src/; cd src
python3 - <<'P'
import re
b=open('base.h').read(); a=b.index('/* start, and an interrupt'); e=b.index('volatile u32 irqs'); b=b[:a]+b[e:]
b=b.replace('__asm__ volatile("pref @%0"::"r"(sq));','ta((u32*)sq);').replace('int main(void);','void ta(u32*);').replace('void* memset(void* d,int c,u32 n) { u8* p=d; while (n--) *p++=c; return d; }','').replace('void* memcpy(void* d,const void* s,u32 n) { u8* p=d; const u8* q=s; while (n--) *p++=*q++; return d; }','')
b=b.replace('static void hdr(int list','static void hdr(int list'); open('base.h','w').write(b)
s=open('shapes.h').read(); s=re.sub(r'__asm__\("fr\d+"\)','',s)
s=re.sub(r'#define FTRV.*','static float XM[16]; static void ftrv_(float*x,float*y,float*z,float*w) { float a=*x,b=*y,c=*z,d=*w; *x=XM[0]*a+XM[4]*b+XM[8]*c+XM[12]*d; *y=XM[1]*a+XM[5]*b+XM[9]*c+XM[13]*d; *z=XM[2]*a+XM[6]*b+XM[10]*c+XM[14]*d; *w=XM[3]*a+XM[7]*b+XM[11]*c+XM[15]*d; }\n#define FTRV(x,y,z,w) ftrv_(&x,&y,&z,&w)',s)
s=re.sub(r'#define PREF.*','#define PREF(q) ta((u32*)(q))',s); s=re.sub(r'static void xmtrx\(.*\n','static void xmtrx(const float* p) { for (int i=0;i<16;i++) XM[i]=p[i]; }\n',s)
s=s.replace('__asm__ volatile("pref @%0"::"r"(v+2));',''); s=re.sub(r'__asm__ volatile\("fipr.*?"f"\(d\)\);','w=x*a+y*b+z*c+w*d;',s); s=s.replace('register ','')
i=s.index('#ifdef STAT'); j=s.index('#endif',i)+6; s=s[:i]+'extern int sect;\n#define MARK(k) sect=k;'+s[j:]
s=s.replace('static void haze(float from,float to,u32 color) {','extern float hz0,hz1; extern u32 hzc; static void haze(float from,float to,u32 color) { hz0=from; hz1=to; hzc=color;')
s=s.replace('zoom*zoom+320*320','zoom*zoom+440*440').replace('320*a1','440*a1'); assert '__asm__' not in s; open('shapes.h','w').write(s)
c=open('scenes.h').read(); c=c.replace('static u32 landc','static u32 landc'); open('scenes.h','w').write(c)
P
