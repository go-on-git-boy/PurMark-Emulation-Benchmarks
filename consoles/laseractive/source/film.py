# film.py OUT.mmi : makes the LaserDisc: a film (858 x 525 points, two fields), its sound, a silent digital track. All drawn and computed here
import sys,math,random,re,struct,zipfile
from PIL import Image,ImageDraw
W,H,BL=740,524,118; N=110; SEG=[150]+[330]*4+[90] # title, four scenes (three times the same 110 pictures), results
rgb=lambda h:tuple(int(h[i:i+2],16) for i in (0,2,4)); mixc=lambda a,b,t:tuple(round(x+(y-x)*t) for x,y in zip(a,b))
class Film: # pictures of up to 256 colours
    def __init__(s): s.P=[(0,0,0)]
    def c(s,v):
        v=rgb(v) if isinstance(v,str) else v
        if v not in s.P: s.P.append(v)
        return s.P.index(v)
def ridge(seed,n,lo,hi): R=random.Random(seed); return [R.randint(lo,hi) for _ in range(n)] # heights at even distances, begins again after the last
def hills(d,hs,step,off,base,c,snow=None):
    n=len(hs); k=int(off//step); x=-(off%step); p=[(x+i*step,base-hs[(k+i)%n]) for i in range(W//step+3)]; d.polygon([(p[0][0],H)]+p+[(p[-1][0],H)],fill=c)
    if snow is not None:
        for i in range(1,len(p)-1):
            (x,y)=p[i]
            if y<p[i-1][1] and y<p[i+1][1]: a=(p[i-1][1]-y)/step*20; b=(p[i+1][1]-y)/step*20; d.polygon([(x,y),(x-20,y+a),(x-7,y+14),(x+3,y+24),(x+9,y+12),(x+20,y+b)],fill=snow)
def cloud(d,x,y,w,a,b):
    for q,(o,r) in enumerate(((0,.5),(.22,.8),(.45,1),(.7,.75),(.9,.45))): h=w*.22*r; d.ellipse((x+o*w-w*.16*(1+r)/2,y-h,x+o*w+w*.16*(1+r)/2,y+h*.7),fill=b if q&1 else a)
def sky(d,F,a,b,y0,y1):
    a,b=rgb(a),rgb(b)
    for y in range(y0,y1,8): d.rectangle((0,y,W,y+7),fill=F.c(mixc(a,b,(y-y0)/(y1-y0))))
def wrap(x,p=W+300): return x%p-200
def f_title(F,d,t):
    sky(d,F,"081028","203878",0,H)
    for k in range(14): a=(k+t)*math.tau/14; b=a+.2; d.polygon([(W/2,H*.45),(W/2+900*math.cos(a),H*.45+900*math.sin(a)),(W/2+900*math.cos(b),H*.45+900*math.sin(b))],fill=F.c("182c60" if k&1 else "142450"))
    for k in range(9): r=(k+t)*60; d.ellipse((W/2-r,H*.45-r,W/2+r,H*.45+r),outline=F.c("30509c"),width=3)
def f_flight(F,d,t):
    sky(d,F,"1848b0","a8d8f8",0,300); d.ellipse((520,70,600,150),fill=F.c("fff0a0")); d.ellipse((532,82,588,138),fill=F.c("fffce0"))
    R=random.Random(4)
    for k in range(9): x=R.randint(0,1040); cloud(d,wrap(x-1040*t*(1 if k<5 else 2)),R.randint(50,190),R.randint(70,190),F.c("ffffff"),F.c("d0e4f8"))
    hills(d,ridge(1,8,40,120),93,t*744,300,F.c("7090c0"),F.c("f0f8ff")); hills(d,ridge(2,8,20,80),93,t*1488,300,F.c("487898")); hills(d,ridge(3,16,6,40),47,t*2256,300,F.c("285838"))
    d.rectangle((0,300,W,H),fill=F.c("306840"))
    for k in range(12): y=300+224*((k+t*4)%12/12)**2; d.rectangle((0,y,W,y+1+(y-300)/12),fill=F.c("387848"))
def f_race(F,d,t):
    sky(d,F,"301060","ff9048",0,300); d.ellipse((270,90,470,290),fill=F.c("ffe060"))
    for k in range(7): y=170+(k+t*2)%7*18; d.rectangle((270,y,470,y+2+(y-170)/14),fill=F.c(mixc(rgb("301060"),rgb("ff9048"),y/300)))
    for s,(n,w,c,lo,hi,wc) in enumerate(((24,46,"582060",50,150,"ffc060"),(16,70,"281038",20,100,"60e0ff"))):
        hs=ridge(20+s,n,lo,hi); o=t*n*w; k0=int(o//w); R=random.Random(5+s); lit=[[R.random()<.4 for _ in range(60)] for _ in range(n)]
        for i in range(W//w+2):
            k=(k0+i)%n; x=i*w-o%w; y=300-hs[k]; d.rectangle((x,y,x+w-6,300),fill=F.c(c)); z=0
            for wy in range(int(y)+8,292,14):
                for wx in range(5,w-12,11):
                    if lit[k][z%60]: d.rectangle((x+wx,wy,x+wx+4,wy+6),fill=F.c(wc))
                    z+=1
    d.rectangle((0,300,W,H),fill=F.c("401850"))
def f_crowd(F,d,t):
    sky(d,F,"102050","6878c8",0,400); R=random.Random(8)
    for k in range(120):
        x,y,q=R.randint(0,W),R.randint(0,330),R.random(); b=.5+.5*math.sin((t*3+q)*math.tau); d.rectangle((x,y,x+2,y+2),fill=F.c(("ffffff","c0d0ff","8090d0")[int(b*2.99)]))
    d.ellipse((90,60,190,160),fill=F.c("f8f0c0")); d.ellipse((120,80,144,104),fill=F.c("d8d0a0")); d.ellipse((146,112,164,130),fill=F.c("d8d0a0"))
    for k in range(7): x=R.randint(0,1040); cloud(d,wrap(x+1040*t),R.randint(110,300),R.randint(90,220),F.c("8898d8"),F.c("7080c8"))
    x=wrap(300-1040*t); d.ellipse((x,200,x+130,250),fill=F.c("e06070")); d.rectangle((x+45,248,x+85,262),fill=F.c("402030")); d.polygon([(x+120,225),(x+150,205),(x+150,245)],fill=F.c("a03848"))
    for k in range(6): x=wrap(k*31+1040*t*2); y=90+k*9+8*math.sin((t*8+k/3)*math.tau/1); w=9*math.cos((t*22+k/4)*math.tau); d.line((x-10,y-w,x,y,x+10,y-w),fill=F.c("101830"),width=3)
    hills(d,ridge(9,8,50,170),93,t*744,420,F.c("304088")); hills(d,ridge(10,8,20,110),93,t*1488,450,F.c("203060")); d.rectangle((0,450,W,H),fill=F.c("182850"))
def f_battle(F,d,t):
    cx,cy=W/2,262; d.rectangle((0,0,W,H),fill=F.c("080818"))
    for k in range(15,-1,-1): # through a tunnel of rings
        z=(k+1-(t*8)%1); r=900/z; m=(k+int(t*8))%2; g=max(0,1-z/16); d.polygon([(cx+r*math.cos((j+.5)*math.tau/8+t*math.tau/8),cy+r*math.sin((j+.5)*math.tau/8+t*math.tau/8)) for j in range(8)],fill=F.c(mixc(rgb("080818"),rgb("384898" if m else "682868"),round(g*20)/20)))
    d.ellipse((cx-40,cy-40,cx+40,cy+40),fill=F.c("080818")); R=random.Random(6)
    for k in range(90): a=R.random()*math.tau; z=1-(R.random()+t*3)%1; r=24/(z+.02); s=min(5,.5+.25/(z+.05)); x,y=cx+r*math.cos(a),cy+r*math.sin(a); d.rectangle((x-s,y-s,x+s,y+s),fill=F.c("c0f0ff" if k&1 else "ffffff"))
def pack(im,F): # the QON form of one picture: earlier colours by number, new ones whole, runs
    b=im.tobytes(); L=858; q=bytearray()
    for f in (0,1): 
        for y in range(f,H,2): q+=bytes(BL)+b[y*W:y*W+W]
        if not f: q+=q[-L:]
    q=bytes(q); assert len(q)==L*525; o=bytearray(); idx=[None]*64; HS=[(c[0]*3+c[1]*5+c[2]*7+255*11)&63 for c in F.P]; B=[bytes([0xFC,*c]) for c in F.P]; first=True
    for m in re.finditer(rb"(.)\1*",q,re.S):
        c=m.group(1)[0]; n=m.end()-m.start(); h=HS[c]
        if first and c==0: first=False
        else:
            first=False; n-=1
            if idx[h]==c: o.append(h)
            else: o+=B[c]; idx[h]=c
        while n>=64: k=min(n//32,29); o.append(0xE0|k-2); n-=k*32
        while n: k=min(n,32); o.append(0xC0|k-1); n-=k
    return bytes(o)
def video():
    recs=[]; no=[]
    for f,s in ((f_title,0),(f_flight,1),(f_race,2),(f_crowd,3),(f_battle,4)):
        F=Film(); at=len(recs)
        for k in range(N): im=Image.new("P",(W,H)); f(F,ImageDraw.Draw(im),k/N); assert len(F.P)<=256; recs.append(pack(im,F))
        no+=[at+k%N for k in range(SEG[s])]
        if s==0: T=at
    no+=[T+k%N for k in range(SEG[5])]; off=[0]
    for r in recs: off.append(off[-1]+4+len(r))
    print("film",len(no),"pictures,",len(recs),"different,",off[-1]//len(recs),"bytes each")
    return b"qon1"+struct.pack("<IIBBHII",858,525,3,0,0,len(no),0)+b"".join(struct.pack("<Q",off[k]) for k in no)+b"".join(struct.pack("<I",len(r))+r for r in recs)
def sound(): # wind, engine, water, machine: rings that begin again without a seam
    n=N*1470+N*2-73 # as long as 110 pictures (44100*1001/30000 each)
    n=round(N*1471.47); out=[]
    def noise(seed,a,b): # soft noise: two rounds through a low pass, the first to settle
        R=random.Random(seed); v=[R.random()-.5 for _ in range(n)]; y=z=0; r=[]
        for q in (0,1):
            for x in v:
                y+=(x-y)*a; z+=(y-z)*b
                if q: r.append(y-z)
        m=max(map(abs,r)); return [x/m for x in r]
    s=lambda i,c,p=0:math.sin((i/n*c+p)*math.tau)
    w=noise(1,.06,.004); l1=noise(2,.2,.01); m=noise(3,.02,.002)
    A=[[w[i]*(.6+.4*s(i,2,p)) for p in (0,.3) for _ in (0,)] for i in range(n)]
    G=[(.5*s(i,300)+.3*s(i,601)+.2*s(i,898)+.25*w[i])*(.8+.2*s(i,44)) for i in range(n)]
    C=[l1[i]*(.55+.45*s(i,3)) for i in range(n)]; D=[l1[-i]*(.55+.45*s(i,3,.4)) for i in range(n)]
    M=[(.5*s(i,200)+.3*s(i,302)*s(i,7)+.5*m[i]) for i in range(n)]
    p=lambda L,R,g:b"".join(struct.pack("<hh",round(x*g),round(y*g)) for x,y in zip(L,R))
    rings=[p([a[0] for a in A],[a[1] for a in A],5200),p(G,G[7:]+G[:7],3600),p(C,D,5200),p(M,M[90:]+M[:90],4600)]
    cum=0; o=bytearray(); quiet=lambda k:bytes(4*k)
    def upto(f): return round(f*1471.47)
    o+=quiet(upto(SEG[0])); f=SEG[0]
    for r in rings: ln=upto(f+SEG[1])-upto(f); f+=SEG[1]; o+=(r*4)[:ln*4]
    o+=quiet(upto(sum(SEG))-len(o)//4); return bytes(o)
def flac(total): # digital silence: every block says "all 0"
    def crc(b,poly,bits):
        c=0; top=1<<bits-1
        for x in b:
            c^=x<<bits-8
            for _ in range(8): c=(c<<1^poly if c&top else c<<1)&(1<<bits)-1
        return c
    bs=4096; o=b"fLaC\x80\x00\x00\x22"+struct.pack(">HH",bs,bs)+bytes(6)+((44100<<44|1<<41|15<<36|total).to_bytes(8,"big"))+bytes(16)
    for k in range(total//bs): num=bytes([k]) if k<128 else bytes([0xC0|k>>6,0x80|k&63]); h=b"\xff\xf8\xc9\x18"+num; h+=bytes([crc(h,7,8)]); f=h+bytes([0,0,0,0,0,0]); o+=f+struct.pack(">H",crc(f,0x8005,16))
    return o
if __name__=="__main__":
    fr=sum(SEG); sec=-(-fr*1471.47//588)+150; blocks=int(-(-sec*588//4096)); INFO='{"name":"LaserActive Benchmark","system":"LDROM2","regionCode":"U","media":[{"name":"Disc","type":"LD","format":"NTSC CAV","sequenceNo":0,"volumeNo":0,"sideNo":0,"streams":[{"name":"Digital","type":"redbook","file":"disc.cue"},{"name":"Sound","type":"rawaudio","file":"disc.raw","channels":2},{"name":"Film","type":"rawvideo","file":"disc.qon","channels":3,"framesInLeadInRegion":0,"framesInActiveRegion":%d,"framesInLeadOutRegion":0}]}]}'%fr
    with zipfile.ZipFile(sys.argv[1],"w",zipfile.ZIP_STORED) as z:
        for n,b in (("MediaInfo.json",INFO.encode()),("disc.cue",b'FILE "disc.flac" WAVE\r\n  TRACK 01 AUDIO\r\n    INDEX 01 00:00:00\r\n'),("disc.flac",flac(blocks*4096)),("disc.raw",sound()),("disc.qon",video())): i=zipfile.ZipInfo(n,(2026,1,1,0,0,0)); i.create_system=3; z.writestr(i,b)
