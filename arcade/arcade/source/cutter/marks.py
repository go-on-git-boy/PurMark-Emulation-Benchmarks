# marks.py : gives single figures a section of their own in src/scenes.h, and hooks that tell where they stand on the screen
import re
s=open('src/scenes.h').read()
def r(a,b,n=1):
    global s
    assert s.count(a)>=1,a; s=s.replace(a,b,n)
s='extern float trav; extern int rowpick; static void anchor(int k,float x,float y,float z,float size);\n'+s
r('for (int i=0;i<6;i++) { int id=i+first;','for (int i=0;i<6;i++) { sect=20+i; int id=i+first;'); r('Pose p=placed(x,y,z,-o*.8f,s),h;','anchor(i,x,y,z,s); Pose p=placed(x,y,z,-o*.8f,s),h;')
r('screens_back(FLIGHT,T);','sect=26; anchor(6,15,15+fsin(T*.13f)*1.2f,34,9); screens_back(FLIGHT,T);')
r('sky(T565(TX_SKY(1)),T*.006f); ground_of(','sky(T565(TX_SKY(1)),T*.006f); sect=17; ground_of(')
r('static float hills(float x,float z) {','static int flat_; static float hills(float x,float z) { if (flat_) z=0;')
r('static void flight(float T) { travel=T*4;','static void flight(float T) { flat_=trav>=0; travel=trav>=0?trav:T*4;')
r('sky(live(0),T*.004f); heights(); ground_of(','sky(live(0),T*.004f); sect=17; heights(); ground_of(')
r('static void race(float T) { travel=T*22;','static void race(float T) { travel=trav>=0?trav:T*22;')
r('for (int i=0;i<6;i++) { float z=carz(i,T),','for (int i=0;i<6;i++) { sect=20+i; float z=carz(i,T),'); r('ground=p.m[7]; for (int k=0;k<n;k++)','anchor(i,p.m[3],p.m[7],p.m[11],1); ground=p.m[7]; for (int k=0;k<n;k++)')
r('screens_back(RACE,T);','sect=26; anchor(6,cx_(60)-15,cy_(60)+19+fsin(T*.17f)*.6f,60,1); screens_back(RACE,T);'); r('Pose p=placed(x,y,z,fsin(T*.2f)*.012f,1),b;','anchor(7,x,y,z,1); Pose p=placed(x,y,z,fsin(T*.2f)*.012f,1),b;')
r('Pose p=placed(fsin(T*.21f)*.3f,2.2f+.1f*fsin(T),7.6f,b,1);','anchor(0,fsin(T*.21f)*.3f,2.2f+.1f*fsin(T),7.6f,1); Pose p=placed(fsin(T*.21f)*.3f,2.2f+.1f*fsin(T),7.6f,b,1);')
r('Pose p=placed(x,y,5.4f,-.09f-a*.03f,1),l;','anchor(1,x,1.3f,5.4f,1); Pose p=placed(x,y,5.4f,-.09f-a*.03f,1),l;')
r('for (int r=0;r<CAT_ROWS;r++) for','for (int r=0;r<CAT_ROWS;r++) if (rowpick<0||rowpick==r) for')
r('for (int i=0;i<7;i++) { P3 k=kitten(i,T); Pose p=placed(k.x','for (int i=0;i<7;i++) { sect=20+i; P3 k=kitten(i,T); anchor(i,k.x,k.y+1,k.z,1); Pose p=placed(k.x')
for i in range(4): r('player(%d,'%i if i<3 else 'player(3,','sect=%d; anchor(%d,%s,0,%s,1); player(%d,'%(27+i,7+i,('-7.4f','-4.4f','4.4f','7.4f')[i],('7.6f','5.4f','5.4f','7.6f')[i],i),1) if 0 else None
s=s.replace('player(0,-7.4f,7.6f,.04f,T); player(1,-4.4f,5.4f,.02f,T); player(2,4.4f,5.4f,-.02f,T); player(3,7.4f,7.6f,-.04f,T);','sect=27; anchor(7,-7.4f,0,7.6f,1); player(0,-7.4f,7.6f,.04f,T); sect=28; anchor(8,-4.4f,0,5.4f,1); player(1,-4.4f,5.4f,.02f,T); sect=29; anchor(9,4.4f,0,5.4f,1); player(2,4.4f,5.4f,-.02f,T); sect=30; anchor(10,7.4f,0,7.6f,1); player(3,7.4f,7.6f,-.04f,T); sect=6;'); assert 'sect=30' in s
r('MARK(4); /* the strings','anchor(11,0,8,15,1); MARK(4); /* the strings'); r('float s=i-3,t=fsin(T*5+i*.2f)*.12f,loose=T-1.2f*i-1;','float s=i-3,t=fsin(T*5+i*.2f)*.12f,loose=T-1.2f*i-1; anchor(20+i*3,s*.13f,3.2f+i*.12f,10.4f,loose<0); anchor(21+i*3,s*2.2f+t,k.y+4.2f+t,6.4f,1); anchor(22+i*3,k.x,k.y+1.4f,k.z,1); if (i==0||i==6) { anchor(41+(i?2:0),s*.13f,1.7f,10.35f,1); anchor(42+(i?2:0),s*.13f-.6f,12.6f,10.35f,1); }')
r('u32 glow=T4444(TX_GLOW); screens_front(part,T);','u32 glow=T4444(TX_GLOW); sect=10; screens_front(part,T);')
r('if (part==FLIGHT) { hdr(SEETHROUGH','if (part==FLIGHT) { sect=11; hdr(SEETHROUGH'); r('mist(T,1); mist(T,0);','sect=12; mist(T,1); mist(T,0);'); r('drool(T); hdr','sect=11; drool(T); sect=12; hdr'); r('if (T>7.9f) {','sect=11; if (T>7.9f) {'); r('smoke(T,1); smoke(T,0);','sect=12; smoke(T,1); smoke(T,0); sect=13;'); r('for (int i=0;i<FLYING_DUST;i++)','sect=14; for (int i=0;i<FLYING_DUST;i++)'); r('if ((T>3.3f&&T<5)||T>9.2f) {','sect=15; if ((T>3.3f&&T<5)||T>9.2f) {')
r('{ ice(T,1); ice(T,0);','{ sect=11; ice(T,1); ice(T,0); sect=12;'); r('for (int i=0;i<21;i++) { int c=i/3','sect=13; for (int i=0;i<21;i++) { int c=i/3'); r('static const u32 bc[6]','sect=14; static const u32 bc[6]'); r('static const u32 dust[4]','sect=16; static const u32 dust[4]')
r('MARK(2); lights(.26f,.2f,.34f','anchor(11,0,6,12,1); MARK(2); lights(.26f,.2f,.34f'); r('MARK(6); /* the coffin','for (int i=0;i<4;i++) anchor(12+i,(i<2?i*6.2f-9.6f:i*6.2f-9.f),0,13.4f,1); MARK(6); /* the coffin')
r('MARK(3); lights(.36f,.24f,.36f,.86f,.6f,.58f);','anchor(7,0,10,112,1); MARK(3); lights(.36f,.24f,.36f,.86f,.6f,.58f);')
open('src/scenes.h','w').write(s)
# the two pages, from benchmark.c
import sys
b=open(sys.argv[1]+'/benchmark.c').read(); i=b.index('#define GREY 0xff'); j=b.index('static APART void show('); k=b.index('/* the name in big letters'); l=b.index('static void tenth('); m=b.index('/* the numbers, seen from inside the mouth */'); n=b.index('extern u32 bss0[]')
t=b[i:j]+b[k:l]+b[m:n]; t=t.replace('static void middle(','static int nowords; static void middle(').replace('text(320-n*3.5f*s+2','if (nowords) return; text(320-n*3.5f*s+2'); q=t.index('eol(); hdr(SEETHROUGH,4,5,6,0,0,0,0,0); quad(110,66'); t=t[:q]+'eol(); }\n'
t=t.replace('eol(); fontlist(); logo(','eol(); if (nowords==2) return; fontlist(); logo('); t=t[:t.index('char s[16]; text(24,452')]+'eol(); }\n'+t[t.index('/* the numbers, seen'):]
open('src/pages.h','w').write(t)
