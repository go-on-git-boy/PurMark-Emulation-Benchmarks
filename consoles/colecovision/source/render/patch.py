# patch.py : turns the renderer into one for small consoles: the camera can stand still, land and road can run in a circle, single parts can be drawn, and every thing says where it stands
import re
s=open('build/scenes.h').read()
s='''static float CT=-1; static int LOOPK,HEAD=-1,NECKP=-1,CAR=-1,LEVEL=-1,KIT=-1,PLAY=-1,BAND=0,SAY,STR=-1,PLAIN_ROAD; static float cam(float T) { return CT>=0?CT:T; }
static void mark_(char c,int i,int k,int id,float x,float y,float z,float s) { if (!SAY) return; Pose w=placed(0,0,0,0,1); at(&w); usexf(); RP r=moved(x,y,z); fprintf(stderr,"%c %d %d %d %d %.2f %.2f %.4f\\n",c,(int)(step_),i,k,id,r.x,r.y,r.iz>0?s*r.iz*zoom:-1); }
#define K_(k) (LOOPK?((k)%LOOPK+LOOPK)%LOOPK:(k))
'''+s
def sub(a,b,n=1):
    global s; assert s.count(a)>=1,a; s=s.replace(a,b) if n==0 else s.replace(a,b,n)
# camera
for m in set(re.findall(r'view\([^;]*\);',s)): s=s.replace(m,m.replace('(T*','(cam(T)*'))
# FLIGHT land: every row of loudspeakers the same, hills stand still
sub('travel=T*4;','travel=T*4; if (LOOPK) travel=fmodf(T*4,6.f*LOOPK);'); sub('int k=j+base;','int k=K_(j+base),k0=j+base;'); sub('wz=k*6.f+hash(i+30,k)','wz=k0*6.f+hash(i+30,k)')
sub('hills(x,wz)-.3f-bow','hills(x,LOOPK?z:wz)-.3f-bow'); sub('float w=((int)(travel*.25f)+j-5)*4.f','float w=((LOOPK?0:(int)(travel*.25f))+j-5)*4.f-(LOOPK?travel-(int)(travel*.25f)*4.f:0)'); sub('hash(i,k+50)','hash(i,k+50)')
# chain
sub('model(i<1?head_open:head_open2,&h,SKIN_T(id%7),5,0);','mark_(\'c\',i,0,id,x,y,z,s); if (HEAD==-1||HEAD==i) model(i<1?head_open:head_open2,&h,SKIN_T(id%7),5,0);'); sub('if (i<5) { at(&w); clayhead(); skin=SKIN_T((id+1)%7);','if (i<5&&(NECKP==-1||NECKP==i)) { at(&w); clayhead(); skin=SKIN_T((id+1)%7);')
# RACE
sub('travel=T*22;','travel=T*22; if (LOOPK) travel=fmodf(T*21.4285714f,2.5f*LOOPK);')
sub('int r=j+(int)(travel/1.4f); rowz=j*1.4f-14-(travel-(int)(travel/1.4f)*1.4f);','const float D_=LOOPK?1.25f:1.4f; int r=j+(int)(travel/D_); rowz=j*D_-14-(travel-(int)(travel/D_)*D_); const float q_=LOOPK?1.f/6:0;'); sub('r1=fsin(r*.525f); r2=fcos(r*.525f); r3=fsin(r*1.11f); r4=fcos(r*1.11f);','if (LOOPK) { r1=fsin(r*q_); r2=fcos(r*q_); r3=fsin(r*q_*2); r4=fcos(r*q_*2); } else { r1=fsin(r*.525f); r2=fcos(r*.525f); r3=fsin(r*1.11f); r4=fcos(r*1.11f); }')
sub('hash(k&63,s+2)','hash(K_(k)&63,s+2)'); sub('te[k%3]','te[K_(k)%3]')
sub('for (int i=0;i<6;i++) { float z=carz(i,T)','for (int i=0;i<6;i++) if (CAR==-1||CAR==i) { float z=carz(i,T)')
sub('car((i+k)%3,k>0||i>0,&q,T*3.5f,wob*3);','mark_(\'k\',i,k,(i+k)%3,q.m[3],q.m[7],q.m[11],fsqrt_(q.m[0]*q.m[0]+q.m[4]*q.m[4]+q.m[8]*q.m[8])); if (LEVEL==-1||LEVEL==k) car((i+k)%3,k>0||i>0,&q,T*3.5f,wob*3);')
sub('Pose p=placed(x,y,z,fsin(T*.2f)*.012f,1),b;','mark_(\'g\',0,0,0,x,y,z,1); Pose p=placed(x,y,z,fsin(T*.2f)*.012f,1),b;')
# screens
sub('int n=screens(part,T,p); skin=SKIN_T(0);','int n=screens(part,T,p); for (int i=0;i<n;i++) mark_(\'e\',i,0,0,p[i].m[3],p[i].m[7],p[i].m[11],fsqrt_(p[i].m[0]*p[i].m[0]+p[i].m[4]*p[i].m[4])); skin=SKIN_T(0);')
# CROWD
sub('ground=.45f; model(comedian','ground=.45f; mark_(\'m\',0,0,0,p.m[3],p.m[7],p.m[11],1); model(comedian'); sub('model(mic,&m','mark_(\'m\',1,0,0,m.m[3],m.m[7],m.m[11],1); model(mic,&m'); sub('float o=.7f+.4f','mark_(\'l\',0,0,0,x,y,5.4f,1); float o=.7f+.4f')
# BATTLE
sub('float s=i-3,t=fsin(T*5+i*.2f)*.12f,loose=T-1.2f*i-1;','float s=i-3,t=fsin(T*5+i*.2f)*.12f,loose=T-1.2f*i-1; mark_(\'s\',i,0,0,s*.13f,3.2f+i*.12f,10.4f,1); mark_(\'s\',i,1,0,s*2.2f+t,k.y+4.2f+t,6.4f,1); mark_(\'s\',i,2,0,k.x,k.y+1.4f,k.z,1); if (STR!=-1&&STR!=i) continue;')
sub('model(ki[i],&q,SKIN_T(i),5,0);','mark_(\'t\',i,0,0,k.x,k.y,k.z,.55f); if (KIT!=-1&&KIT!=i) continue; model(ki[i],&q,SKIN_T(i),5,0);')
open('build/scenes.h','w').write(s)
h=open('host.c').read()
if 'env_' not in h: h=h.replace('int main(int c,char** v) { begin_();','#define env_(n) if (getenv(#n)) n=atof(getenv(#n))\nint main(int c,char** v) { begin_(); env_(CT); env_(LOOPK); env_(HEAD); env_(NECKP); env_(CAR); env_(LEVEL); env_(KIT); env_(SAY); env_(STR); env_(BAND);')
open('host.c','w').write(h)
# second part: loops that close
s=open('build/scenes.h').read()
s=s.replace('static int LOOPK,','static float V0,SHAKE=-1,GT=-1,ST=-1; static int NOBITS; static int LOOPK,',1)
sub('q[i].uv=shorts(i*us,j*vs); q[i].c=c(i,j);','q[i].uv=shorts(i*us,j*vs+V0); q[i].c=c(i,j);')
sub('ground_of(15,100,road,roadc,.143f,.1f,live(1));','V0=LOOPK?((int)(travel/1.25f)%6)/6.f:0; ground_of(15,100,road,roadc,.143f,LOOPK?1/6.f:.1f,live(1)); V0=0;')
sub('ground_of(40,40,land,landc,.6f,.6f,T565(TX_TONGUE));','V0=LOOPK?((int)(travel*.25f)%3)/3.f:0; ground_of(40,40,land,landc,.6f,LOOPK?2/3.f:.6f,T565(TX_TONGUE)); V0=0;')
sub('b=fsin(T*.6f+hash(i+90,k))','b=fsin(T*(LOOPK?1/1.5f:.6f)+hash(i+90,k))')
sub('MARK(3); lights(.36f,.24f,.36f,.86f,.6f,.58f);','float keepT=T; if (LOOPK) T=2; MARK(3); lights(.36f,.24f,.36f,.86f,.6f,.58f);'); sub('screens_back(FLIGHT,T); MARK(5);','screens_back(FLIGHT,T); T=keepT; MARK(5);')
s=s.replace('T*.004f)','(LOOPK?2:T)*.004f)').replace('T*.006f)','(LOOPK?2:T)*.006f)')
sub('int n=screens(part,T,p); for','int n=EYES?screens(part,T,p):0; for'); sub('int n=screens(part,T,p); if (n)','int n=EYES?screens(part,T,p):0; if (n)')
sub("model(comedian,&p,SKIN_T(1),5,0);","if (!MICONLY) model(comedian,&p,SKIN_T(1),5,0);")
s=s.replace('static float V0,','static int EYES=1,MICONLY; static float V0,',1)
s=s.replace('static float V0,','static float ET=-1,LID=-1; static int GATE=1,MICOFF; static float V0,',1)
sub('float look=fsin(T*.19f+i*.02f)*.13f;','float look=fsin((ET>=0?ET*1.5f+3:T)*.19f+i*.02f)*.13f;')
sub('shut=1.55f+(b>.96f?(b-.96f)*200:0);','shut=1.55f+(LID>=0?LID*(1-1.55f+7.f)*0+LID*8:ET>=0?0:b>.96f?(b-.96f)*200:0);')
sub('/* the finish line */ {','/* the finish line */ if (GATE) {')
sub('model(mic,&m,SKIN_T(1),5,0);','if (!MICOFF) model(mic,&m,SKIN_T(1),5,0);'); sub('model(micmouth,&o','if (!MICOFF) model(micmouth,&o')
open('build/scenes.h','w').write(s)
h=open('host.c').read()
if 'env_(ST)' not in h:
    h=h.replace('env_(STR);','env_(STR); env_(ST); env_(GT); env_(SHAKE); env_(NOBITS); env_(ET); env_(LID); env_(GATE); env_(MICOFF); env_(EYES); env_(MICONLY);')
    h=h.replace('to(p,s); scene(p);','to(p,ST>=0?(int)ST:s); if (SHAKE>=0) g.shake=SHAKE; if (NOBITS) for (int i=0;i<96;i++) g.bits[i].life=0; { u32 k=step; step=s; scene(p); step=k; }')
    h=h.replace('glass(part,T); lay();','if (LOOPK) travel=0; glass(part,GT>=0?GT:T); lay();').replace('living(0,0,LT,6,9)','living(0,0,LT_,6,9)').replace('living(1,5,LT,0,5)','living(1,5,LT_,0,5)').replace('living(0,4,LT,0,2.2f)','living(0,4,LT_,0,2.2f)').replace('#ifndef TOOL','#define LT_ LT\n#ifndef TOOL',1)
    open('host.c','w').write(h)
s=open('build/scenes.h').read(); s=re.sub(r'#define LT .*','#define LT (LOOPK?2.f:(int)(step&~1u)/60.f)',s); open('build/scenes.h','w').write(s)

s=open('build/scenes.h').read(); a='MARK(6); /* the coffin and the band */ {'; assert a in s; s=s.replace(a,'MARK(6); /* the coffin and the band */ if (BAND!=1) {'); i=s.index('player(0,-7.4f'); j=s.index('\n',i); s=s[:i]+'if (BAND!=2) { '+s[i:j]+' } if (BAND!=1)'+s[j:]; open('build/scenes.h','w').write(s)

# the strings in the sky of FLIGHT can be left out (NOTUBE=1)
s=open('build/scenes.h').read(); a='for (int i=0;i<7;i++) if (i!=4) { float x=(i-3)*21,h='; assert a in s; s=s.replace(a,'if (!NOTUBE) '+a); s=s.replace('static int GATE=1,MICOFF;','static int NOTUBE,GATE=1,MICOFF;',1); assert 'int NOTUBE' in s; open('build/scenes.h','w').write(s)
h=open('host.c').read(); h=h.replace('env_(MICONLY);','env_(MICONLY); env_(NOTUBE);',1); open('host.c','w').write(h)
